"""Executable inputs. These names label test cases; the builder never reads them."""

EVEN = ['000', '011', '101', '110']
ODD = ['001', '010', '100', '111']
ORDER = ['000', '100', '110', '111']

def pair(changed=False):
    return {'nodes': [{'id':'P','vars':['x','y','z'],'rows':list(EVEN)},
                      {'id':'D','vars':['y','z','w'],'rows':ORDER + (['011'] if changed else [])}],
            'edges':[['P','D']]}

def mixed(n):
    if n < 1:
        raise ValueError('n must be positive')
    nodes, edges = [], []
    for i in range(1,n+1):
        nodes.extend([{'id':f'O{i}','vars':[f'x{i-1}',f'y{i}',f'z{i}'],'rows':list(ODD)},
                      {'id':f'D{i}','vars':[f'y{i}',f'z{i}',f'x{i}'],'rows':list(ORDER)}])
        edges.append([f'O{i}',f'D{i}'])
        if i > 1:
            edges.append([f'D{i-1}',f'O{i}'])
    return {'nodes':nodes,'edges':edges}

def homogeneous(n, parity=False):
    nodes=[{'id':f'N{i}','vars':[f's{2*i}',f's{2*i+1}',f's{2*i+2}'],
            'rows':list(EVEN if parity else ORDER)} for i in range(n)]
    return {'nodes':nodes, 'edges':[[f'N{i-1}',f'N{i}'] for i in range(1,n)]}

def flag_comb(n):
    nodes, edges = [], []
    for i in range(n):
        d=f'D{i}'
        nodes.append({'id':d,'vars':[f's{2*i}',f's{2*i+1}',f's{2*i+2}'],'rows':list(ORDER)})
        if i:
            edges.append([f'D{i-1}',d])
        for j in (2*i+1,2*i+2):
            p=f'P{j}'
            nodes.append({'id':p,'vars':[f's{j-1}',f's{j}',f'p{j}'],'rows':list(EVEN)})
            edges.append([d,p])
    return {'nodes':nodes,'edges':edges}
