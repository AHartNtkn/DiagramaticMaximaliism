"""Charged symbolic baselines. Inputs remain raw membership rows."""
from math import ceil


def pack(row, word_bits=64):
    if word_bits < 1:
        raise ValueError('invalid bit row or word width')
    words = [0] * ceil(len(row) / word_bits)
    for i, value in enumerate(row):
        if value not in (0, 1):
            raise ValueError('invalid bit row or word width')
        words[i // word_bits] |= int(value) << (i % word_bits)
    return {'n': len(row), 'word_bits': word_bits, 'words': words,
            'source_bits_read': len(row), 'pack_word_operations': 2 * len(row),
            'stored_bits': len(words) * word_bits}


def bitset_join(left, right, successor=False):
    if (left['n'], left['word_bits']) != (right['n'], right['word_bits']):
        raise ValueError('incompatible packed rows')
    w, n, operations = left['word_bits'], left['n'], 0
    for i, a in enumerate(left['words']):
        b = right['words'][i]
        expanded = b
        if successor:
            following = right['words'][i + 1] if i + 1 < len(right['words']) else 0
            expanded = b | (b >> 1) | ((following & 1) << (w - 1))
            operations += 5  # two ORs, two shifts, and the low-bit AND
        hit = a & expanded
        operations += 1
        if hit:
            low = (hit & -hit).bit_length() - 1
            operations += 1  # the declared word primitive ctz
            name = i*w + low + 1
            if name > n:
                raise AssertionError('nonzero padding')
            other = name
            if successor:
                other += 1 - ((b >> low) & 1)
                operations += 2
            return {'kind':'witness','pair':[name,other],'word_operations':operations}
    return {'kind':'negative','word_operations':operations}


def endpoints(row):
    runs, opened = [], None
    for i, bit in enumerate(row, 1):
        if bit not in (0, 1):
            raise ValueError('non-Boolean row')
        if bit and opened is None:
            opened = i
        if not bit and opened is not None:
            runs.append([opened, i-1])
            opened = None
    if opened is not None:
        runs.append([opened, len(row)])
    width = max(1, len(row).bit_length())
    return {'n':len(row),'runs':runs,'source_bits_read':len(row),
            'stored_endpoint_bits':2*width*len(runs),
            'count_bits':max(1,(len(runs)+1).bit_length()),
            'note':'allocated list length is reported; a fixed drawing must also reserve its declared capacity'}


def endpoint_join(left, right, successor=False):
    if left['n'] != right['n']:
        raise ValueError('different universes')
    i = j = steps = 0
    while i < len(left['runs']) and j < len(right['runs']):
        steps += 1
        a, z = left['runs'][i]
        b, y = right['runs'][j]
        b0 = max(1, b-int(successor))
        if z < b0:
            i += 1
        elif y < a:
            j += 1
        else:
            x = max(a, b0)
            return {'kind':'witness','pair':[x,max(x,b)],'run_pair_steps':steps,
                    'comparison_upper_bound':6*steps}
    return {'kind':'negative','run_pair_steps':steps,'comparison_upper_bound':6*steps}


def known_partner_table(relation, left_catalogue, right_row):
    """Explicit changed workload: the complete left catalogue is public and charged.

    All answers are computed before selecting a catalogue partner. Fresh left
    rows absent from the catalogue require the ordinary fallback.
    """
    n, comparisons, records = len(relation), 0, []
    for left in left_catalogue:
        answer = None
        for a in range(n):
            for b in range(n):
                comparisons += 1
                if left[a] and right_row[b] and relation[a][b]:
                    answer = [a+1,b+1]
                    break
            if answer is not None:
                break
        records.append(answer)
    w = max(1,n.bit_length())
    return {'records':records,'public_catalogue_bits':len(left_catalogue)*n,
            'right_source_bits_read':n,'pair_tests':comparisons,
            'answer_bits':len(left_catalogue)*(1+2*w),
            'right_membership_bits_for_named_verification':n,
            'catalogue_id_bits':max(1,(max(1,len(left_catalogue))-1).bit_length())}
