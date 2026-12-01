"""Freeze executable discovery/verifier/renderer bytes before holdout selection."""
import argparse
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import platform

ROOT=Path(__file__).resolve().parent
DOCS=['DESIGN.md','README.md','VOCABULARY.md','SCHEMA.md','PROOFS.md','requirements.txt']
EVIDENCE=['bundle.json','verification.json','ablations.json','forgeries.json','isolated-replays.json',
          'renaming.json','gallery-validation.json','unit-tests.log']

def digest(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def code_paths(root):
    return sorted(p.relative_to(root).as_posix() for p in root.rglob('*')
                  if p.is_file() and p.suffix in ('.py','.js') and '__pycache__' not in p.parts)

def required_paths(root):
    return sorted(set(code_paths(root)+DOCS+
        [p.relative_to(root).as_posix() for p in (root/'claims').glob('*.json')]+
        ['results/'+p for p in EVIDENCE]))

def verify_manifest(root,manifest):
    root=Path(root).resolve()
    if manifest.get('schema')!='q62.freeze.v1': raise ValueError('invalid manifest schema')
    if code_paths(root)!=manifest.get('code_paths'): raise ValueError('executable inventory changed after freeze')
    entries=manifest.get('files')
    if not isinstance(entries,dict) or not entries: raise ValueError('empty manifest')
    if sorted(entries)!=required_paths(root): raise ValueError('manifest omits or adds a required frozen file')
    for rel,entry in entries.items():
        path=Path(rel)
        if path.is_absolute() or '..' in path.parts or path.as_posix()!=rel: raise ValueError('invalid manifest path')
        file=root/path
        if not file.is_file() or digest(file)!=entry['sha256'] or file.stat().st_size!=entry['bytes']:
            raise ValueError('frozen bytes changed: '+rel)
    return {'verified':True,'files':len(entries),'executable_files':len(manifest['code_paths'])}

def verify(root=ROOT):
    root=Path(root); path=root/'freeze-manifest.json'
    manifest=json.loads(path.read_text())
    return {**verify_manifest(root,manifest),'manifest_sha256':digest(path),'created_at':manifest['created_at']}

def create(root=ROOT):
    root=Path(root)
    if any((root/'blind'/name).exists() for name in ['claim.json','selection.json','attempt.json','result.json','run.json']):
        raise ValueError('holdout already selected or attempted; prospective freeze cannot be recreated')
    if (root/'freeze-manifest.json').exists(): raise ValueError('freeze already exists; do not silently replace it')
    sources=code_paths(root)
    paths=required_paths(root)
    files={}
    for rel in sorted(set(paths)):
        p=root/rel
        if not p.is_file(): raise ValueError('preselection file missing: '+rel)
        files[rel]={'sha256':digest(p),'bytes':p.stat().st_size}
    manifest={'schema':'q62.freeze.v1','created_at':datetime.now(timezone.utc).isoformat(),
      'protocol':'Select exactly one new theorem after this manifest; run frozen code without changes; retain an honest failure.',
      'selection_constraints':['Only the input schema and training claims may guide formal encoding.',
                               'Do not read generator/checker/renderer implementations while choosing the theorem.',
                               'Choose a theorem class absent from the training corpus, not a coefficient or name variant.',
                               'No replacement theorem and no postselection tuning.'],
      'environment':{'python':platform.python_version(),'sympy':'1.14.0','checker_dependencies':'Python standard library'},
      'code_paths':sources,'files':files,
      'postselection_outputs':['blind/*.json','results/gallery-bundle.json','gallery.html','Q62-resolution.md'],
      'chronology_limit':'SHA-256 verifies byte identity; the execution/selection records provide chronology, not external notarization.'}
    (root/'freeze-manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
    return verify(root)

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('action',choices=['create','verify']); a=p.parse_args()
    print(json.dumps(create() if a.action=='create' else verify(),indent=2))

if __name__=='__main__': main()
