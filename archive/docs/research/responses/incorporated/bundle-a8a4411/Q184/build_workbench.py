#!/usr/bin/env python3
"""Build an offline literal-table workbench after authorized source reveal."""
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parent

def main():
    release=ROOT/'evidence/source-release.json'
    if not release.exists():
        raise SystemExit('Source release record is required before embedding the native tables.')
    schema=json.loads((ROOT/'sources/schema.json').read_text())
    data={'schema':schema,'tables':{},'initial':{}}
    for source,folder,records in [('A','designer-a','records_initial.jsonl'),('B','designer-b','initial.records.jsonl')]:
        data['tables'][source]=json.loads((ROOT/'custodian/private'/f'{source}.table.json').read_text())
        # The corresponding manifest explicitly names the literal initial records.
        record_path=ROOT/folder/records
        data['initial'][source]=[json.loads(x) for x in record_path.read_text().splitlines() if x.strip()]
        assert len(data['initial'][source])==24 and all('value' in r for r in data['initial'][source])
    payload=json.dumps(data,separators=(',',':')).replace('</','<'+chr(92)+'/')
    script=(ROOT/'workbench.js').read_text()
    page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Q184-03 working sheets</title><style>
body{font:16px/1.5 system-ui,sans-serif;color:#172c3a;max-width:1500px;margin:25px auto;padding:0 22px;background:#fcfbf8}h1{font-size:30px}h2{margin-top:30px}label{display:inline-block;margin:6px 14px 6px 0}[hidden]{display:none!important}select,button,input,textarea{font:inherit;padding:7px;border:1px solid #9bacb8;border-radius:4px;background:white}button{cursor:pointer;background:#e8f0f5}textarea{box-sizing:border-box;width:100%;min-height:80px}#sheet{overflow-x:auto;background:white;border:1px solid #bccbd5}#sheet svg{min-width:1000px;width:100%;display:block}.controls{padding:16px;background:#edf3f6;border-radius:8px}.native-mark{cursor:pointer}#cards{display:flex;gap:12px;flex-wrap:wrap;min-height:45px}.card{padding:14px;border:1px solid #7e96a8;border-radius:5px;background:white;cursor:grab}table{border-collapse:collapse;width:100%}td,th{border:1px solid #bccbd5;padding:8px;text-align:left}.scroll{overflow-x:auto}#message{min-height:26px;font-weight:600}#order{width:min(900px,95%)}.note{border-left:4px solid #426c85;padding:8px 15px}details{margin:20px 0}summary{cursor:pointer;font-weight:bold}@media print{.controls,button{display:none}#sheet svg{min-width:0}body{max-width:none}}</style><body>
<h1>Working sheets: inspect, rearrange, conjecture, query</h1>
<p>Begin with the same 24 literal cells supplied to each original designer. No discovered question or answer is displayed. A missing record is unknown. This replay page was constructed after the recorded investigations; it repeats their elementary working operations and is not evidence about what their makers originally saw.</p>
<p class="note">The offline page embeds exact native tables to answer one requested cell at a time. Viewing its source reveals those tables. This is an exploratory instrument, not a secure blind experiment. Positions, slopes and crossings have no algebraic meaning unless you establish one.</p>
<div class="controls"><label>Source <select id="source"><option>A</option><option>B</option></select></label><span id="count"></span>
<details><summary>Native schema and laws</summary><ul id="laws"></ul></details>
<label>Operation <select id="operation"></select></label><label>First / only argument <select id="arg1"></select></label><label id="arg2-wrap">Second argument <select id="arg2"></select></label>
<label>Predicted result <select id="prediction"></select></label><label>Question or reason <input id="question" size="42"></label><button id="query">Record prediction, then query</button><p id="message" aria-live="polite"></p>
<label>Order of all copied identifiers<br><input id="order"></label><button id="apply-order">Apply one consistent permutation</button>
</div><div id="sheet"></div>
<h2>Copy and juxtapose native records</h2><p>Copy a record with every argument role preserved. Drag cards to rearrange them. You may compare equal labels or trace successive records; no inference is applied automatically.</p><select id="record-choice"></select> <button id="copy-record">Copy record card</button><div id="cards"></div>
<h2>Conjectures and working notes</h2><textarea id="notes" aria-label="Working notes" placeholder="Write your own observation, alternatives and test."></textarea>
<h2>Prediction and query record</h2><div class="scroll"><table><thead><tr><th>Request</th><th>Question</th><th>Native input</th><th>Prediction fixed first</th><th>Result</th><th>Prior access</th></tr></thead><tbody id="history"></tbody></table></div>
<p><button id="export">Export both working records</button> <button id="reset">Start a separate replay</button></p>
<script id="native-data" type="application/json">'''+payload+'''</script><script>'''+script+'''</script></body></html>'''
    target=ROOT/'Q184-03-workbench.html'
    target.write_text(page)
    print(json.dumps({'file':target.name,'bytes':target.stat().st_size,'embedded_sources':list(data['tables']),'initial_cells_each':24,'automatic_derived_property_solvers':0},indent=2))

if __name__=='__main__':main()
