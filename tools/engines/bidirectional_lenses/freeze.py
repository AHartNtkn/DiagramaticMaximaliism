"""Create once, or verify, the pre-holdout SHA-256 source freeze."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
FILES=(
    'engine.py','compiler.py','runtime.js','ui.js','workbench.template.html',
    'lp_backend.py','lp_runtime.js','lp_validator.py','domain_check.py','checker.py',
    'worlds.py','build_inputs.py','freeze.py','run_all.py',
    'test_core.py','test_worlds.py','test_domaincheck.py','test_checker.py',
    'test_lp.py','test_lp_certificates.py','test_node.js','test_ui.js','test_browser.js',
    'fixtures/controls.json',
)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(path=None):
    path=ROOT/'freeze-manifest.json' if path is None else Path(path)
    document=json.loads(path.read_text())
    if document.get('schema')!='q73-freeze-v1' or not isinstance(document.get('files'),dict):
        raise ValueError('Invalid freeze manifest')
    if 'checker.py' not in document['files']:
        raise ValueError('The checker must be frozen')
    for name,expected in document['files'].items():
        relative=Path(name)
        if relative.is_absolute() or '..' in relative.parts or str(relative)!=name:
            raise ValueError('Unsafe manifest path')
        file=path.parent/relative
        if not file.is_file() or sha(file)!=expected:
            raise ValueError('Frozen file changed or missing: '+name)
    return {'valid':True,'files':len(document['files']),'manifest_sha256':sha(path),
            'created_utc':document.get('created_utc')}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['create','verify'])
    args=parser.parse_args();manifest=ROOT/'freeze-manifest.json'
    if args.action=='create':
        if manifest.exists():
            raise SystemExit('Refusing to overwrite an existing freeze. A changed engine needs a new experiment and a new unseen holdout.')
        if (ROOT/'fixtures/holdout.json').exists() or (ROOT/'holdout/encode.py').exists():
            raise SystemExit('Holdout already exists; cannot claim a pre-selection freeze')
        missing=[name for name in FILES if not (ROOT/name).is_file()]
        if missing:
            raise SystemExit('Missing sources: '+', '.join(missing))
        data={'schema':'q73-freeze-v1','created_utc':datetime.now(timezone.utc).isoformat(),
              'selection_status':'No fourth system selected or encoded for this experiment at creation; selection follows this manifest. Invalidated earlier experiments, if any, are retained under experiments/.',
              'files':{name:sha(ROOT/name) for name in sorted(FILES)}}
        manifest.write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')
    print(json.dumps(verify(manifest),sort_keys=True))


if __name__=='__main__':
    main()
