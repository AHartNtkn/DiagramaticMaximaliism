"""Unified claim-only auxiliary search. Metadata is not given to proposers."""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import combinatorial
import linear
import real
import checker

RULES=('R_NORMALIZE','R_LIFT','R_ORTHOGONAL','R_SYMMETRY','R_SHEAR','R_DUAL','R_PARTITION','R_INDUCTION')
SCHEMA='q62.certificate.v1'

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False)

def semantic_claim(claim):
    if not isinstance(claim,dict): raise ValueError('claim must be a JSON mapping')
    fields={
      'real':('kind','variables','hypotheses','conclusion'),
      'count':('kind','variables','conclusion'),
      'tiling_recurrence':('kind','variables','board','conclusion'),
      'linear':('kind','A','b','conclusion'),
      'exposed_faces':('kind','table','dimension','conclusion')}
    kind=claim.get('kind')
    if kind not in fields: raise ValueError('unsupported formal claim kind')
    metadata={'title','name','id','family','description'}
    extras=set(claim)-set(fields[kind])-metadata
    if extras: raise ValueError('unsupported semantic claim fields: '+', '.join(sorted(extras)))
    source={k:deepcopy(claim[k]) for k in fields[kind] if k in claim}
    if kind=='real': source.setdefault('hypotheses',[])
    return source

def degree_obstruction(claim):
    if claim['kind']!='count': return None
    try:
        polynomials=[combinatorial._poly(claim['conclusion'][side]) for side in ('left','right')]
        degrees=[max((sum(e for _,e in m) for m in p),default=0) for p in polynomials]
        if min(degrees)<=2: return None
    except (ValueError,TypeError,KeyError):
        return None
    certificate={'type':'count_degree_obstruction','degrees':degrees,'constructors':['lattice_border','lattice_grid']}
    return {'status':'no_proof_in_grammar','certificate':certificate,
            'reason':'Both sides have polynomial degree above two and no sum binder. Neither rectangle proof constructor can conclude this claim.',
            'trace':[{'rule':'R_NORMALIZE','trigger':'test the invariant of every terminal rectangle construction','derived':certificate}]}

def conventions(certificate):
    if not certificate: return {'primitive':'none','scope':'No mathematical conclusion certified.'}
    typ=certificate.get('type',certificate.get('kind'))
    mapping={
      'real_sos':('orthogonal projection and Pythagoras','all real assignments in the declared domains; zero lengths and interval endpoints included'),
      'power_partition':('area partition by a monotone power graph and its inverse','all nonnegative inputs; zero-width rectangles included'),
      'real_counterexample':('order of signed endpoints on a common coordinate scale','one exact legal assignment refutes the universal claim'),
      'real_square_counterexample':('order of nonnegative lengths from their exact rational squares','one exact legal assignment refutes the universal claim; radicals are specified by their nonnegative squares'),
      'lattice_border':('one-to-one cell pairing of disjoint half-open border strips','all declared integer sizes, by an empty base rectangle and a uniform shell bijection'),
      'lattice_grid':('Cartesian cuts, translation and coordinate interchange','all declared nonnegative dimensions; zero-width intervals are empty'),
      'profile_recurrence':('unique local tiling choices and concatenation of profile paths','all board lengths, by a finite transfer-matrix identity and checked initial values'),
      'tile_leftover':('one-to-one pairing until one finite strip ends','one exact legal assignment with an explicit unmatched cell'),
      'profile_leftover':('complete finite tiling count versus the claimed count','one exact finite width refutes the asserted recurrence or initial value'),
      'linear':('nonnegative conic combination or separating hyperplane sign','all nonnegative solutions of the source equations, or one constructive solution'),
      'exposed_faces':('zero sets of nonnegative affine slacks, or rank of a forced diagonal slack minor','all rows and predicates; a rank obstruction quantifies over every possible layout'),
      'count_degree_obstruction':('degree invariant of the declared terminal construction grammar','no certificate using the two declared rectangle proof constructors; no claim about other geometry')}
    primitive,scope=mapping[typ]
    return {'primitive':primitive,'scope':scope,'display_arithmetic':'SVG samples use floating point; mathematical verification uses exact certificates.'}

def _wrap(result,source,disabled):
    result['schema']=SCHEMA
    result['claim']=source
    result['claim_sha256']=hashlib.sha256(canonical(source).encode()).hexdigest()
    result['disabled_rules']=sorted(disabled)
    result['rules_used']=list(dict.fromkeys(t['rule'] for t in result.get('trace',[])))
    result['accounting']={'supplied_by_claim':source,
        'derived_by_engine':{'certificate_sha256':hashlib.sha256(canonical(result.get('certificate')).encode()).hexdigest(),'rules':result['rules_used']},
        'supplied_by_medium':conventions(result.get('certificate')),
        'scope_warrant':'independent exact checker required' if result['status']!='unknown' else 'uncertified search failure'}
    return result

def solve(claim,disabled=frozenset()):
    source=semantic_claim(claim)
    disabled=frozenset(disabled)
    if not disabled.issubset(RULES): raise ValueError('unknown discovery rule in ablation')
    kind=source['kind']
    if kind=='real': result=real.discover(source,disabled)
    elif kind in ('count','tiling_recurrence'): result=combinatorial.discover(source,disabled)
    elif kind=='linear': result=linear.discover(source,disabled)
    else: result=linear.discover_faces(source,disabled)
    if result['status']=='unknown' and 'R_NORMALIZE' not in disabled:
        obstruction=degree_obstruction(source)
        if obstruction is not None: result=obstruction
    result=_wrap(result,source,disabled)
    try:
        checker.verify_record(result,source)
    except (ValueError,KeyError,TypeError,IndexError,ZeroDivisionError,OverflowError,RecursionError) as error:
        result=_wrap({'status':'unknown','certificate':None,'trace':[],
                      'reason':'The independent kernel rejected the proposed construction: '+str(error)},source,disabled)
        checker.verify_record(result,source)
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('claim'); p.add_argument('--output'); p.add_argument('--disable',action='append',default=[])
    a=p.parse_args(); claim=json.loads(Path(a.claim).read_text())
    result=solve(claim,a.disable); data=json.dumps(result,indent=2)+'\n'
    if a.output: Path(a.output).write_text(data)
    else: print(data,end='')

if __name__=='__main__': main()
