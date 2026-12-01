#!/usr/bin/env python3
"""Generate exact execution artifacts for every data specification present."""
import hashlib
import pathlib
import compiler

ROOT = pathlib.Path(__file__).resolve().parent


def main():
    catalogue = []
    reports = []
    names = set()
    for path in sorted((ROOT / 'specs').glob('*.json')):
        raw = path.read_bytes()
        spec = compiler.loads(raw.decode('utf-8'))
        compiler.validate_spec(spec)
        digest = hashlib.sha256(raw).hexdigest()
        catalogue.append({'spec': spec, 'spec_sha256': digest, 'examples': spec['examples']})
        for example in spec['examples']:
            name = example['name']
            if name in names or pathlib.Path(name).name != name:
                raise ValueError('duplicate or unsafe example name')
            names.add(name)
            run = compiler.execute(spec, example['input'], example['policy'])
            run['spec_sha256'] = digest
            (ROOT / 'runs' / (name + '.json')).write_text(compiler.dumps(run), encoding='utf-8')
            reports.append({'name': name, 'spec': path.name, **run['summary'],
                            'attempts': len(run['attempts'])})
    (ROOT / 'catalogue.json').write_text(compiler.dumps(catalogue), encoding='utf-8')
    (ROOT / 'evidence' / 'example-results.json').write_text(compiler.dumps(reports), encoding='utf-8')
    print(compiler.dumps({'status': 'generated', 'worlds': len(catalogue), 'runs': len(reports),
                         'steps': sum(x['steps'] for x in reports), 'illegal_attempts': sum(x['attempts'] for x in reports)}), end='')


if __name__ == '__main__':
    main()
