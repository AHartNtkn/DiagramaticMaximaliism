#!/usr/bin/env python3
"""Build the Q72 offline demonstrator from raw specifications and checked certs.

The generator never selects a mathematical world by name. Source-bound
certificates are independently checked in isolated Python before embedding.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys


BASE = Path(__file__).resolve().parent


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False)


def reject_float(value):
    raise ValueError('Floating JSON number is forbidden: ' + value)


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'), parse_float=reject_float,
                      parse_constant=reject_float)


def script_json(value):
    # JSON is a JavaScript expression, but HTML's script end-tag parser runs
    # before JavaScript. Escaping '<' also protects notes/titles from that parser.
    return canonical(value).replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026').replace('\u2028', '\\u2028').replace('\u2029', '\\u2029')


STYLE = r"""
:root{color-scheme:dark;--bg:#07111f;--panel:#0d1a2d;--stroke:#273c58;--text:#e4edf8;--muted:#9aafc8;--cyan:#67e8f9}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:15px/1.5 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}#q72-app{max-width:1480px;margin:0 auto;padding:38px 28px 70px}.app-header{max-width:960px;margin-bottom:26px}.eyebrow{color:var(--cyan);font-size:11px;font-weight:750;letter-spacing:.2em}h1{font-size:clamp(28px,3.4vw,46px);line-height:1.12;letter-spacing:-.035em;font-weight:650;margin:12px 0 16px}h2{font-size:17px;font-weight:650;letter-spacing:-.015em;margin:0 0 14px}h3{font-size:14px;margin:0 0 12px}.lede{color:var(--muted);font-size:16px;max-width:840px}.toolbar{display:flex;flex-wrap:wrap;align-items:center;gap:10px}.toolbar label{display:flex;gap:10px;align-items:center;color:var(--muted);font-size:12px}.toolbar>label:first-child{flex:1;min-width:280px}.toolbar>label:first-child select{width:100%}select,button,input[type=text]{font:inherit;color:var(--text);background:#12233b;border:1px solid #35506f;border-radius:6px;padding:9px 12px}select{max-width:100%;font-size:13px}button{cursor:pointer;font-size:12px;font-weight:650}button:hover{background:#1a3554}button:disabled,input:disabled{opacity:.45;cursor:not-allowed}input[type=range]{accent-color:var(--cyan);min-width:100px;cursor:pointer}input:focus,select:focus,button:focus{outline:2px solid #67e8f9;outline-offset:2px}.status{padding:12px 0;color:#bad3ed;font-size:12px;min-height:43px;margin:5px 0 14px}.error{color:#fda4af!important}.plot-grid{display:grid;grid-template-columns:1fr 1fr;gap:18px}.card{background:var(--panel);border:1px solid var(--stroke);border-radius:12px;padding:20px;margin-bottom:18px;min-width:0}.card-heading{display:flex;justify-content:space-between;gap:12px;align-items:center;min-height:40px}.card-heading h2{margin-bottom:0}.axes{display:flex;gap:8px;align-items:center}.axes label{display:flex;gap:5px;align-items:center;font-size:11px;color:var(--muted)}.axes select{font-size:11px;padding:4px;max-width:110px}svg{display:block;width:100%;height:auto;aspect-ratio:4/3;touch-action:none;user-select:none}.drag-handle{cursor:grab}.drag-handle:active{cursor:grabbing}.caption{font-size:11px;line-height:1.6;color:var(--muted);margin:12px 0 0}.legend{display:flex;flex-wrap:wrap;gap:4px 16px;font-size:10px;margin-top:5px;max-height:60px;overflow:auto}.legend span:before{content:"— ";font-weight:800}.state-grid{display:grid;grid-template-columns:1fr 1fr;gap:18px}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:12px/1.7 ui-monospace,SFMono-Regular,Consolas,monospace;margin:0;color:#c7daef;max-height:380px;overflow:auto}.sliders{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:12px 24px}.slider-row{display:grid;grid-template-columns:48px 1fr 86px;align-items:center;gap:10px;font-size:12px}.slider-row input[type=text]{font:12px ui-monospace,monospace;min-width:0;width:86px;padding:7px}.slider-row span{overflow:hidden;text-overflow:ellipsis}table{border-collapse:collapse;width:100%;font-size:12px;text-align:left;table-layout:fixed}th{color:var(--muted);font-weight:500;padding:9px 10px;border-bottom:1px solid var(--stroke)}td{padding:9px 10px;border-bottom:1px solid #1b2d45;overflow-wrap:anywhere}th:first-child,td:first-child{width:23%}th:nth-child(2),td:nth-child(2){width:38%;font-family:ui-monospace,monospace}#q72-motion-report{margin-top:18px}#q72-progress{flex:1}#q72-motion{max-width:65%;min-width:200px}.corner{border-top:1px solid var(--stroke);padding:20px 0}.corner:first-child{border-top:0;padding-top:0}.corner .toolbar{margin-top:12px}.corner button{padding:6px 10px}.notes p{font-size:12px;color:var(--muted);max-width:1100px}.fatal{color:#fda4af;white-space:pre-wrap;border:1px solid #9f1239;padding:24px}
@media(max-width:850px){#q72-app{padding:24px 14px 50px}.plot-grid,.state-grid{grid-template-columns:1fr}.card{padding:15px}.toolbar>label:first-child{min-width:100%}h1{font-size:32px}#q72-motion{max-width:100%}}
@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto}}
"""


def generate(spec_paths, certificate_paths, output, checker=None):
    checker = Path(checker or BASE / 'checker.py').resolve()
    specs = [load(path) for path in spec_paths]
    if not specs:
        raise ValueError('At least one raw specification is required')
    by_hash = {}
    for path in certificate_paths:
        certificate = load(path)
        digest = certificate.get('spec_sha256')
        if not isinstance(digest, str) or digest in by_hash:
            raise ValueError('Certificate hash is missing or duplicated: ' + str(path))
        by_hash[digest] = (Path(path).resolve(), certificate)
    certificates = []
    verified = 0
    for source, spec in zip(spec_paths, specs):
        digest = hashlib.sha256(canonical(spec).encode('utf-8')).hexdigest()
        entry = by_hash.get(digest)
        if entry:
            path, certificate = entry
            result = subprocess.run([sys.executable, '-I', str(checker), str(Path(source).resolve()), str(path)],
                                    text=True, capture_output=True)
            if result.returncode:
                raise ValueError('Independent checker rejected ' + str(source) + ':\n' + result.stdout + result.stderr)
            certificates.append(certificate)
            verified += 1
        else:
            certificates.append(None)
    if certificate_paths and verified != len(certificate_paths):
        raise ValueError('A supplied certificate has no matching raw specification')
    # Validate the renderer's algebra/scene contract before producing a page.
    validation = subprocess.run(['node', '-e',
                                 "const R=require(process.argv[1]);const fs=require('node:fs');"
                                 "for(const s of R.parseJSON(fs.readFileSync(0,'utf8')))R.validateSpec(s);",
                                 str(BASE / 'runtime.js')], input=canonical(specs), text=True, capture_output=True)
    if validation.returncode:
        raise ValueError('Runtime rejected raw input:\n' + validation.stderr)
    runtime = (BASE / 'runtime.js').read_text(encoding='utf-8')
    if '</script' in runtime.lower():
        raise ValueError('Runtime includes an unsafe HTML script end tag')
    payload = script_json(canonical({'specs': specs, 'certificates': certificates}))
    bootstrap = "\nconst Q72_DATA = Q72.parseJSON(" + payload + ");\ntry {\n globalThis.Q72_UI = Q72.mount(Q72_DATA.specs, Q72_DATA.certificates, document);\n} catch(error) {\n const p=document.createElement('pre');p.className='fatal';p.textContent='Cannot initialize demonstrator: '+error.message;document.body.appendChild(p);throw error;\n}\n"
    html = '<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="dark"><title>Q72 · Exact Hybrid Dragging</title><style>' + STYLE + '</style></head><body><main id="q72-app"></main><noscript>This demonstrator requires JavaScript. It uses no network resources.</noscript><script>\n' + runtime + bootstrap + '</script></body></html>\n'
    target = Path(output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html, encoding='utf-8')
    return {'output': str(target), 'systems': len(specs), 'verified_certificates': verified, 'bytes': target.stat().st_size}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--specs', nargs='+', type=Path)
    parser.add_argument('--certificates', nargs='+', type=Path)
    parser.add_argument('--output', type=Path, default=BASE / 'demo.html')
    parser.add_argument('--checker', type=Path, default=BASE / 'checker.py')
    args = parser.parse_args(argv)
    specs = args.specs or sorted((BASE / 'worlds').glob('*.json'))
    if args.certificates is not None:
        certificates = args.certificates
    elif args.specs is None:
        certificates = [BASE / 'certificates' / p.name for p in specs if (BASE / 'certificates' / p.name).exists()]
    else:
        certificates = []
    try:
        print(json.dumps(generate(specs, certificates, args.output, args.checker), sort_keys=True))
    except (ValueError, OSError, KeyError, TypeError) as error:
        print(str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
