#!/usr/bin/env python3
"""Build the single-file offline workbench using only Python's standard library."""
import argparse
import hashlib
import json
from pathlib import Path


STYLE = r"""
:root { color-scheme: light; --ink:#17243c; --muted:#5b6880; --blue:#235acb; --line:#dce3ef; --paper:#fff; }
* { box-sizing:border-box; }
[hidden] { display:none !important; }
body { margin:0; background:#f3f5fa; color:var(--ink); font:14px/1.5 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif; }
main { max-width:1300px; margin:0 auto; padding:28px 28px 48px; }
header { display:flex; justify-content:space-between; gap:24px; align-items:flex-start; margin-bottom:21px; }
.eyebrow { color:var(--blue); font-size:11px; font-weight:800; letter-spacing:1.6px; margin:0 0 5px; }
h1 { font-size:30px; letter-spacing:-.8px; line-height:1.2; margin:0; }
.subtitle { margin:8px 0 0; color:var(--muted); max-width:780px; }
.offline { border:1px solid #c8dfd4; color:#28644b; background:#edf8f2; border-radius:30px; padding:6px 12px; white-space:nowrap; font-size:12px; font-weight:700; }
.controls,.proof-bar,.panel { background:var(--paper); border:1px solid var(--line); border-radius:14px; }
.controls { padding:16px; display:flex; gap:14px; align-items:flex-end; flex-wrap:wrap; }
.field { display:flex; flex-direction:column; gap:5px; flex:1 1 250px; }
.field label { font-size:11px; font-weight:800; letter-spacing:.8px; color:var(--muted); text-transform:uppercase; }
select,button { font:inherit; border:1px solid #cbd5e5; background:white; color:var(--ink); border-radius:8px; padding:9px 12px; min-height:40px; }
select { width:100%; }
button { cursor:pointer; font-weight:650; white-space:nowrap; }
button:hover:not(:disabled) { border-color:var(--blue); background:#f1f5ff; }
button:disabled { opacity:.38; cursor:default; }
button.primary { background:var(--blue); color:white; border-color:var(--blue); }
button.primary:hover { background:#1949ad; color:white; }
button:focus-visible,select:focus-visible,summary:focus-visible { outline:3px solid #8fb1ff; outline-offset:3px; }
.actions { display:flex; gap:8px; }
.problem-line { margin:16px 2px; display:flex; gap:16px; justify-content:space-between; align-items:baseline; }
#world-name { font-size:16px; margin:0; }
#problem-description { margin:4px 0 0; color:var(--muted); max-width:900px; }
.problem-tools { display:flex; gap:12px; align-items:center; }
.view-control { font-size:12px; display:flex; gap:6px; align-items:center; white-space:nowrap; cursor:pointer; }
.view-control input { accent-color:var(--blue); }
.goal { background:#eef1f8; color:#596680; border-radius:6px; padding:5px 10px; font-size:12px; white-space:nowrap; font-weight:750; }
.goal.reached { color:#176548; background:#ddf4e8; }
.canvas-panel { background:white; border:1px solid var(--line); border-radius:16px; padding:13px; }
#proof-canvas { display:block; width:100%; height:auto; touch-action:none; user-select:none; overflow:visible; }
.state-panel { fill:#f9fbff; stroke:#dce4f0; }
.section-title { fill:#586c90; font-size:11px; font-weight:800; letter-spacing:1.6px; }
.canvas-caption { fill:#6b7790; font-size:11px; }
.tree-edge { stroke:#bbc8dd; stroke-width:1.6; fill:none; }
.edge-index { fill:#7e8ca5; font-size:9px; }
.tree-node rect,.root-handle rect { fill:white; stroke:#acbdd7; stroke-width:1.4; }
.tree-node.selected rect,.root-handle.selected rect { fill:#e9f0ff; stroke:#235acb; stroke-width:2.2; }
.tree-node:hover rect,.root-handle:hover rect { stroke:#235acb; fill:#eef4ff; }
.term-handle { cursor:grab; outline:none; }
.term-handle:active { cursor:grabbing; }
.term-handle:focus-visible rect { stroke:#235acb; stroke-width:3; }
.node-text { fill:#243654; font-size:12px; font-family:ui-monospace,SFMono-Regular,Consolas,monospace; }
.grip-dot { fill:#7b9bce; }
.root-handle text { fill:#345381; font-size:11px; font-weight:650; }
.page-modifier rect { fill:#eef3fd; stroke:#c8d6ee; }
.page-modifier text { fill:#345a97; font-size:12px; font-weight:700; }
.page-modifier.enabled { cursor:pointer; }
.page-modifier.enabled:hover rect { fill:#dfeaff; stroke:#235acb; }
.page-modifier.disabled { opacity:.32; }
.page-label { fill:#2d4266; font-size:13px; font-weight:750; }
.target-panel { fill:#fbfcff; stroke:#d5deed; stroke-width:1.4; }
.target-card.hovered .target-panel { fill:#edf4ff; stroke:#235acb; stroke-width:2.4; }
.target-title { fill:#263b60; font-size:12px; font-weight:750; }
.target-slot-number { fill:#8d9bb2; font-size:12px; font-weight:750; }
.drop-disc circle { fill:#edf3ff; stroke:#4d78cb; stroke-width:2; stroke-dasharray:4 3; }
.target-card.hovered .drop-disc circle { fill:#235acb; stroke:#235acb; stroke-dasharray:none; }
.proxy-label { fill:#244c8f; font-size:11px; font-family:ui-monospace,SFMono-Regular,Consolas,monospace; }
.proxy-caption { fill:#5f79a3; font-size:8.7px; }
.target-card.hovered .proxy-label,.target-card.hovered .proxy-caption { fill:white; }
.target-semantic { fill:#274772; font-size:10.5px; font-weight:700; }
.target-meta { fill:#64758e; font-size:10px; }
.target-warning { fill:#94621c; font-size:10px; }
.target-completion { font-size:10px; font-weight:650; }
.target-completion.completion-reachable { fill:#267353; }
.target-completion.completion-dead { fill:#a94b38; }
.target-completion.completion-unknown { fill:#7b6d47; }
.preview-caption { fill:#748099; font-size:9px; }
.empty-slot { fill:#fafbfe; stroke:#e3e8f1; stroke-dasharray:5 5; }
.empty-caption { fill:#a3aec0; font-size:12px; }
.geometry-boundary { fill:#f4f6fa; stroke:#9eacc1; stroke-width:1; }
.goal-region rect { fill:#e5f2e9; fill-opacity:.55; stroke:#53856b; stroke-width:1.5; stroke-dasharray:5 4; }
.goal-region-label { fill:#4f7c64; font-size:10px; font-weight:650; }
.rectangle-tile rect { stroke:#657d9e; stroke-width:1.4; }
.rectangle-tile.selected rect,.rectangle-tile:hover rect { stroke:#235acb; stroke-width:3; }
.tile-label { fill:#263d5e; font-weight:700; }
.tile-measure { fill:#5b6f8b; font-size:10px; }
.drag-proxy circle { fill:#235acb; fill-opacity:.86; stroke:white; stroke-width:2; }
.drag-proxy text { fill:white; font-size:24px; }
.interaction-line { display:flex; align-items:center; justify-content:space-between; gap:20px; padding:5px 8px 10px; }
#selected-term { color:#3e526f; font-size:12px; overflow-wrap:anywhere; }
.paging { display:flex; align-items:center; gap:8px; white-space:nowrap; }
.paging button { font-size:12px; padding:5px 10px; min-height:31px; }
#page-summary { font-size:12px; color:var(--muted); }
.status { border-top:1px solid #e4e9f2; padding:12px 8px 4px; }
.completion-line { display:flex; gap:14px; align-items:baseline; padding:0 8px 10px; }
.completion-state { font-size:12px; font-weight:750; white-space:nowrap; }
.completion-state.completion-reachable { color:#267353; }
.completion-state.completion-dead { color:#a94b38; }
.completion-state.completion-unknown { color:#7b6d47; }
#completion-explanation { font-size:11px; color:#6d7a90; }
#status-message { margin:0; font-size:13px; color:#294970; }
#hover-detail { margin:5px 0 0; color:#6d7a90; font-size:11px; overflow-wrap:anywhere; max-height:60px; overflow:auto; }
.legend { display:flex; gap:18px; flex-wrap:wrap; margin:14px 2px 19px; font-size:12px; color:#5c6c83; }
.legend b { color:#324d76; }
.lower-grid { display:grid; grid-template-columns:1fr 1fr; gap:16px; align-items:start; }
.panel { padding:18px; min-width:0; }
.panel h2 { font-size:15px; margin:0 0 12px; }
.panel h2 span { font-size:11px; font-weight:500; color:var(--muted); float:right; }
.panel p { color:var(--muted); font-size:12px; margin:8px 0; }
.key-label { display:block; font-size:11px; font-weight:750; color:#445875; margin:12px 0 4px; }
.key { display:block; padding:9px; background:#f4f6fa; border-radius:6px; font-size:10px; overflow-wrap:anywhere; color:#4c5e79; }
#proof-history { list-style:none; padding:0; margin:0; max-height:222px; overflow:auto; }
#proof-history li { border-bottom:1px solid #edf0f6; padding:7px 0; font:11px/1.5 ui-monospace,SFMono-Regular,Consolas,monospace; color:#425777; overflow-wrap:anywhere; }
#proof-history li.history-empty { font-family:inherit; color:#7c8799; }
details { margin-top:13px; border-top:1px solid #e7ebf2; padding-top:11px; }
summary { cursor:pointer; font-size:12px; color:#3d5c8b; font-weight:650; }
pre { font:11px/1.6 ui-monospace,SFMono-Regular,Consolas,monospace; white-space:pre-wrap; overflow-wrap:anywhere; max-height:360px; overflow:auto; padding:12px; background:#f5f7fb; border-radius:7px; }
.notes { white-space:pre-wrap; }
footer { margin-top:18px; font-size:11px; color:#8792a5; }
@media(max-width:800px) { main { padding:18px 12px; } h1 { font-size:24px; } header { gap:10px; } .offline { display:none; } .controls { gap:10px; } .lower-grid { grid-template-columns:1fr; } .interaction-line { align-items:flex-start; flex-direction:column; gap:8px; } .canvas-panel { padding:6px; overflow-x:auto; } #proof-canvas { min-width:760px; } .actions { width:100%; } .actions button { flex:1; } }
"""

BODY = r"""
<main>
  <header>
    <div><p class="eyebrow">Q71 · DIRECT MANIPULATION / CHECKED DEDUCTION</p><h1>Proof by dragging</h1><p class="subtitle">Grab a mathematical term. Inspect its legal successors. Release on a proxy disc to record one inference.</p></div>
    <span class="offline">● Self-contained · offline</span>
  </header>
  <section class="controls" aria-label="Proof controls">
    <div class="field"><label for="world-select">Deductive calculus</label><select id="world-select"></select></div>
    <div class="field"><label for="problem-select">Proof problem</label><select id="problem-select"></select></div>
    <div class="actions"><button id="undo-button">↶ Undo</button><button id="reset-button">Reset</button><button id="export-button" class="primary">Export proof JSON</button></div>
  </section>
  <section class="problem-line"><div><h2 id="world-name"></h2><p id="problem-description"></p></div><div class="problem-tools"><label id="tree-view-control" class="view-control" hidden><input type="checkbox" id="tree-view-toggle">Inspect term tree</label><span id="goal-state" class="goal"></span></div></section>
  <section class="canvas-panel" aria-label="Interactive mathematical proof">
    <svg id="proof-canvas" viewBox="0 0 1080 750" role="application" aria-label="Drag term handles to legal successor proxy discs"></svg>
    <div class="interaction-line"><div id="selected-term"></div><div class="paging"><button id="previous-page">◀ Previous</button><span id="page-summary"></span><button id="next-page">Next ▶</button></div></div>
    <div class="completion-line"><span id="completion-state"></span><span id="completion-explanation"></span></div>
    <div class="status" aria-live="polite"><p id="status-message"></p><p id="hover-detail">Move over a proxy disc to inspect that successor.</p></div>
  </section>
  <div class="legend"><span><b>≡ Semantics:</b> what the rule preserves</span><span><b>Search:</b> invertible, choice, or forward</span><span><b>↔ Reverse:</b> an exact legal reverse exists now</span><span><b>↶ Undo:</b> restore the previous recorded state</span></div>
  <section class="lower-grid">
    <div class="panel"><h2>Recorded derivation <span id="step-count"></span></h2><p id="goal-description"></p><ol id="proof-history"></ol><details><summary>Current mathematical term and declared goal</summary><h3>Current term</h3><pre id="current-term"></pre><h3>Goal term or goal description</h3><pre id="goal-term"></pre></details><details><summary>Calculus notes</summary><p id="world-notes" class="notes"></p></details><details><summary>Inspect the finite completion analysis</summary><pre id="analysis-json"></pre></details></div>
    <div class="panel"><h2>Two different equality questions</h2><p>The final-state fingerprint hashes the exact final term. The derivation fingerprint hashes the canonical inference history, where independent steps commute and certified inverse pairs cancel.</p><span class="key-label">Final-state fingerprint · SHA-256 of the final term</span><code id="goal-key" class="key"></code><span class="key-label">Derivation fingerprint · SHA-256 of the canonical letters</span><code id="derivation-key" class="key"></code><p>For exact equality, compare the complete certificate <code>final</code> fields or the complete <code>canonical</code> fields. Hash collisions are possible; matching fingerprints do not establish equality. Equal final terms need not have equal canonical derivations.</p><button id="export-canonical-button">Export canonical proof</button><p>The canonical proof records the normalized derivation without drag-step records.</p><details><summary>Inspect the complete proof certificate</summary><pre id="certificate-json"></pre></details><details><summary>Read the three rule classifications</summary><p><b>Semantic equivalence</b> records a meaning-preserving step. <b>Consequence</b> and <b>refinement</b> record the direction specified by the calculus.</p><p><b>Search invertibility</b> is a declared theorem about the supported proof-search fragment. A <b>choice</b> may discard an alternative and can lead to a dead end.</p><p><b>Exact reverse available now</b> means the compiler found the declared inverse rule taking this successor back to this exact source at the same rewrite address. An equivalence can lack that reverse in the current finite rule palette. Undo remains a separate editor operation.</p><p>A handle with zero targets does not by itself prove that the whole state is a dead end. The finite completion analysis distinguishes a certified completion, a certified dead end, and an unknown result when its node budget is insufficient. A certified dead end can still have legal moves.</p></details></div>
  </section>
  <footer>Four target slots per page · proxy centers (140 + 270i, 490) · radius 36 · exact inference records exported for the isolated Python checker</footer>
</main>
"""


def script_payload(value):
    """Prevent JSON strings from closing the HTML data script."""
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def build(root, worlds, output):
    specs = []
    files = sorted(worlds.glob("*.json"))
    for path in files:
        value = json.loads(path.read_text(encoding="utf-8"))
        if value.get("format") != "q71-calculus-v1":
            raise ValueError("Not a Q71 calculus: " + str(path))
        specs.append(value)
    if not specs:
        raise ValueError("No calculus JSON files found in " + str(worlds))
    scripts = []
    for name in ("engine.js", "analyzer.js", "workbench.js"):
        source = (root / name).read_text(encoding="utf-8")
        if "</script" in source.lower():
            raise ValueError("Embedded JavaScript contains an HTML script terminator: " + name)
        scripts.append('<script data-source="' + name + '">\n' + source + "\n</script>")
    html = "<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\"><meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data: blob:; connect-src 'none'; base-uri 'none'; form-action 'none'\"><title>Q71 · Proof by dragging</title><style>\n" + STYLE + "\n</style></head><body>\n" + BODY + '\n<script id="q71-worlds" type="application/json">' + script_payload(specs) + "</script>\n" + "\n".join(scripts) + "\n</body></html>\n"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(html, encoding="utf-8")
    return {"status": "ok", "output": str(output), "calculus_count": len(specs), "problem_count": sum(len(spec["problems"]) for spec in specs), "sha256": hashlib.sha256(html.encode("utf-8")).hexdigest(), "bytes": len(html.encode("utf-8"))}


def main():
    root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worlds", type=Path, default=root / "worlds")
    parser.add_argument("--out", type=Path, default=root / "workbench.html")
    args = parser.parse_args()
    print(json.dumps(build(root, args.worlds, args.out), sort_keys=True))


if __name__ == "__main__":
    main()
