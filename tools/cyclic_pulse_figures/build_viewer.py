#!/usr/bin/env python3
"""Build a standalone viewer from delivered graph files, without native sources."""
import argparse
import json
from pathlib import Path

HTML = r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Work in a cyclic pulse model</title>
<style>
:root{font:16px/1.5 system-ui,sans-serif;color:#18304d;background:#f4f6f9}body{margin:0}main{max-width:1200px;margin:auto;padding:28px}h1{font-size:30px;margin:0 0 10px}h2{font-size:21px;margin:0 0 12px}p{max-width:1000px}section{padding:22px;margin:20px 0;background:white;border:1px solid #d9e0e9;border-radius:12px}.row{display:flex;flex-wrap:wrap;gap:16px;align-items:end}.field{display:flex;flex-direction:column;gap:5px;flex:1;min-width:220px}input,select,button{font:inherit;padding:9px;border:1px solid #aebdcd;border-radius:6px}input{font-family:monospace;min-width:0}button{background:#163d66;color:white;cursor:pointer}button.secondary{background:#eef3f8;color:#163d66}label,.small{font-size:13px;color:#53667d}.error{color:#a22e20}#summary{font-weight:650;font-size:19px;color:#0b6d5b}#message{min-height:24px}#drawing{display:block;width:100%;min-width:680px}#diagram-scroll{overflow-x:auto}#step{flex:1;min-width:180px}pre{font-size:12px;background:#f3f6f9;padding:12px;overflow:auto;max-height:340px}code{font-family:monospace}#selection,#native-word{overflow-wrap:anywhere;font-family:monospace}.witness{display:block;max-width:100%;overflow-wrap:anywhere;text-align:left;margin:7px 0;background:#edf5f2;color:#075c4e}details{margin:16px 0}footer{font-size:13px;color:#53667d}.pill{color:#0c7967;font-weight:650}
</style></head><body><main>
<span class="pill">Cyclic register</span>
<h1>Choose a question after the model is built</h1>
<p>The model is a fixed graph of allowed local tiles. A target chooses tile colors; a closed threading gives native press indices. Exact port labels determine gluing. Coordinates, line crossings, and distances make no additional mathematical claims.</p>
<section><label for="model">Delivered model</label><select id="model"></select><p id="model-info"></p><details><summary>Parameter law visible in zero-color cycles</summary><p id="cycles"></p><p class="small">For a nonzero law, a reachable target of length n has K(n) witnesses, where K(n) is the sum of the lengths of the listed cycles whose lengths divide n. Different target colors can make every seam fail.</p></details></section>
<section><h2>Find every selection reaching your target</h2><div class="row"><div class="field"><label for="target">Desired state, index 0 at the left</label><input id="target" value="0000000" spellcheck="false"></div><div class="field"><label for="initial">Initial state; leave blank for all zeros</label><input id="initial" placeholder="all zeros" spellcheck="false"></div><button id="reach">Thread all seeds</button></div><p class="small">The number of bits chooses n. Enter at most 2048 sites here; the command-line reader supports larger finite inputs subject to available resources.</p><p id="message" role="status"></p><p id="summary"></p><div id="witnesses"></div></section>
<section><h2>Apply and compose selections</h2><div class="row"><div class="field"><label for="press-input">Press selection u, index 0 at the left</label><input id="press-input" value="1000000" spellcheck="false"></div><button id="forward">Read forward</button><div class="field"><label for="second-input">Second selection v</label><input id="second-input" value="0010000" spellcheck="false"></div><button id="compose">Compose u XOR v</button></div></section>
<section><h2>Inspect the geometric work</h2><div class="row"><div class="field"><label for="seed">Choose a closed or rejected threading</label><select id="seed"></select></div><button id="previous" class="secondary">Previous tile</button><button id="next" class="secondary">Next tile</button></div><div class="row"><label id="step-label" for="step"></label><input id="step" type="range" min="0" max="6" value="0"></div><div id="diagram-scroll"><svg id="drawing" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Exact tile ports and a window of the selected threading"></svg></div><p><strong>Selection:</strong> <span id="selection"></span></p><p><strong>Native word:</strong> <span id="native-word"></span></p><details><summary>Every initial/final seam</summary><pre id="seams"></pre></details><details><summary>Complete selected path trace</summary><pre id="trace"></pre></details><button id="download" class="secondary">Download reading and trace</button></section>
<footer><p>A closed path lists parity selections. Every finite ordered history for a selection u has uᵢ+2kᵢ presses at site i, for integers kᵢ≥0, in any order. The shortest native word minimizes the number of selected sites. The viewer follows stored arcs and makes no source-level solver calls.</p><p>The full construction, proofs, resource accounting, and independent experiment are in PulseModel-request-02-resolved.md. All data and code in this page are local; no network requests are made.</p></footer>
<script type="application/json" id="models-data">MODEL_DATA</script><script>READER_CODE</script></main></body></html>
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("models", nargs="+")
    parser.add_argument("-o", "--output", required=True)
    args = parser.parse_args()
    models = [json.loads(Path(path).read_text()) for path in args.models]
    if any(m.get("format") != "cyclic-port-model-v1" for m in models):
        raise SystemExit("Input must consist of delivered graph files.")
    encoded = json.dumps(models, ensure_ascii=True, separators=(",", ":")).replace("<", chr(92) + "u003c")
    code = Path(__file__).with_name("reader.js").read_text()
    if "</script" in code.lower():
        raise SystemExit("Reader contains a script-closing sequence.")
    before_models, after_models = HTML.split("MODEL_DATA")
    between, after_reader = after_models.split("READER_CODE")
    Path(args.output).write_text(before_models + encoded + between + code + after_reader)
    print(args.output)


if __name__ == "__main__":
    main()
