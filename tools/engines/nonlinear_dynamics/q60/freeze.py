"""Hash every executable source, inference rule, test, specification and proof contract."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
OMIT_DIRS={'artifacts','reports','holdout','context','__pycache__'}
CONTRACTS={'VOCABULARY.md','SCHEMA.md','SCOPE-PROOFS.md','DEVELOPER-API.md','IMPLEMENTATION-PLAN.md','README.md','request.md','requirements.txt'}


def canonical(data):return json.dumps(data,sort_keys=True,separators=(',',':'),ensure_ascii=True)
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def source_paths(root=ROOT):
    paths=[]
    for path in root.rglob('*'):
        rel=path.relative_to(root)
        if not path.is_file() or any(part in OMIT_DIRS or part.startswith('.') for part in rel.parts):continue
        if path.suffix in {'.py','.fragment','.js','.css','.sh','.mjs','.cjs'} or rel.parts[0] in {'specs','proofs','templates','tests'} or str(rel) in CONTRACTS:
            paths.append(str(rel))
    return sorted(paths)


def aggregate(files):return hashlib.sha256(canonical(files).encode()).hexdigest()


def verify_holdout(manifest_path,root=ROOT,manifest=None):
    spec_path=root/'holdout'/'spec.json';record_path=root/'holdout'/'selection.json'
    if not spec_path.exists() and not record_path.exists():return None
    if not spec_path.is_file() or not record_path.is_file():raise ValueError('holdout input and selection record must both exist')
    manifest=manifest or json.loads(manifest_path.read_text())
    record=json.loads(record_path.read_text())
    if record.get('schema')!='q60-holdout-selection-v1':raise ValueError('unknown holdout selection schema')
    if record.get('manifest_sha256')!=sha(manifest_path):raise ValueError('holdout record identifies a different freeze manifest')
    spec=json.loads(spec_path.read_text());input_digest=hashlib.sha256(canonical(spec).encode()).hexdigest()
    if record.get('input_sha256')!=input_digest:raise ValueError('holdout input differs from its selection record')
    selected=datetime.datetime.fromisoformat(record['selected_utc'])
    frozen=datetime.datetime.fromisoformat(manifest['created_utc'])
    if selected.tzinfo is None or frozen.tzinfo is None or selected<=frozen:raise ValueError('holdout selection was not recorded strictly after the freeze')
    for name in ['excluded_family','selection_method','rationale']:
        if not isinstance(record.get(name),str) or not record[name].strip():raise ValueError('missing holdout selection disclosure: '+name)
    return {'status':'verified','input_sha256':input_digest,'selection_sha256':sha(record_path),
            'selected_utc':record['selected_utc'],'excluded_family':record['excluded_family']}


def create(path):
    if path.exists():raise ValueError('refusing to replace an existing freeze manifest')
    if (ROOT/'holdout'/'spec.json').exists():raise ValueError('holdout was encoded before this freeze')
    for required in ['checker.py','synthesize.py','render.py','experiments.py','audit_intervals.py','reproduce.py',
                     'VOCABULARY.md','SCHEMA.md','SCOPE-PROOFS.md']:
        if not (ROOT/required).is_file():raise ValueError('missing required pre-freeze file '+required)
    files={name:sha(ROOT/name) for name in source_paths()}
    manifest={'schema':'q60-freeze-v1','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
              'files':files,'aggregate_sha256':aggregate(files),
              'holdout_encoded':False,'selection_policy':'One excluded nonlinear family selected and encoded only after this manifest is issued; unchanged replay including honest failure.'}
    path.write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
    return {'status':'frozen','files':len(files),'aggregate_sha256':manifest['aggregate_sha256'],'manifest_sha256':sha(path)}


def verify(path,root=ROOT):
    manifest=json.loads(path.read_text())
    if manifest['schema']!='q60-freeze-v1':raise ValueError('unknown freeze schema')
    if set(source_paths(root))!=set(manifest['files']):raise ValueError('source inventory changed after freeze')
    for name,expected in manifest['files'].items():
        if sha(root/name)!=expected:raise ValueError('frozen file changed: '+name)
    if aggregate(manifest['files'])!=manifest['aggregate_sha256']:raise ValueError('aggregate manifest digest mismatch')
    return {'status':'verified','files':len(manifest['files']),'aggregate_sha256':manifest['aggregate_sha256'],'manifest_sha256':sha(path),
            'holdout_selection':verify_holdout(path,root,manifest)}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['create','verify']);parser.add_argument('manifest',nargs='?',default='freeze-manifest.json')
    args=parser.parse_args()
    print(json.dumps(create(Path(args.manifest)) if args.action=='create' else verify(Path(args.manifest)),sort_keys=True))
