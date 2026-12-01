#!/usr/bin/env python3
"""Replay saved certificates with one copied checker and no sibling source files."""
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parent

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    paths=sorted((ROOT/'certificates').glob('*.json'))+sorted((ROOT/'strata').glob('*.json'))
    if not paths:
        raise ValueError('no saved reports')
    results=[]
    with tempfile.TemporaryDirectory(prefix='q66-standalone-') as temporary:
        checker=Path(temporary)/'checker.py';shutil.copyfile(ROOT/'checker.py',checker)
        for path in paths:
            process=subprocess.run([sys.executable,'-I',str(checker),str(path)],
                   cwd=temporary,capture_output=True,text=True,timeout=120)
            if process.returncode:
                raise RuntimeError(str(path.relative_to(ROOT))+': '+process.stdout+process.stderr)
            response=json.loads(process.stdout)
            if response.get('accepted') is not True:
                raise RuntimeError('checker did not accept '+str(path))
            results.append({'path':str(path.relative_to(ROOT)),'sha256':digest(path),
                            'checker':response})
    # The derived ledgers bind exact certificate bytes; their universal claims
    # are proved in PROOFS.md, and their instance witnesses are checked below.
    from build_ledgers import ledger
    ledger_count=0
    for path in sorted((ROOT/'ledgers').glob('*.json')):
        saved=json.loads(path.read_text());source=ROOT/saved['primary_certificate']
        cert=json.loads(source.read_text())
        expected=ledger(cert,saved['primary_certificate'],digest(source))
        if saved!=expected:
            raise ValueError('law ledger differs from checked certificate: '+str(path))
        ledger_count+=1
    from build_explorer import make_bundle
    bundle=make_bundle(ROOT)
    for entry in bundle['controls']:
        if entry['spec']['kind']=='family':
            if entry['strata']['input']!=entry['spec']:
                raise ValueError('strata input does not match raw family')
        elif entry['certificate']['input']!=entry['spec']:
            raise ValueError('fixed certificate input does not match raw control')
    text=(ROOT/'explorer.html').read_text()
    embedded=json.loads(re.search(r'<script id="q66-data" type="application/json">([\s\S]*?)</script>',text).group(1))
    if embedded!=bundle:
        raise ValueError('offline explorer embeds stale or altered certificate data')
    result={'schema':'q66/replay1','checker_sha256':digest(ROOT/'checker.py'),
      'isolated_command':'python3 -I <temporary-directory>/checker.py <absolute-certificate>',
      'temporary_directory_contents':['checker.py'],'reports':results,
      'law_ledgers_bound':ledger_count,'html_data_matches_current_reports':True,
      'fixed_replays':sum(r['checker']['schema']=='q66/1' for r in results),
      'stratum_replays':sum(r['checker']['schema']=='q66/strata1' for r in results)}
    (ROOT/'results'/'isolated-replay.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ['reports','isolated_command']}))

if __name__=='__main__':main()
