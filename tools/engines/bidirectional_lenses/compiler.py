"""Compile exact sources to certificates and a complete offline workbench."""
import argparse
import json
from pathlib import Path
import engine
import lp_backend

HERE = Path(__file__).resolve().parent


def compile_source(source):
    if source.get('schema') != 'q73-source-v1':
        raise ValueError('Unsupported source schema')
    lp_models=[]
    for item in source.get('lp_models',[]):
        report={'id':item['id'],'analysis':lp_backend.analyze(item['model']),
                'dependencies':[lp_backend.dependencies(item['model'],i)
                                for i in item.get('dependency_indices',[])]}
        if 'nearest_queries' in item:
            report['nearest']=[lp_backend.lift(item['model'],w,{'metric':'euclidean'})
                               for w in item['nearest_queries']]
        lp_models.append(report)
    return {'schema':'q73-certificate-v1','source_sha256':engine.digest(source),
            'worlds':[engine.compile_world(w) for w in source.get('worlds',[])],
            'lp_models':lp_models}


def render_html(source):
    template = (HERE/'workbench.template.html').read_text()
    data = json.dumps(source, separators=(',', ':'), ensure_ascii=True).replace('<','\\u003c')
    scripts = '\n'.join((HERE/p).read_text() for p in ('runtime.js','lp_runtime.js','ui.js'))
    if '</script' in scripts.lower():
        raise ValueError('Embedded runtime may not close its script tag')
    return template.replace('/*Q73_DATA*/', 'const Q73_SOURCE = '+data+';').replace('/*Q73_RUNTIME*/',scripts)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source');p.add_argument('certificate');p.add_argument('--html')
    a=p.parse_args();source=json.loads(Path(a.source).read_text());cert=compile_source(source)
    path=Path(a.certificate);path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(cert,sort_keys=True,separators=(',',':'))+'\n')
    if a.html:
        h=Path(a.html);h.parent.mkdir(parents=True,exist_ok=True);h.write_text(render_html(source))
    print(json.dumps({'status':'compiled','finite_worlds':len(cert['worlds']),
                      'states':sum(w['states'] for w in cert['worlds']),
                      'updates':sum(len(w['updates']) for w in cert['worlds']),
                      'dependency_queries':sum(len(w['dependencies']) for w in cert['worlds']),
                      'lp_models':len(cert['lp_models']),'certificate':str(path),'html':a.html}))


if __name__=='__main__':
    main()
