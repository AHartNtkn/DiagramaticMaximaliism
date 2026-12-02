#!/usr/bin/env python3
"""Build the deterministic, network-free baseline explorer."""
import json
from pathlib import Path


def main():
    root=Path(__file__).resolve().parent
    datasets=[]
    for name in ['world1','world2','world3']:
        datasets.append({'name':name,'input':json.loads((root/'data'/(name+'.input.json')).read_text()),'certificate':json.loads((root/'data'/(name+'.certificate.json')).read_text())})
    data=json.dumps({'datasets':datasets},sort_keys=True,separators=(',',':'),ensure_ascii=True).replace('</','<\\/')
    text=(root/'explorer_template.html').read_text(encoding='utf-8')
    for key,value in [('__DATA__',data),('__EXACT__',(root/'exact.js').read_text()),('__VIEWER__',(root/'viewer.js').read_text())]:
        text=text.replace(key,value)
    (root/'explorer.html').write_text(text,encoding='utf-8')


if __name__=='__main__':
    main()
