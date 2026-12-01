#!/usr/bin/env python3
"""Derive a Q61 certificate and one completely offline interactive HTML page."""
import argparse
import hashlib
import json
from pathlib import Path


def canonical(data):
    return json.dumps(data,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False)


def backend(spec):
    if spec.get('kind') in ('algebra','order'):
        import finite_backend
        return finite_backend
    import continuous_backend
    return continuous_backend


def build_certificate(spec):
    model=backend(spec); model.validate(spec); state=model.initial(spec)
    certificate=dict(schema='q61/1',source=spec,
                     source_sha256=hashlib.sha256(canonical(spec).encode('utf-8')).hexdigest(),
                     initial_state=state,initial_observation=model.observe(spec,state),
                     analysis=model.analyze(spec),replay=[])
    for action in model.replay_actions(spec):
        state=model.step(spec,state,action)
        certificate['replay'].append(dict(action=action,state=state,observation=model.observe(spec,state)))
    return certificate


def write_products(spec,output):
    from compile_html import render
    certificate=build_certificate(spec); output=Path(output); output.mkdir(parents=True,exist_ok=True)
    safe=spec['id']
    if not safe or any(c not in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-' for c in safe):
        raise ValueError('id must be an ASCII file-safe identifier')
    cert_path=output/(safe+'.certificate.json'); html_path=output/(safe+'.html')
    cert_path.write_text(json.dumps(certificate,indent=2,ensure_ascii=True,allow_nan=False)+'\n',encoding='utf-8')
    html_path.write_text(render(certificate),encoding='utf-8')
    return {'id':safe,'certificate':str(cert_path),'html':str(html_path),'replay_steps':len(certificate['replay'])}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('spec',type=Path)
    parser.add_argument('--out',type=Path,default=Path('generated'))
    args=parser.parse_args()
    spec=json.loads(args.spec.read_text(encoding='utf-8'))
    print(json.dumps(write_products(spec,args.out),sort_keys=True))


if __name__=='__main__': main()
