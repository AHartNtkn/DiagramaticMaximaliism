"""Independent binary drawings, exact observation-only readers, and charged edits.

Python 3.10+, standard library. Names are 1-based; data addresses are 0-based.
The reader receives no membership row, source-dependent index, or suggested cell.
The source rows used by the replay checker are separate audit inputs.
"""
from __future__ import annotations

from copy import deepcopy
from bisect import bisect_left
from math import comb, isqrt

MODES = {'bitmap': 0, 'edges': 1, 'relationtree': 2, 'runrank': 3, 'rectangles': 4}


def bits(value, width):
    if not 0 <= value < (1 << width):
        raise ValueError('integer does not fit the declared field')
    return [(value >> j) & 1 for j in range(width)]


def next_power(n):
    return 1 << (max(1, n) - 1).bit_length()


def row_runs(row):
    out = []
    start = None
    for i, bit in enumerate(list(row) + [0], 1):
        if bit and start is None:
            start = i
        elif not bit and start is not None:
            out.append([start, i - 1])
            start = None
    return out


def _valid_row(row, n):
    out = list(row)
    if len(out) != n or any(type(x) not in (int, bool) or x not in (0, 1) for x in out):
        raise ValueError('expected a raw length-n Boolean membership row')
    return [int(x) for x in out]


def _groups(matrix):
    # Stable binary radix sort: deterministic O(n^2) scalar work, no hash
    # lookup assumption. The final ordering of groups is first left name.
    n = len(matrix)
    order = list(range(n))
    for column in range(n-1, -1, -1):
        zero, one = [], []
        for index in order:
            (one if matrix[index][column] else zero).append(index)
        order = zero + one
    classes = []
    for index in order:
        if not any(matrix[index]):
            continue
        if classes and matrix[classes[-1][0][0]-1] == matrix[index]:
            classes[-1][0].append(index+1)
        else:
            classes.append(([index+1], [j+1 for j, bit in enumerate(matrix[index]) if bit]))
    classes.sort(key=lambda entry: entry[0][0])
    groups, offset = [], 0
    for left, right in classes:
        width = next_power(max(len(left), len(right)))
        groups.append({'left': left, 'right': list(right), 'offset': offset, 'width': width})
        offset += 2 * width - 1
    return groups, offset


def compile_relation(matrix, mode='auto', k=None):
    """Consume an explicit table, before either object or question is known."""
    n = len(matrix)
    if n < 1:
        raise ValueError('n must be positive')
    relation = [_valid_row(row, n) for row in matrix]
    if k is not None and (type(k) is not int or not 0 <= k <= n):
        raise ValueError('k must be an integer in [0,n]')
    d_identity = sum(relation[i][j] != int(i == j) for i in range(n) for j in range(n))
    d_successor = sum(relation[i][j] != int(j == i or j == i + 1)
                      for i in range(n) for j in range(n))
    kind = 'identity' if not d_identity else 'successor' if not d_successor else 'explicit'
    requested = mode
    groups, group_cells = _groups(relation)
    if mode == 'auto':
        if k is not None:
            mode = 'runrank'
        elif not groups:
            mode = 'rectangles'
        elif kind in ('identity', 'successor'):
            mode = 'relationtree'
        elif len(groups) + 2 * (next_power(n).bit_length() - 1) + 2 < n:
            mode = 'rectangles'
        else:
            mode = 'bitmap'
    if mode not in MODES:
        raise ValueError('unknown layout')
    if mode != 'runrank' and k is not None:
        raise ValueError('a run promise is used only by runrank or auto')
    if mode == 'runrank' and k is None:
        k = n
    edges = [[i + 1, j + 1] for i in range(n) for j in range(n) if relation[i][j]]
    count = sum(comb(n + 1, 2 * r) for r in range(min(k, (n + 1) // 2) + 1)) if mode == 'runrank' else None
    p = next_power(n)
    size = {'bitmap': n, 'edges': len(edges), 'relationtree': 2 * p - 1 + n,
            'runrank': (count - 1).bit_length() if count is not None else 0,
            'rectangles': group_cells}[mode]
    w = max(1, max(n, size, 4, k or 0).bit_length())
    header = 4 * w + 1
    columns = isqrt(size + header)
    columns += columns * columns < size + header
    columns = max(1, columns)
    inner_rows = (size + header + columns - 1) // columns
    neighbors = [[j + 1 for j in range(n) if relation[i][j]] for i in range(n)]
    incoming = [[i + 1 for i in range(n) if relation[i][j]] for j in range(n)]
    nw = max(1, n.bit_length())
    # These lists are retained public indexes and are explicitly charged.
    index_bits = 2 * (n + len(edges)) * nw
    aw = max(1, size.bit_length())
    edge_locations = {'left':[[] for _ in range(n)], 'right':[[] for _ in range(n)]} if mode == 'edges' else {}
    leaf_locations = {'left':[[] for _ in range(n)], 'right':[[] for _ in range(n)]} if mode == 'rectangles' else {}
    if mode == 'edges':
        index_bits += 2 * len(edges) * nw
        for address, (a, b) in enumerate(edges):
            edge_locations['left'][a-1].append(address)
            edge_locations['right'][b-1].append(address)
        index_bits += 2*n*aw + 2*len(edges)*aw
    if mode == 'rectangles':
        index_bits += sum((len(g['left']) + len(g['right'])) * nw + 3 * max(1, size.bit_length())
                          for g in groups)
        for g in groups:
            for side in ('left','right'):
                for leaf, name in enumerate(g[side]):
                    leaf_locations[side][name-1].append([g['offset'],g['width'],leaf])
        index_bits += 2*n*aw + 3*aw*sum(len(g['left'])+len(g['right']) for g in groups)
    return {'format': 'independent-layers-v1', 'n': n, 'relation': relation, 'mode': mode,
            'requested_mode': requested, 'k': k, 'relation_kind': kind,
            'difference_counts': [d_identity, d_successor], 'm': len(edges),
            'neighbors': neighbors, 'incoming': incoming,
            'edge_locations': edge_locations, 'leaf_locations': leaf_locations,
            'edges': edges if mode == 'edges' else [],
            'groups': groups if mode == 'rectangles' else [],
            'rank_count': count, 'data_cells': size, 'tree_width': p,
            'header_width': w, 'header_bits': header, 'columns': columns,
            'inner_rows': inner_rows, 'footprint': (columns + 2) * (inner_rows + 2),
            'public_relation_bits': n * n, 'public_index_bits': index_bits,
            'preprocess_entries_read': n * n,
            'preprocess_note': 'table validation/classification/grouping takes O(n^2) scalar work; rank arithmetic is separate'}


def _tree(leaves, width):
    out = [0] * (2 * width)
    out[width:width + len(leaves)] = leaves
    for v in range(width - 1, 0, -1):
        out[v] = out[2 * v] | out[2 * v + 1]
    return out[1:]


def rank_runs(n, runs):
    boundaries = [b for l, r in runs for b in (l - 1, r)]
    offset = sum(comb(n + 1, 2 * t) for t in range(len(runs)))
    return offset + sum(comb(b, j) for j, b in enumerate(boundaries, 1))


def unrank_runs(n, k, rank):
    if rank < 0:
        raise ValueError('negative code')
    r = 0
    while r <= min(k, (n + 1) // 2):
        width = comb(n + 1, 2 * r)
        if rank < width:
            break
        rank -= width
        r += 1
    else:
        raise ValueError('unused rank code')
    boundaries = [0] * (2 * r)
    ceiling = n
    for j in range(2 * r, 0, -1):
        lo, hi = j - 1, ceiling
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if comb(mid, j) <= rank:
                lo = mid
            else:
                hi = mid - 1
        boundaries[j - 1] = lo
        rank -= comb(lo, j)
        ceiling = lo - 1
    if rank:
        raise ValueError('invalid combinatorial rank')
    return [[boundaries[j] + 1, boundaries[j + 1]] for j in range(0, 2 * r, 2)]


def _header(c, side):
    w = c['header_width']
    fields = (c['n'], c['data_cells'], MODES[c['mode']], c['n'] if c['k'] is None else c['k'])
    return [bit for value in fields for bit in bits(value, w)] + [int(side == 'right')]


def grid_address(c, address):
    if not 0 <= address < c['data_cells']:
        raise IndexError('data address outside the finite grid')
    t = c['header_bits'] + address
    y, x = divmod(t, c['columns'])
    return (y + 1) * (c['columns'] + 2) + x + 1


def make_grid(c, side, data):
    width, height = c['columns'] + 2, c['inner_rows'] + 2
    grid = [int(x == 0 or x == width - 1 or y == 0 or y == height - 1)
            for y in range(height) for x in range(width)]
    for t, bit in enumerate(_header(c, side) + data):
        y, x = divmod(t, c['columns'])
        grid[(y + 1) * width + x + 1] = bit
    return grid


def load(c, side, row):
    """Independent loader: no partner row and no eventual question argument."""
    if side not in ('left', 'right'):
        raise ValueError('side must be left or right')
    n, mode = c['n'], c['mode']
    row = _valid_row(row, n)
    metrics = {'source_bits_read': n, 'payload_cells_written': c['data_cells'],
               'retained_source_index_bits': 0, 'relation_terms_examined': 0,
               'tree_or_operations': 0, 'binomial_terms': 0}
    if mode == 'bitmap':
        data = row[:]
    elif mode == 'edges':
        endpoint = int(side == 'right')
        data = [row[e[endpoint] - 1] for e in c['edges']]
    elif mode == 'relationtree':
        if side == 'left':
            leaves = row
        else:
            leaves = [int(any(row[j - 1] for j in ns)) for ns in c['neighbors']]
            # Upper-bound term charge, including skipped terms of short-circuit any.
            metrics['relation_terms_examined'] = c['m']
        data = _tree(leaves, c['tree_width']) + row
        metrics['tree_or_operations'] = c['tree_width'] - 1
    elif mode == 'runrank':
        runs = row_runs(row)
        if len(runs) > c['k']:
            raise ValueError('raw row violates the public run promise')
        data = bits(rank_runs(n, runs), c['data_cells'])
        metrics['binomial_terms'] = 3 * len(runs)
        metrics['runs'] = len(runs)
    else:
        data = []
        for g in c['groups']:
            data += _tree([row[i - 1] for i in g[side]], g['width'])
            metrics['tree_or_operations'] += g['width'] - 1
    assert len(data) == c['data_cells']
    grid = make_grid(c, side, data)
    metrics.update({'occupied_payload': sum(data), 'occupied_grid': sum(grid),
                    'addressable_footprint': len(grid), 'grid_cells_initialized': len(grid),
                    'transient_source_bits': n,
                    'retained_payload_mirror_bits': len(data),
                    'serialized_layer_binary_bits':len(data)+len(grid),
                    'probe_device_snapshot_bits':len(grid)})
    return {'side': side, 'data': data, 'grid': grid, 'metrics': metrics}


class ProbeDevice:
    """Captures only grid bits. In particular it has no source row to disclose."""
    def __init__(self, convention, left, right):
        if left['side'] != 'left' or right['side'] != 'right':
            raise ValueError('layers have the wrong side')
        self._c = convention
        self._grids = (tuple(left['grid']), tuple(right['grid']))

    def __call__(self, address):
        p = grid_address(self._c, address)
        return self._grids[0][p], self._grids[1][p]


def _cache_copy(cache):
    cache = cache or {'left': {}, 'right': {}}
    return {s: {int(a): int(b) for a, b in cache.get(s, {}).items()} for s in ('left', 'right')}


class Reader:
    def __init__(self, convention, probe, cache=None):
        self.c = convention
        self.probe = probe
        self.cache = _cache_copy(cache)
        self.probes = []
        self.work = {'relation_tests': 0, 'run_comparisons': 0, 'rank_decode_calls': 0}

    def observe(self, address):
        if address not in self.cache['left'] or address not in self.cache['right']:
            left, right = self.probe(address)
            self.probes.append({'address': address, 'left': left, 'right': right})
            self.cache['left'][address] = left
            self.cache['right'][address] = right
        return self.cache['left'][address], self.cache['right'][address]

    def bit(self, side, address):
        if address not in self.cache[side]:
            self.observe(address)
        return self.cache[side][address]

    def overlap(self, address):
        # A cached zero on the retained layer already excludes this rectangle.
        if self.cache['left'].get(address) == 0 or self.cache['right'].get(address) == 0:
            return False
        return self.observe(address) == (1, 1)

    def _decode(self, side):
        rank = sum(self.bit(side, j) << j for j in range(self.c['data_cells']))
        self.work['rank_decode_calls'] += 1
        return unrank_runs(self.c['n'], self.c['k'], rank)

    def verify(self, a, b):
        c = self.c
        if type(a) is not int or type(b) is not int or not (1 <= a <= c['n'] and 1 <= b <= c['n']):
            raise ValueError('names must be integers in [1,n]')
        self.work['relation_tests'] += 1
        value = False
        if c['relation'][a - 1][b - 1]:
            mode = c['mode']
            if mode == 'bitmap':
                value = bool(self.bit('left', a - 1) and self.bit('right', b - 1))
            elif mode == 'edges':
                x, y = self.observe(bisect_left(c['edges'], [a, b]))
                value = bool(x and y)
            elif mode == 'relationtree':
                t = 2 * c['tree_width'] - 1
                value = bool(self.bit('left', c['tree_width'] + a - 2) and self.bit('right', t + b - 1))
            elif mode == 'runrank':
                value = (any(l <= a <= r for l, r in self._decode('left')) and
                         any(l <= b <= r for l, r in self._decode('right')))
            else:
                offset, width, leaf = c['leaf_locations']['left'][a-1][0]
                locations = c['leaf_locations']['right'][b-1]
                other = locations[bisect_left(locations, [offset, -1, -1])]
                value = bool(self.bit('left', offset + width + leaf - 1) and
                             self.bit('right', other[0] + other[1] + other[2] - 1))
        return {'kind': 'verified', 'value': bool(value)}

    def _rows_find(self, a, b):
        n, kind = self.c['n'], self.c['relation_kind']
        if kind in ('identity', 'successor'):
            for i in range(n):
                for j in range(i, min(n, i + (2 if kind == 'successor' else 1))):
                    self.work['relation_tests'] += 1
                    if a[i] and b[j]:
                        return {'kind': 'witness', 'pair': [i + 1, j + 1]}
        else:
            for i in range(n):
                for j in self.c['neighbors'][i]:
                    self.work['relation_tests'] += 1
                    if a[i] and b[j - 1]:
                        return {'kind': 'witness', 'pair': [i + 1, j]}
        return {'kind': 'negative'}

    def _run_find(self, left, right):
        kind = self.c['relation_kind']
        if kind not in ('identity', 'successor'):
            a, b = [0] * self.c['n'], [0] * self.c['n']
            for l, r in left:
                a[l - 1:r] = [1] * (r - l + 1)
            for l, r in right:
                b[l - 1:r] = [1] * (r - l + 1)
            return self._rows_find(a, b)
        i = j = 0
        shift = int(kind == 'successor')
        while i < len(left) and j < len(right):
            self.work['run_comparisons'] += 1
            l, r = left[i]
            s, t = right[j]
            low = max(1, s - shift)
            if r < low:
                i += 1
            elif t < l:
                j += 1
            else:
                a = max(l, low)
                b = max(a, s)
                return {'kind': 'witness', 'pair': [a, b]}
        return {'kind': 'negative'}

    def _select(self, side, group):
        v, p, offset = 1, group['width'], group['offset']
        while v < p:
            v = 2 * v if self.bit(side, offset + 2 * v - 1) else 2 * v + 1
        if not self.bit(side, offset + v - 1):
            raise ValueError('inconsistent OR tree')
        index = v - p
        return group[side][index]

    def find(self):
        c, mode = self.c, self.c['mode']
        if c['m'] == 0:
            return {'kind': 'negative'}
        if mode == 'bitmap':
            for i in range(c['n']):
                self.observe(i)
            return self._rows_find([self.cache['left'][i] for i in range(c['n'])],
                                   [self.cache['right'][i] for i in range(c['n'])])
        if mode == 'edges':
            for address, pair in enumerate(c['edges']):
                if self.overlap(address):
                    return {'kind': 'witness', 'pair': pair[:]}
        elif mode == 'runrank':
            return self._run_find(self._decode('left'), self._decode('right'))
        elif mode == 'relationtree':
            p, t = c['tree_width'], 2 * c['tree_width'] - 1
            stack = [1]
            while stack:
                v = stack.pop()
                if not self.overlap(v - 1):
                    continue
                if v < p:
                    stack.extend((2 * v + 1, 2 * v))
                else:
                    a = v - p + 1
                    for b in c['neighbors'][a - 1]:
                        self.work['relation_tests'] += 1
                        if self.bit('right', t + b - 1):
                            return {'kind': 'witness', 'pair': [a, b]}
                    raise ValueError('transformed tree has no supported right name')
        else:
            for g in c['groups']:
                if self.overlap(g['offset']):
                    return {'kind': 'witness', 'pair': [self._select('left', g), self._select('right', g)]}
        return {'kind': 'negative'}

    def operation(self, name, task='find', pair=None):
        before, start, work_before = _cache_copy(self.cache), len(self.probes), dict(self.work)
        result = self.find() if task == 'find' else self.verify(*pair)
        return {'name': name, 'task': task, 'pair': pair, 'result': result,
                'cache_before': before, 'probes': self.probes[start:],
                'evidence_after': _cache_copy(self.cache), 'new_probes': len(self.probes) - start,
                'work': {key: self.work[key] - work_before[key] for key in self.work}}


def _write(c, layer, address, value, work):
    work['payload_cells_written'] += 1
    previous = layer['data'][address]
    if previous != value:
        work['payload_cells_changed'] += 1
    layer['metrics']['occupied_payload'] += int(value) - previous
    layer['metrics']['occupied_grid'] += int(value) - previous
    layer['data'][address] = int(value)
    layer['grid'][grid_address(c, address)] = int(value)


def _update_tree(c, layer, offset, width, leaf, value, work):
    v = width + leaf
    _write(c, layer, offset + v - 1, value, work)
    while v > 1:
        v //= 2
        new = layer['data'][offset + 2 * v - 1] | layer['data'][offset + 2 * v]
        _write(c, layer, offset + v - 1, new, work)


def _finish_update(c, layer, work):
    work['accounting_cells_scanned'] = 0
    return layer, work


def flip(c, original, name, in_place=False):
    """Toggle one bit. in_place=True performs local mark writes without snapshot copy.

    The returned work separately charges snapshot copying. in_place=True avoids
    that copy; occupied-cell counts are maintained incrementally.
    """
    if not 1 <= name <= c['n']:
        raise ValueError('name outside [1,n]')
    layer = original if in_place else deepcopy(original)
    work = {'payload_cells_written': 0, 'payload_cells_changed': 0,
            'snapshot_copy_cells': 0 if in_place else len(layer['data']) + len(layer['grid']),
            'relation_terms_examined': 0, 'source_row_reads': 0}
    side, mode, n = layer['side'], c['mode'], c['n']
    if mode == 'bitmap':
        _write(c, layer, name - 1, 1 - layer['data'][name - 1], work)
    elif mode == 'edges':
        addresses = c['edge_locations'][side][name-1]
        work['public_index_records_read'] = len(addresses)
        if addresses:
            value = 1 - layer['data'][addresses[0]]
            for address in addresses:
                _write(c, layer, address, value, work)
    elif mode == 'relationtree':
        p, t = c['tree_width'], 2 * c['tree_width'] - 1
        _write(c, layer, t + name - 1, 1 - layer['data'][t + name - 1], work)
        affected = [name] if side == 'left' else c['incoming'][name - 1]
        for a in affected:
            if side == 'left':
                value = layer['data'][t + a - 1]
            else:
                value = int(any(layer['data'][t + b - 1] for b in c['neighbors'][a - 1]))
                work['relation_terms_examined'] += len(c['neighbors'][a - 1])
            _update_tree(c, layer, 0, p, a - 1, value, work)
    elif mode == 'runrank':
        rank = sum(bit << j for j, bit in enumerate(layer['data']))
        row = [0] * n
        for l, r in unrank_runs(n, c['k'], rank):
            row[l - 1:r] = [1] * (r - l + 1)
        row[name - 1] ^= 1
        runs = row_runs(row)
        if len(runs) > c['k']:
            raise ValueError('edit violates the public run promise')
        for a, value in enumerate(bits(rank_runs(n, runs), c['data_cells'])):
            _write(c, layer, a, value, work)
        work['transient_row_cells'] = n
        work['rank_recode'] = True
    else:
        locations = c['leaf_locations'][side][name-1]
        for offset, width, leaf in locations:
            address = offset + width + leaf - 1
            _update_tree(c, layer, offset, width, leaf,
                         1 - layer['data'][address], work)
        work['public_index_records_read'] = len(locations)
    return _finish_update(c, layer, work)


def change_relation(c0, left0, right0, a, b, value, fresh_rows=None):
    """Versioned compatibility edit. Snapshots and re-indexing are charged explicitly.

    Bitmap/runrank marks are independent of R. Relationtree needs one repaired
    transformed leaf path. Compact edge/rectangle layouts require fresh raw rows.
    """
    n = c0['n']
    if not (1 <= a <= n and 1 <= b <= n and value in (0, 1)):
        raise ValueError('invalid relation edit')
    matrix = [row[:] for row in c0['relation']]
    matrix[a - 1][b - 1] = int(value)
    c = compile_relation(matrix, c0['mode'], c0['k'])
    work = {'public_entries_read_for_recompile': n*n, 'public_relation_entries_changed': int(c0['relation'][a-1][b-1] != value),
            'payload_cells_written': 0, 'payload_cells_changed': 0,
            'snapshot_copy_cells': len(left0['data']) + len(left0['grid']) + len(right0['data']) + len(right0['grid']),
            'relation_terms_examined': 0}
    left, right = deepcopy(left0), deepcopy(right0)
    if c['mode'] in ('edges', 'rectangles'):
        if fresh_rows is None:
            raise ValueError('changed compact convention requires freshly supplied raw rows')
        left, right = load(c, 'left', fresh_rows[0]), load(c, 'right', fresh_rows[1])
        work['raw_source_bits_reloaded'] = 2*n
        work['payload_cells_written'] = 2*c['data_cells']
        work['payload_cells_changed'] = None
    elif c['mode'] == 'relationtree':
        p, t = c['tree_width'], 2*c['tree_width'] - 1
        bit = int(any(right['data'][t+j-1] for j in c['neighbors'][a-1]))
        work['relation_terms_examined'] = len(c['neighbors'][a-1])
        _update_tree(c, right, 0, p, a-1, bit, work)
        _finish_update(c, right, work)
    return c, left, right, work
