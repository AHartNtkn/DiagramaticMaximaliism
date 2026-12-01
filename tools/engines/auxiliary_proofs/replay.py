"""One-command verification of the frozen Q62 experiment and holdout."""
import json
from pathlib import Path
import subprocess
import shutil
import freeze
import run_suite
import run_holdout
import gallery

def verify_gallery(root):
    root=Path(root)
    expected=run_holdout.expected_gallery_bundle(root)
    shipped=json.loads((root/'results/gallery-bundle.json').read_text())
    if run_holdout.canonical(shipped)!=run_holdout.canonical(expected): raise ValueError('gallery omitted or altered a training/holdout record')
    html=gallery.build(expected)
    if (root/'gallery.html').read_bytes()!=html.encode('utf-8'): raise ValueError('distributed gallery bytes differ from frozen renderer and checked data')
    return freeze.digest(root/'gallery.html')

def main():
    root=Path(__file__).resolve().parent
    manifest=freeze.verify()
    training=run_suite.run(write=False)
    holdout=run_holdout.run(replay=True)
    html_digest=verify_gallery(root)
    if not shutil.which('node'): raise RuntimeError('Node.js 18+ is required to replay the gallery interaction tests')
    p=subprocess.run(['node','gallery_smoke.js','results/gallery-bundle.json'],cwd=root,text=True,capture_output=True)
    if p.returncode: raise RuntimeError('gallery replay failed: '+p.stderr+p.stdout)
    gallery_receipt=json.loads(p.stdout)
    if gallery_receipt['html_sha256']!=html_digest: raise ValueError('gallery smoke checked different HTML bytes')
    freeze.verify()
    print(json.dumps({'manifest':manifest,'training':training,'gallery':gallery_receipt,'holdout':holdout,'verified':True},indent=2))

if __name__=='__main__': main()
