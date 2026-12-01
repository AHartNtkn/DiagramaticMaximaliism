from math import comb as fm_comb
from fractions import Fraction as FMQ


def fm_assert(condition,message):
    if not condition:raise ValueError('Fano motion: '+message)


def fm_layout(t):
    t=FMQ(t)
    y=4-4*t;circle=-(25*t*t-32*t+16)/(4-4*t)
    return {'points':{'A':['0','4'],'B':['-3','0'],'C':['3','0'],'D':['0','0'],
                      'E':[str(3*t),str(y)],'F':[str(-3*t),str(y)],'O':['0',str(y/(1+t))]},
            'circle':['0',str(circle),'0']}


def verify_fano_motion(cert, fano):
    fm_assert(all(type(cert[k]) is int for k in ['triangle_family_minimum_crossings','outside_apices_sector_minimum','start_crossings','end_crossings']), 'counts must be integers')
    fm_assert(type(cert['decomposition']) is list and all(type(v) is int for v in cert['decomposition']), 'decomposition counts must be integers')
    fm_assert(cert['kind']=='fano_motion' and cert['parameter_interval']==['2/5','1/2'],'wrong family interval')
    fm_assert(cert['start_parameter']=='1/2' and cert['end_parameter']=='2/5','wrong endpoints')
    expected={'t':[0,1],'one_minus_t':[1,-1],'one_plus_t':[1,1],
              'apex_outside':[16,-25],'center_inside':[16,-23,25]}
    fm_assert(set(cert['positive_polynomials'])==set(expected),'missing positivity facts')
    a,b=FMQ(2,5),FMQ(1,2)
    for key,c in expected.items():
        row=cert['positive_polynomials'][key];n=len(c)-1
        fm_assert(row['power_coefficients']==list(map(str,c)),'wrong family polynomial')
        fm_assert(all(type(v) is str and str(FMQ(v))==v for v in row['bernstein_coefficients']), 'noncanonical Bernstein rational')
        # Recover power coefficients in t from submitted Bernstein coefficients.
        beta=list(map(FMQ,row['bernstein_coefficients']))
        fm_assert(len(beta)==n+1 and all(v>0 for v in beta),'not a strict Bernstein positivity certificate')
        for t in [a+(b-a)*FMQ(j,n+1) for j in range(n+1)]:
            u=(t-a)/(b-a)
            from_power=sum(FMQ(c[i])*t**i for i in range(n+1))
            from_bernstein=sum(beta[k]*fm_comb(n,k)*u**k*(1-u)**(n-k) for k in range(n+1))
            fm_assert(from_power==from_bernstein,'Bernstein polynomial differs')
    for key,t in [('start','1/2'),('end','2/5'),('lower_witness','5/6')]:
        fm_assert(cert[key]==fm_layout(t),'wrong parameterized coordinates')
    fm_assert(cert['lower_witness_parameter']=='5/6','wrong lower witness parameter')
    by_id={v['id']:v for v in fano['realizations']}
    for key,name,count in [('start','six_segments_one_circle',5),('end','rational_incircle_three_crossings',3),
                           ('lower_witness','rational_apex_inside_two_crossings',2)]:
        r=by_id[name]
        fm_assert(r['points']==cert[key]['points'],'motion endpoint not linked to incidence certificate')
        circles=[v['equation'] for v in r['primitives'].values() if v['kind']=='circle']
        fm_assert(circles==[cert[key]['circle']],'motion circle not linked')
        fm_assert(r['intersection_counts']['unmarked_pair_crossings']==count,'motion endpoint crossing count differs')
    fm_assert(cert['triangle_family_minimum_crossings']==2 and cert['outside_apices_sector_minimum']==3,
              'wrong triangle-family lower bound')
    fm_assert(cert['start_crossings']==5 and cert['end_crossings']==3 and cert['decomposition']==[2,1,2],
              'wrong family/sector/excess decomposition')
    # The exact family lower-bound theorem is proved in PROOFS.md:
    # O lies in the open disk; at most one triangle vertex does; each outside
    # vertex supplies a distinct unmarked circle crossing on its segment to O.
    return {'triangle_family_minimum':2,'outside_sector_minimum':3,'start_count':5,'end_count':3,'decomposition':[2,1,2]}
