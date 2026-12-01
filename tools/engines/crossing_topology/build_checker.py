#!/usr/bin/env python3
"""Assemble the standalone checker from audited, namespaced sections."""
from pathlib import Path

ROOT=Path(__file__).resolve().parent
PARTS=['braid_verify_fragment.py','incidence_verify_fragment.py','graph_verify_fragment.py',
       'protocol_verify_fragment.py','fano_motion_verify_fragment.py','bundle_verify_fragment.py','checker_cli.py']

def main():
    text='#!/usr/bin/env python3\n# Q63 standalone checker. Standard library only; no sibling imports.\n'
    text+='\n\n'.join((ROOT/name).read_text() for name in PARTS)
    (ROOT/'checker.py').write_text(text)
    print('Assembled checker.py from '+str(len(PARTS))+' self-contained sections')

if __name__=='__main__':main()
