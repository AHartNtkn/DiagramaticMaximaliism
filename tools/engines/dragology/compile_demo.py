#!/usr/bin/env python3
"""Compile schema-v1 datasets into one completely offline HTML/SVG workspace.

Usage: python3 compile_demo.py data --output demo.html
Inputs are JSON files or directories. No dataset IDs or mathematical-world
names are special-cased. Declared rational continuous queries are certified
by the separate isolated checker at compile time and embedded as evidence.
"""
from __future__ import annotations
import argparse
import html
import json
import subprocess
import sys
import tempfile
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parent

STYLE = r"""
:root{color-scheme:dark;--bg:#0a101c;--panel:#101827;--raised:#152033;--border:#273349;--text:#e6edf7;--muted:#92a2ba;--mint:#9cebd5;--blue:#91bfff;--warning:#ffbd7b;font-family:Inter,ui-sans-serif,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;font-size:14px}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text)}button,input,select{font:inherit}button,select{border:1px solid var(--border);border-radius:7px;background:#172236;color:var(--text)}button{padding:9px 13px;cursor:pointer}button:hover,select:hover{border-color:#56748d}button:focus-visible,select:focus-visible,input:focus-visible{outline:2px solid var(--mint);outline-offset:3px}button:disabled{opacity:.4;cursor:default}select{padding:9px 32px 9px 10px;max-width:100%;min-width:0}input[type=checkbox]{accent-color:var(--mint)}[hidden]{display:none!important}h1,h2,h3,p{margin:0}h1{font-weight:620;font-size:24px;letter-spacing:-.65px}h2{font-size:17px;font-weight:580}h3{font-size:14px;font-weight:600}a{color:var(--mint)}code,pre,.mono{font-family:ui-monospace,SFMono-Regular,Consolas,monospace}pre{white-space:pre-wrap;word-break:break-word;font-size:11px;line-height:1.55;margin:0}button,select,summary{-webkit-tap-highlight-color:transparent}.app{max-width:1760px;margin:auto;padding:24px 28px 34px}.header{display:flex;align-items:center;justify-content:space-between;gap:20px;margin-bottom:24px}.identity{display:flex;align-items:center;gap:15px}.mark{display:grid;place-items:center;width:48px;height:48px;border-radius:12px;background:#19362f;color:var(--mint);font-weight:700;font-size:16px;letter-spacing:-1px}.subtitle{color:var(--muted);font-size:12px;margin-top:6px}.badge{font-size:11px;letter-spacing:.08em;text-transform:uppercase;padding:7px 10px;border:1px solid #355047;border-radius:99px;color:var(--mint);white-space:nowrap}.toolbar{display:grid;grid-template-columns:minmax(220px,1.4fr) minmax(180px,1fr) minmax(120px,.55fr) auto;gap:13px;align-items:end;margin-bottom:18px}.field{display:flex;flex-direction:column;gap:6px;min-width:0}.field>span,.control-label{font-size:10px;letter-spacing:.09em;color:var(--muted);text-transform:uppercase;font-weight:650}.actions{display:flex;gap:8px}.actions button{white-space:nowrap}.workbench{display:grid;grid-template-columns:minmax(0,1fr) 318px;gap:18px;align-items:start}.stage-shell,.card,.thumbnails-card{border:1px solid var(--border);border-radius:12px;background:var(--panel);overflow:hidden}.stage-head{display:flex;align-items:center;justify-content:space-between;gap:15px;padding:18px 20px 12px}.kicker{font-size:9px;letter-spacing:.13em;color:var(--muted);font-weight:700;margin-bottom:7px}.state-pill{border:1px solid #37574f;border-radius:99px;color:var(--mint);background:#17312d;padding:5px 10px;font:11px ui-monospace,monospace;max-width:52%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.gesture{font-size:11px;color:var(--muted);padding:0 20px 12px;min-height:28px}.stage-options{display:flex;align-items:center;flex-wrap:wrap;gap:18px;padding:10px 20px;border-top:1px solid var(--border);border-bottom:1px solid var(--border);background:#101c2c;font-size:11px;color:#c6d1e0}.check{display:flex;align-items:center;gap:6px;cursor:pointer}.stage-wrap{height:490px;position:relative;background-image:radial-gradient(#223049 .7px,transparent .7px);background-size:20px 20px}#stage{display:block;width:100%;height:100%;touch-action:none;user-select:none;overflow:hidden}.handle{cursor:grab}.handle:active{cursor:grabbing}.stage-footer{display:flex;justify-content:space-between;gap:14px;align-items:center;padding:11px 20px;border-top:1px solid var(--border);font-size:10px;line-height:1.5;color:var(--muted)}.legend{display:flex;gap:12px;white-space:nowrap}.legend span{display:flex;align-items:center;gap:5px}.dot{width:7px;height:7px;border-radius:50%;background:var(--mint)}.dot.site{background:transparent;border:1px dashed #ffbd7b}.sidebar{display:grid;gap:14px}.card{padding:16px}.card-heading{display:flex;justify-content:space-between;align-items:center;gap:10px;margin-bottom:13px}.card-heading small{color:var(--muted);font-size:10px}.decision{display:grid;grid-template-columns:94px minmax(0,1fr);gap:9px 10px;font-size:11px;line-height:1.4;margin:0}.decision dt{color:var(--muted)}.decision dd{margin:0;font-family:ui-monospace,monospace;overflow-wrap:anywhere;color:#dde6f4}.warning{font-size:11px;line-height:1.6;color:var(--warning);background:#372b22;border:1px solid #624b34;border-radius:7px;padding:11px;margin-top:15px}.muted{font-size:11px;line-height:1.5;color:var(--muted)}.secondary-select{width:100%;font-size:11px;padding:7px 8px;margin-bottom:8px}#secondary{width:100%;height:185px;display:block;background:#0d1522;border-radius:6px}.secondary-state{font-size:10px;color:var(--mint);margin-top:8px}.view-row{padding:9px 0;border-bottom:1px solid #222f43}.view-row:last-child{border-bottom:0}.view-name{font-size:10px;color:#b8c6da;margin-bottom:5px}.view-value{font-size:11px;overflow-wrap:anywhere;display:block;color:var(--mint)}.view-fibre{font-size:10px;line-height:1.45;color:var(--muted);margin-top:4px;overflow-wrap:anywhere;max-height:60px;overflow:auto}.below-stage{display:grid;gap:16px;margin-top:16px}.history{display:flex;align-items:center;gap:6px;flex-wrap:wrap;min-height:23px}.history-chip{font:10px ui-monospace,monospace;padding:6px 8px;background:#1b2a3e;border-radius:4px;color:#baccdf}.model-details summary,.query-details summary{cursor:pointer;font-size:11px;color:var(--muted);margin-bottom:10px}.model-details pre{max-height:220px;overflow:auto;padding:12px;background:#0b1320;border-radius:6px}.thumbnails-card{padding:16px;margin-top:18px}.thumbnails{display:flex;gap:12px;overflow-x:auto;padding:12px 0 4px;scrollbar-color:#3e536b transparent}.thumbnail{flex:0 0 192px;background:#0d1522;padding:9px;text-align:left}.thumbnail-title{display:block;font:10px ui-monospace,monospace;color:#bacbe1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;margin-bottom:7px}.thumbnail svg{display:block;width:100%;height:130px}.queries{display:flex;gap:7px;flex-wrap:wrap}.query-button{padding:6px 8px;font:10px ui-monospace,monospace;background:#1a293f}.query-details{margin-top:14px}.query-details pre{max-height:230px;overflow:auto;padding:9px;background:#0b1320;border-radius:6px}.lift-result{margin-top:12px;font-size:11px;line-height:1.6;color:#b9d8ce;overflow-wrap:anywhere}.page-note{display:flex;justify-content:space-between;gap:20px;color:#7f91aa;font-size:10px;line-height:1.6;margin-top:18px}.page-note p{max-width:680px}.noscript{padding:20px;background:#4a2323;color:white}
@media(min-width:1500px){.stage-wrap{height:570px}.workbench{grid-template-columns:minmax(0,1fr) 350px}.thumbnail{flex-basis:220px}}
@media(max-width:1050px){.app{padding:18px}.toolbar{grid-template-columns:minmax(160px,1fr) minmax(160px,1fr) minmax(100px,.6fr)}.actions{grid-column:1/-1}.workbench{grid-template-columns:minmax(0,1fr) 280px}.stage-wrap{height:450px}.stage-footer{flex-wrap:wrap}.header .badge{display:none}}
@media(max-width:760px){.app{padding:12px}.header{margin-bottom:18px}.mark{width:39px;height:39px;border-radius:9px;font-size:13px}h1{font-size:19px}.subtitle{font-size:10px}.toolbar{grid-template-columns:1fr 1fr}.toolbar .field:first-child{grid-column:1/-1}.actions{grid-column:auto;align-self:end}.actions button{padding:9px}.workbench{grid-template-columns:1fr}.sidebar{grid-template-columns:1fr 1fr}.stage-wrap{height:390px}.stage-head{padding:14px}.gesture{padding:0 14px 10px}.stage-options{padding:10px 14px;gap:12px}.sidebar .card:first-child{grid-column:1/-1}.state-pill{font-size:10px}.page-note{display:block}.thumbnails-card{padding:12px}.thumbnail{flex-basis:174px}.card{padding:13px}}
@media(max-width:480px){.sidebar{grid-template-columns:1fr}.toolbar{grid-template-columns:1fr}.toolbar .field:first-child{grid-column:auto}.stage-wrap{height:330px}.stage-head{align-items:start;flex-direction:column;gap:9px}.state-pill{max-width:100%}.stage-footer{padding:10px 14px}.page-note p+p{margin-top:8px}}
"""

BODY = r"""
<main class="app">
 <header class="header">
  <div class="identity"><div class="mark">Q69</div><div><h1>Drag a model. Inspect the inverse.</h1><p class="subtitle">Speculative rendering, exact decisions, and geometric obstructions</p></div></div>
  <span class="badge">Self-contained · Offline</span>
 </header>
 <section class="toolbar" aria-label="Experiment controls">
  <label class="field"><span>System</span><select id="system" aria-label="Mathematical system"></select></label>
  <label class="field"><span>Rendering / geometry</span><select id="layout" aria-label="Rendering or continuous geometry"></select></label>
  <label class="field" id="finite-handle"><span>Target sites for</span><select id="handle" aria-label="Handle target sites"></select></label>
  <div class="actions"><button id="rewind" type="button">↶ Rewind</button><button id="reset" type="button">Reset</button></div>
 </section>
 <div class="workbench">
  <section>
   <div class="stage-shell">
    <div class="stage-head"><div><div class="kicker" id="stage-kicker"></div><h2 id="stage-title"></h2></div><span class="state-pill" id="state-pill"></span></div>
    <p class="gesture" id="gesture"></p>
    <div class="stage-options">
     <label class="check"><input type="checkbox" id="overlay" checked> Voronoi / medial overlay</label>
     <label class="check" id="ghost-label"><input type="checkbox" id="ghosts" checked> Candidate sites</label>
     <label class="check" id="continuous-memory" hidden><input type="checkbox" id="memory" checked> Continue phase lift</label>
    </div>
    <div class="stage-wrap"><svg id="stage" role="img" xmlns="http://www.w3.org/2000/svg"></svg></div>
    <div class="stage-footer"><div class="legend"><span><i class="dot"></i> draggable handle</span><span><i class="dot site"></i> target / ambiguity</span></div><span>Escape cancels · Rewind restores the previous commit</span></div>
   </div>
   <div class="below-stage">
    <section class="card"><div class="card-heading"><h3>Gesture history</h3><small>Committed state changes</small></div><div class="history" id="history"></div></section>
    <section class="card" id="lift-card" hidden><div class="card-heading"><h3>Coupled-view lift queries</h3><small>Exact finite fibres</small></div><div class="queries" id="lift-queries"></div><p class="lift-result" id="lift-result"></p></section>
    <section class="card"><details class="model-details"><summary>Current domain model / exact projection description</summary><pre id="model"></pre></details></section>
   </div>
  </section>
  <aside class="sidebar">
   <section class="card"><div class="card-heading"><h3>Inverse decision</h3><small>Live</small></div><dl class="decision" id="decision"></dl><div class="warning" id="warning" hidden></div></section>
   <section class="card" id="secondary-card"><div class="card-heading"><h3>Synchronized pane</h3></div><select class="secondary-select" id="secondary-layout" aria-label="Secondary synchronized rendering"></select><svg id="secondary" role="img" aria-label="Synchronized rendering" xmlns="http://www.w3.org/2000/svg"></svg><div class="secondary-state" id="secondary-state"></div></section>
   <section class="card" id="views-card"><div class="card-heading"><h3>Semantic views</h3><small>Same preview state</small></div><div id="views"></div></section>
   <section class="card" id="query-card" hidden><div class="card-heading"><h3>Exact rational queries</h3></div><div class="queries" id="queries"></div><details class="query-details"><summary>Independent checker certificate</summary><pre id="query-proof"></pre></details></section>
  </aside>
 </div>
 <section class="thumbnails-card" id="thumbnails-card"><div class="card-heading"><h3>All synchronized renderings</h3><small>Every pane follows the current preview · Click to select</small></div><div class="thumbnails" id="thumbnails"></div></section>
 <footer class="page-note"><p id="footer-note"></p><p>Finite ties use Unicode code-point state-ID order. Repainting displays endpoint records; this viewer makes no claim that all rewrite paths are homotopic.</p></footer>
</main>
<noscript><p class="noscript">This offline demonstrator needs JavaScript enabled. It makes no network requests.</p></noscript>
"""


def read_inputs(paths: list[Path]) -> list[tuple[Path, dict]]:
    files: list[Path] = []
    for path in paths:
        if path.is_dir():
            files.extend(sorted(path.glob("*.json")))
        elif path.is_file():
            files.append(path)
        else:
            raise ValueError(f"Input does not exist: {path}")
    systems: list[tuple[Path, dict]] = []
    seen: set[str] = set()
    for path in files:
        raw = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=no_duplicate_keys, parse_constant=reject_constant)
        if not isinstance(raw, dict) or raw.get("version") != 1 or raw.get("kind") not in {"finite", "continuous"}:
            raise ValueError(f"Not a schema-v1 system dataset: {path}")
        if raw["id"] in seen:
            raise ValueError(f"Duplicate system ID: {raw['id']}")
        seen.add(raw["id"])
        systems.append((path, raw))
    if not systems:
        raise ValueError("No system datasets found")
    return systems


def no_duplicate_keys(pairs: list[tuple[str, object]]) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def reject_constant(value: str) -> None:
    raise ValueError(f"Non-JSON numeric constant: {value}")


def validate_input(path: Path, canonical_text: str) -> dict:
    result = subprocess.run([sys.executable, "-I", str(ROOT / "checker.py"), "--validate", str(path)], capture_output=True, text=True, check=False)
    if result.returncode:
        raise ValueError(result.stderr.strip() or result.stdout.strip())
    verdict = json.loads(result.stdout)
    if verdict.get("validated") is not True or verdict.get("input_sha256") != sha256(canonical_text.encode("utf-8")).hexdigest():
        raise ValueError("The isolated validator did not bind to the compiler input")
    return verdict


def certify_queries(path: Path, system: dict) -> list[dict]:
    if system["kind"] != "continuous":
        return []
    checker = ROOT / "checker.py"
    out: list[dict] = []
    for candidate in system["candidates"]:
        for query in system.get("queries", []):
            point = query if isinstance(query, list) else query["point"]
            argv = [sys.executable, "-I", str(checker), "--project", str(path.resolve()), candidate["id"], *(str(x) for x in point)]
            result = subprocess.run(argv, capture_output=True, text=True, check=False)
            if result.returncode:
                raise ValueError(f"Independent query check failed for {system['id']}/{candidate['id']} at {point}: {result.stderr or result.stdout}")
            certificate = json.loads(result.stdout)
            out.append({"candidate": candidate["id"], "pointer": [str(x) for x in point], "certificate": certificate})
    return out


def compile_html(systems: list[tuple[Path, dict]], title: str) -> str:
    entries = []
    # Check immutable snapshots of the exact values embedded below, preventing a
    # concurrent rewrite of an input file from changing only its certificates.
    with tempfile.TemporaryDirectory(prefix="q69-compile-") as scratch:
        for index, (source, system) in enumerate(systems):
            canonical_text = json.dumps(system, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
            snapshot = Path(scratch) / f"system-{index}.json"
            snapshot.write_text(canonical_text, encoding="utf-8")
            verdict = validate_input(snapshot, canonical_text)
            entries.append({"system": system, "source": source.name, "validation": verdict, "certified_queries": certify_queries(snapshot, system)})
    serialized = json.dumps(entries, ensure_ascii=True, separators=(",", ":")).replace("<", "\\u003c")
    json_string_literal = json.dumps(serialized, ensure_ascii=True)
    runtime = (ROOT / "runtime.js").read_text(encoding="utf-8").replace("</script", "<\\/script")
    return ("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            "<meta name=\"color-scheme\" content=\"dark\"><meta name=\"description\" content=\"Offline Q69 speculative rendering and exact pointer inversion experiments.\">"
            f"<title>{html.escape(title)}</title><style>{STYLE}</style></head><body>{BODY}"
            f"<script>{runtime}</script><script>window.Q69_DATA=JSON.parse({json_string_literal});window.Q69App=Q69.mount(window.Q69_DATA);</script></body></html>\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", nargs="+", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--title", default="Q69 · Speculative rendering lab")
    args = parser.parse_args()
    try:
        systems = read_inputs(args.inputs)
        result = compile_html(systems, args.title)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(result, encoding="utf-8")
    except (ValueError, KeyError, OSError, json.JSONDecodeError) as exc:
        parser.exit(1, f"compile_demo: {exc}\n")
    print(json.dumps({"output": str(args.output), "systems": len(systems), "bytes": len(result.encode('utf-8')), "external_resources": 0}))


if __name__ == "__main__":
    main()
