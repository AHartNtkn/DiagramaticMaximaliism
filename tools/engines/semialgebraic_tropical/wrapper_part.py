# Strict certificate protocol; appended to the exact arithmetic implementation.
import argparse
import hashlib
import json
import sys
from pathlib import Path


def q89_canonical(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(',', ':'), allow_nan=False)


def q89_no_decimal(value):
    raise ValueError('JSON decimals and nonfinite numbers are forbidden')


def q89_unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate JSON key: ' + key)
        result[key] = value
    return result


def q89_read(path):
    raw = Path(path).read_text(encoding='utf-8')
    if len(raw) > 64000000:
        raise ValueError('JSON file exceeds verifier resource limit')
    return json.loads(raw, object_pairs_hook=q89_unique, parse_float=q89_no_decimal, parse_constant=q89_no_decimal)


def q89_wall_labels(result, job):
    if job.get('root_polynomial') is None:
        return result
    level = len(result['variables']) - 1
    cells = result['cells']
    generic_degree = result['elimination']['polynomials'][job['root_polynomial']]['degree']
    walls = []
    lower_dimensional = []
    for cell in cells:
        if cell['level'] != level or cell['kind'] != 'section' or cell['parent'] is None:
            continue
        siblings = cells[cell['parent']]['children']
        index = siblings.index(cell['id'])
        if index == 0 or index + 1 == len(siblings):
            continue
        left, right = cells[siblings[index-1]], cells[siblings[index+1]]
        if 'root_count' not in cell:
            continue
        labels = []
        degree_loss = cell['specialized_degree'] < generic_degree
        if degree_loss:
            labels.append('degree_loss')
        real = cell['real_repeated_root_count']
        nonreal = cell.get('nonreal_repeated_root_count', 0)
        adjacent_squarefree = (left.get('complex_multiple_root_count') == 0 and
                               right.get('complex_multiple_root_count') == 0 and
                               left['specialized_degree'] == generic_degree and
                               right['specialized_degree'] == generic_degree)
        if real == 'infinite':
            labels.append('nullified')
        elif not adjacent_squarefree and (real > 0 or nonreal > 0):
            labels.append('persistent_or_adjacent_degeneracy')
            if left['root_count'] != right['root_count']:
                labels.append('count_change_with_degenerate_neighbors')
        elif real > 0:
            labels.append('real_count_change' if left['root_count'] != right['root_count'] else 'real_collision_equal_side_counts')
            if nonreal > 0:
                labels.append('mixed_real_and_nonreal_collision')
        elif nonreal > 0:
            if not degree_loss and left['root_count'] == right['root_count']:
                labels.append('complex_only_collision')
            else:
                labels.append('nonreal_collision_with_degree_or_count_change')
        if labels:
            record = {'cell':cell['id'],'left_cell':left['id'],'right_cell':right['id'],
                      'left_count':left['root_count'],'wall_count':cell['root_count'],
                      'right_count':right['root_count'],'labels':labels,
                      'cell_dimension':cell['dimension'],'adjacent_sector_dimension':left['dimension']}
            if cell['dimension'] == level-1 and left['dimension'] == level and right['dimension'] == level:
                walls.append(record)
            else:
                lower_dimensional.append(record)
    result['wall_classification'] = {'scope':'Adjacent sectors in a stack across a section of the last free coordinate; vertical cross-stack incidence is not inferred.','walls':walls,'lower_dimensional_fiber_comparisons':lower_dimensional}
    return result


def q89_cad(job):
    if ('formula' in job and job['formula'] is None) or ('root_polynomial' in job and job['root_polynomial'] is None):
        raise ValueError('optional CAD fields must be omitted rather than null')
    result = q89_wall_labels(ra_dispatch(job), job)
    if len(job['variables']) == 3 and job.get('root_polynomial') is not None and len(job.get('quantifiers', [])) <= 1:
        swapped = dict(job)
        swapped['variables'] = [job['variables'][1],job['variables'][0],job['variables'][2]]
        swapped['polynomials'] = [[[t[0],t[2],t[1],t[3]] for t in polynomial] for polynomial in job['polynomials']]
        other = q89_wall_labels(ra_dispatch(swapped), swapped)
        result['transposed_wall_atlas'] = {'coordinate_order':swapped['variables'],
            'scope':'Second cylindrical chart for walls vertical in the first parameter order. This is an atlas, not a general cross-stack adjacency graph.',
            'decomposition':other}
    return result


def q89_input(value):
    if not isinstance(value, dict) or set(value) != {'schema', 'jobs'}:
        raise ValueError('input requires exactly schema and jobs')
    if value['schema'] != 'q89.exact.v1':
        raise ValueError('unsupported schema')
    if not isinstance(value['jobs'], list) or not value['jobs']:
        raise ValueError('jobs must be a nonempty array')
    if len(value['jobs']) > 512:
        raise ValueError('job count exceeds verifier resource limit')
    result = []
    for job in value['jobs']:
        if not isinstance(job, dict) or not isinstance(job.get('kind'), str):
            raise ValueError('job must be a typed record')
        if job['kind'] == 'tropical':
            result.append(tv_dispatch(job))
        elif job['kind'] == 'polynomial_identity':
            result.append(ex_identity(job))
        elif job['kind'] in ('affine_pullback', 'plane_double_cover'):
            result.append(ex_dispatch(job))
        elif job['kind'] in ('univariate', 'cad'):
            result.append(q89_cad(job) if job['kind']=='cad' else ra_dispatch(job))
        else:
            raise ValueError('unknown job kind: ' + job['kind'])
    return result


def q89_synthesize(value):
    claims = q89_input(value)
    digest = hashlib.sha256(q89_canonical(value).encode('ascii')).hexdigest()
    return {'schema': 'q89.certificate.v1', 'input_sha256': digest, 'claims': claims}


def q89_verify(value, certificate):
    if not isinstance(certificate, dict) or set(certificate) != {'schema', 'input_sha256', 'claims'}:
        raise ValueError('certificate fields are invalid')
    if certificate['schema'] != 'q89.certificate.v1':
        raise ValueError('certificate schema is invalid')
    expected = q89_synthesize(value)
    if q89_canonical(expected) != q89_canonical(certificate):
        raise ValueError('certificate differs from exact recomputation')
    return {'accepted': True, 'input_sha256': expected['input_sha256'], 'jobs_checked': len(expected['claims'])}


def q89_main():
    parser = argparse.ArgumentParser(description='Exact rational and algebraic certificate checker')
    parser.add_argument('input')
    parser.add_argument('certificate', nargs='?')
    parser.add_argument('--synthesize', action='store_true')
    args = parser.parse_args()
    try:
        value = q89_read(args.input)
        if args.synthesize:
            if args.certificate is not None:
                raise ValueError('synthesis writes to standard output')
            answer = q89_synthesize(value)
        else:
            if args.certificate is None:
                raise ValueError('verification requires a certificate path')
            answer = q89_verify(value, q89_read(args.certificate))
        sys.stdout.write(q89_canonical(answer) + '\n')
        return 0
    except (ValueError, TypeError, KeyError, IndexError, ZeroDivisionError, ArithmeticError, OSError, RecursionError) as error:
        sys.stderr.write(type(error).__name__ + ': ' + str(error) + '\n')
        return 2


if __name__ == '__main__':
    sys.exit(q89_main())
