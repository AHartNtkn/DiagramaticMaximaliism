#!/usr/bin/env python3
"""Dedicated black-box rejection tests against an isolated checker process."""
import copy
import json
import subprocess
import sys
import tempfile
from pathlib import Path


def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'))+'\n'


def alter(value,key):
    if isinstance(value,dict):
        if key in value:
            value[key]={'forged':True}
            return True
        return any(alter(v,key) for v in value.values())
    if isinstance(value,list):
        return any(alter(v,key) for v in value)
    return False


def main():
    root=Path(__file__).resolve().parent
    datasets={name:(json.loads((root/'data'/(name+'.input.json')).read_text()),json.loads((root/'data'/(name+'.certificate.json')).read_text())) for name in ['world1','world2','world3']}
    cases=[('world1',0,k) for k in ['matrix','P','L','D','inertia','signature']]
    cases += [('world1',15,k) for k in ['isolators','projection_operator','truth_cells','wall_classification','transposed_wall_atlas','sample']]
    cases += [('world2',0,k) for k in ['truth','witness_child','nullified_indices']]
    cases += [('world3',1,k) for k in ['balance','primitive_direction','weight','support_slacks','oval_count','nesting','finite_parameter_certified']]
    rejected=0
    with tempfile.TemporaryDirectory(prefix='q89-forgery-') as directory:
        work=Path(directory)
        (work/'checker.py').write_bytes((root/'checker.py').read_bytes())
        def verify(input_text,certificate_text):
            (work/'input.json').write_text(input_text,encoding='ascii')
            (work/'certificate.json').write_text(certificate_text,encoding='ascii')
            proc=subprocess.run([sys.executable,'-I','checker.py','input.json','certificate.json'],cwd=work,capture_output=True,text=True,check=False)
            return proc.returncode
        for name,index,key in cases:
            source,certificate=datasets[name]
            forged=copy.deepcopy(certificate)
            if not alter(forged['claims'][index],key):
                raise RuntimeError('missing forgery target '+key)
            if verify(canonical(source),canonical(forged))==0:
                raise RuntimeError('accepted forged '+key)
            rejected+=1
        source,certificate=datasets['world1']
        for bad in ['{"schema":"q89.exact.v1","schema":"q89.exact.v1","jobs":[]}',
                    '{"schema":"q89.exact.v1","jobs":[0.0]}',
                    '{"schema":"q89.exact.v1","jobs":[NaN]}','{}','[1,2]']:
            if verify(bad,canonical(certificate))==0:
                raise RuntimeError('accepted malformed input')
            rejected+=1
        good=canonical(source)
        if verify(good,canonical(certificate))!=0:
            raise RuntimeError('positive control was rejected')
    print(json.dumps({'status':'passed','forgeries_rejected':rejected,'isolated_positive_controls':1},sort_keys=True))


if __name__=='__main__':
    main()
