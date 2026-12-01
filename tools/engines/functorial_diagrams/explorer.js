/* Q77 offline explorer. No external packages or network requests.
 * Public API:
 *   chase({spec,certificate}, source, arrowIds, pointIndex) -> string[]
 *   chase(..., {weights: rational[]}) evaluates a convex mixture of the
 *     source generating points; {point: rational[]} accepts native coordinates.
 *   fiber(diagram, exactId, quotientIndex) recomputes native fibers, exactness,
 *     sections, normalized transversals and cocycles without certificate claims.
 *   twist(diagram, exactId, q, r) gives the native transversal carry.
 *   adjunction(diagram, id, x, y) recomputes inequalities, composites and fixed
 *     sets using native maps and coordinate order.
 *   mount(diagrams), render(), state support the offline controls.
 * Mathematical coordinate arithmetic uses reduced BigInt fractions. Number
 * conversion occurs only in SVG projection/layout, array indexing and counts.
 * The browser consumes coordinates; independent checker.py verifies their
 * relation to the input. SVG layout is never used for a mathematical verdict.
 */
(function (global) {
  'use strict';
  const ZERO = Object.freeze({n: 0n, d: 1n}), ONE = Object.freeze({n: 1n, d: 1n});
  function gcd(a, b) { a = a < 0n ? -a : a; b = b < 0n ? -b : b; while (b) [a, b] = [b, a % b]; return a; }
  function fraction(n, d = 1n) { if (!d) throw new Error('A rational denominator cannot be zero.'); if (d < 0n) { n = -n; d = -d; } const g = gcd(n, d); return {n: n / g, d: d / g}; }
  function R(v) {
    if (v && typeof v === 'object' && typeof v.n === 'bigint' && typeof v.d === 'bigint') return v;
    if (typeof v === 'bigint') return fraction(v);
    if (typeof v === 'number') { if (!Number.isSafeInteger(v)) throw new Error('A rational token must be an exact safe integer or integer/fraction string.'); return fraction(BigInt(v)); }
    if (typeof v !== 'string' || !/^-?\d+(?:\/[1-9]\d*)?$/.test(v.trim())) throw new Error('Use an integer or an exact rational fraction such as 2/3.');
    const p = v.trim().split('/'); return fraction(BigInt(p[0]), p.length === 2 ? BigInt(p[1]) : 1n);
  }
  function add(a, b) { a = R(a); b = R(b); return fraction(a.n * b.d + b.n * a.d, a.d * b.d); }
  function sub(a, b) { a = R(a); b = R(b); return fraction(a.n * b.d - b.n * a.d, a.d * b.d); }
  function mul(a, b) { a = R(a); b = R(b); return fraction(a.n * b.n, a.d * b.d); }
  function compare(a, b) { a = R(a); b = R(b); const d = a.n * b.d - b.n * a.d; return d < 0n ? -1 : d > 0n ? 1 : 0; }
  function token(a) { a = R(a); return a.d === 1n ? String(a.n) : a.n + '/' + a.d; }
  function modular(a, m) { a = R(a); m = R(m); if (a.d !== 1n || m.d !== 1n || m.n < 1n) throw new Error('Modular coordinates and moduli must be integral.'); return fraction(((a.n % m.n) + m.n) % m.n); }
  function vector(v) { if (!Array.isArray(v)) throw new Error('A coordinate vector must be an array.'); return v.map(R); }
  function tokens(v) { return v.map(token); }
  function equal(a, b) { return a.length === b.length && a.every((v, i) => compare(v, b[i]) === 0); }
  function leq(a, b) { return a.length === b.length && a.every((v, i) => compare(v, b[i]) <= 0); }
  function key(v) { return tokens(v).join(';'); }
  function fmt(v) { return '[' + tokens(v).join(', ') + ']'; }
  function indexOf(points, p) { return points.findIndex(x => equal(x, p)); }
  function object(diagram, id) { const x = diagram.certificate.objects[id]; if (!x) throw new Error('Unknown native object: ' + id); return x; }
  function normalize(p, o) { if (p.length !== o.dimension) throw new Error('Native point dimension does not match its source.'); return o.kind === 'abelian' ? p.map((x, i) => modular(x, o.moduli[i])) : p; }
  function point(diagram, source, selection) {
    const o = object(diagram, source);
    if (typeof selection === 'number' && Number.isSafeInteger(selection)) { if (!o.points[selection]) throw new Error('Source point index is out of range.'); return normalize(vector(o.points[selection]), o); }
    if (selection && Array.isArray(selection.point)) return normalize(vector(selection.point), o);
    if (selection && Array.isArray(selection.weights)) {
      if (o.kind !== 'polytope') throw new Error('Convex mixtures require a polytope source.');
      const w = vector(selection.weights); if (w.length !== o.points.length) throw new Error('Supply one rational weight per generating point.');
      if (w.some(a => compare(a, ZERO) < 0)) throw new Error('Mixture weights must be nonnegative.');
      if (compare(w.reduce(add, ZERO), ONE) !== 0) throw new Error('Mixture weights must sum to one (1).');
      return Array.from({length: o.dimension}, (_, j) => w.reduce((a, b, i) => add(a, mul(b, o.points[i][j])), ZERO));
    }
    throw new Error('Select a source index, convex weights, or a native coordinate point.');
  }
  function linear(matrix, offset, p, target) {
    if (matrix.length !== target.dimension || offset.length !== target.dimension) throw new Error('Arrow target dimension mismatch.');
    const out = matrix.map((row, i) => { if (row.length !== p.length) throw new Error('Arrow source dimension mismatch.'); return row.reduce((v, coefficient, j) => add(v, mul(coefficient, p[j])), R(offset[i])); });
    return normalize(out, target);
  }
  function step(diagram, source, arrowId, p) {
    const a = diagram.certificate.arrows[arrowId]; if (!a) throw new Error('Unknown arrow: ' + arrowId);
    if (a.source !== source) throw new Error('Path is not composable: arrow ' + arrowId + ' has source ' + a.source + ', not ' + source + '.');
    return {source: a.target, point: linear(a.matrix, a.offset, p, object(diagram, a.target))};
  }
  function trace(diagram, source, path, selection) {
    if (!Array.isArray(path)) throw new Error('An arrow path must be an array.');
    let current = {source, point: point(diagram, source, selection)};
    const result = [{object: source, point: tokens(current.point), arrow: null}];
    for (const id of path) { current = step(diagram, current.source, id, current.point); result.push({object: current.source, point: tokens(current.point), arrow: id}); }
    return result;
  }
  function chase(diagram, source, path, selection) { const t = trace(diagram, source, path, selection); return t[t.length - 1].point; }
  function gadd(a, b, o) { return a.map((v, j) => modular(add(v, b[j]), o.moduli[j])); }
  function gsub(a, b, o) { return a.map((v, j) => modular(sub(v, b[j]), o.moduli[j])); }
  function findRecord(records, id, name) { const x = (records || []).find(v => v.id === id); if (!x) throw new Error('Unknown ' + name + ': ' + id); return x; }
  function nativeExact(diagram, exactId) {
    const e = findRecord(diagram.spec.exact_sequences, exactId, 'exact sequence'), k = object(diagram, e.kernel), g = object(diagram, e.middle), q = object(diagram, e.quotient);
    if ([k, g, q].some(v => v.kind !== 'abelian')) throw new Error('Exact fiber analysis requires abelian native coordinates.');
    const projected = g.points.map((_, i) => chase(diagram, e.middle, [e.projection], i));
    const injected = k.points.map((_, i) => chase(diagram, e.kernel, [e.inclusion], i));
    const fibers = q.points.map(p => projected.flatMap((v, i) => equal(v, p) ? [i] : []));
    const zeroQ = diagram.spec.objects[e.quotient].zero, zeroG = diagram.spec.objects[e.middle].zero;
    const kernelIndices = fibers[zeroQ], imageIndices = [...new Set(injected.map(v => indexOf(g.points, v)))].sort((a, b) => a - b);
    const injective = new Set(injected.map(key)).size === k.points.length, surjective = fibers.every(f => f.length > 0);
    const valid = injective && surjective && imageIndices.length === kernelIndices.length && imageIndices.every((v, i) => v === kernelIndices[i]);
    let split = null, section = null, transversal = null, cocycle = null;
    if (valid) {
      transversal = fibers.map((f, i) => i === zeroQ ? zeroG : f[0]);
      const columns = []; split = true;
      for (let j = 0; j < q.dimension; j++) {
        const generator = Array.from({length: q.dimension}, (_, h) => h === j ? ONE : ZERO);
        const lift = g.points.findIndex((p, i) => equal(projected[i], generator) && p.every((a, h) => compare(modular(mul(a, q.moduli[j]), g.moduli[h]), ZERO) === 0));
        if (lift < 0) { split = false; break; } columns.push(vector(g.points[lift]));
      }
      if (split) {
        const matrix = Array.from({length: g.dimension}, (_, i) => columns.map(col => token(col[i]))), offset = Array(g.dimension).fill('0');
        section = {matrix, map: q.points.map(p => indexOf(g.points, linear(matrix, offset, vector(p), g)))};
      }
      const injectionIndex = new Map(injected.map((p, i) => [key(p), i]));
      cocycle = q.points.map((a, qi) => q.points.map((b, ri) => {
        const sumIndex = indexOf(q.points, gadd(a, b, q));
        const delta = gsub(gadd(g.points[transversal[qi]], g.points[transversal[ri]], g), g.points[transversal[sumIndex]], g);
        const ki = injectionIndex.get(key(delta)); if (ki === undefined) throw new Error('Native transversal difference is not in the inclusion image.'); return ki;
      }));
    }
    return {e, k, g, q, fibers, kernelIndices, imageIndices, injective, surjective, valid, split, section, transversal, cocycle, zeroQ};
  }
  function fiber(diagram, exactId, qi) {
    const n = nativeExact(diagram, exactId); if (!Number.isSafeInteger(qi) || !n.q.points[qi]) throw new Error('Quotient index is out of range.');
    return {id: exactId, quotient_index: qi, quotient_point: tokens(n.q.points[qi]), indices: n.fibers[qi], points: n.fibers[qi].map(i => tokens(n.g.points[i])), kernel_indices: n.kernelIndices, kernel_points: n.kernelIndices.map(i => tokens(n.g.points[i])), image_indices: n.imageIndices, zero: qi === n.zeroQ, valid: n.valid, injective: n.injective, surjective: n.surjective, split: n.split, section: n.section, transversal: n.transversal, cocycle: n.cocycle};
  }
  function twist(diagram, exactId, qi, ri) {
    const n = nativeExact(diagram, exactId); if (!n.valid) return null;
    if (!n.q.points[qi] || !n.q.points[ri]) throw new Error('Carry quotient index is out of range.');
    const sumIndex = indexOf(n.q.points, gadd(n.q.points[qi], n.q.points[ri], n.q)), ki = n.cocycle[qi][ri];
    return {q: qi, r: ri, sum_index: sumIndex, sum_point: tokens(n.q.points[sumIndex]), kernel_index: ki, kernel_point: tokens(n.k.points[ki]), left_lift: tokens(n.g.points[n.transversal[qi]]), right_lift: tokens(n.g.points[n.transversal[ri]]), lift_sum: tokens(gadd(n.g.points[n.transversal[qi]], n.g.points[n.transversal[ri]], n.g)), sum_lift: tokens(n.g.points[n.transversal[sumIndex]])};
  }
  function adjunction(diagram, id, x, y) {
    const a = findRecord(diagram.spec.adjunctions, id, 'adjunction'), l = diagram.certificate.arrows[a.left], r = diagram.certificate.arrows[a.right];
    if (l.source !== r.target || l.target !== r.source) throw new Error('Adjunction arrows must have reverse endpoints.');
    const p = object(diagram, l.source), q = object(diagram, l.target);
    if (p.kind !== 'poset' || q.kind !== 'poset') throw new Error('Adjunction comparison requires coordinate-order objects.');
    if (!p.points[x] || !q.points[y]) throw new Error('Adjunction pair index is out of range.');
    const lp = p.points.map((_, i) => chase(diagram, l.source, [a.left], i)), rq = q.points.map((_, i) => chase(diagram, l.target, [a.right], i));
    const closureMap = p.points.map((_, i) => indexOf(p.points, chase(diagram, l.source, [a.left, a.right], i))), interiorMap = q.points.map((_, i) => indexOf(q.points, chase(diagram, l.target, [a.right, a.left], i)));
    const left = leq(lp[x], q.points[y]), right = leq(p.points[x], rq[y]);
    return {left_leq: left, right_leq: right, equivalent: left === right, left_point: lp[x], right_point: rq[y], closure: tokens(p.points[closureMap[x]]), interior: tokens(q.points[interiorMap[y]]), closure_index: closureMap[x], interior_index: interiorMap[y], closure_map: closureMap, interior_map: interiorMap, fixed_source: closureMap.flatMap((v, i) => v === i ? [i] : []), fixed_target: interiorMap.flatMap((v, i) => v === i ? [i] : []), image_right: [...new Set(rq.map(v => indexOf(p.points, v)))].sort((a, b) => a - b), image_left: [...new Set(lp.map(v => indexOf(q.points, v)))].sort((a, b) => a - b)};
  }

  const COLORS = {source: '#2063af', left: '#9b3a91', right: '#ce571e', fiber: '#007f78', kernel: '#007f78', fixed: '#7549af'};
  function escape(v) { return String(v).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c])); }
  function drawingNumber(v) { const a = R(v); return Number(a.n) / Number(a.d); }
  function text(x, y, value, cls = '', anchor = 'middle') { return '<text x="' + x + '" y="' + y + '" class="' + cls + '" text-anchor="' + anchor + '">' + escape(value) + '</text>'; }
  function hull2(points) {
    const entries = points.map((p, i) => ({p, i})).sort((a, b) => compare(a.p[0], b.p[0]) || compare(a.p[1], b.p[1]));
    const unique = entries.filter((p, i) => !i || !equal(p.p, entries[i - 1].p)); if (unique.length < 3) return unique.map(v => v.i);
    const cross = (a, b, c) => sub(mul(sub(b.p[0], a.p[0]), sub(c.p[1], a.p[1])), mul(sub(b.p[1], a.p[1]), sub(c.p[0], a.p[0])));
    function half(items) { const out = []; for (const p of items) { while (out.length > 1 && compare(cross(out[out.length - 2], out[out.length - 1], p), ZERO) <= 0) out.pop(); out.push(p); } return out; }
    return half(unique).slice(0, -1).concat(half([...unique].reverse()).slice(0, -1)).map(v => v.i);
  }
  function cross3(a, b) { return [sub(mul(a[1], b[2]), mul(a[2], b[1])), sub(mul(a[2], b[0]), mul(a[0], b[2])), sub(mul(a[0], b[1]), mul(a[1], b[0]))]; }
  function difference(a, b) { return a.map((v, i) => sub(v, b[i])); }
  function dot(a, b) { return a.reduce((s, v, i) => add(s, mul(v, b[i])), ZERO); }
  function faces3(points) {
    const faces = new Map();
    for (let i = 0; i < points.length; i++) for (let j = i + 1; j < points.length; j++) for (let k = j + 1; k < points.length; k++) {
      const normal = cross3(difference(points[j], points[i]), difference(points[k], points[i])); if (normal.every(v => compare(v, ZERO) === 0)) continue;
      const signs = points.map(p => compare(dot(normal, difference(p, points[i])), ZERO)); if (signs.some(v => v < 0) && signs.some(v => v > 0)) continue;
      const indices = signs.flatMap((v, h) => v === 0 ? [h] : []), faceKey = indices.join(',');
      if (!faces.has(faceKey)) {
        const center = [0, 1, 2].map(h => indices.reduce((s, index) => s + drawingNumber(points[index][h]), 0) / indices.length);
        const u = difference(points[j], points[i]), v = cross3(normal, u);
        indices.sort((a, b) => {
          const pa = points[a].map((z, h) => drawingNumber(z) - center[h]), pb = points[b].map((z, h) => drawingNumber(z) - center[h]);
          const dp = (p, axis) => p.reduce((s, z, h) => s + z * drawingNumber(axis[h]), 0);
          return Math.atan2(dp(pa, v), dp(pa, u)) - Math.atan2(dp(pb, v), dp(pb, u));
        }); faces.set(faceKey, indices);
      }
    }
    return [...faces.values()];
  }
  function nativePositions(o, width, height) {
    const points = o.points, pad = 50;
    if (o.kind === 'abelian') {
      if (o.dimension === 2) {
        return {positions: points.map(p => [pad + drawingNumber(p[0]) * (width - 2 * pad) / Math.max(1, drawingNumber(o.moduli[0]) - 1), height - pad - drawingNumber(p[1]) * (height - 2 * pad) / Math.max(1, drawingNumber(o.moduli[1]) - 1)]), project: null};
      }
      return {positions: points.map((p, i) => { const a = -Math.PI / 2 + (o.dimension === 1 ? drawingNumber(p[0]) / drawingNumber(o.moduli[0]) : i / points.length) * 2 * Math.PI; return [width / 2 + Math.cos(a) * Math.min(width / 2 - pad, height / 2 - pad), height / 2 + Math.sin(a) * (height / 2 - pad)]; }), project: null};
    }
    if (o.kind === 'poset') {
      const less = points.map((p, i) => points.map((q, j) => i !== j && leq(p, q)));
      const ranks = Array(points.length).fill(null); function rank(i) { if (ranks[i] !== null) return ranks[i]; return (ranks[i] = Math.max(0, ...less.flatMap((row, j) => row[i] ? [rank(j) + 1] : []))); }
      points.forEach((_, i) => rank(i)); const max = Math.max(1, ...ranks);
      return {positions: points.map((_, i) => { const peers = ranks.flatMap((r, j) => r === ranks[i] ? [j] : []); return [(peers.indexOf(i) + 1) * width / (peers.length + 1), height - pad - ranks[i] * (height - 2 * pad) / max]; }), project: null, less};
    }
    function raw(p) { const a = p.map(drawingNumber); if (!a.length) return [0, 0]; if (a.length === 1) return [a[0], 0]; let x = a[0], y = a[1]; for (let j = 2; j < a.length; j++) { x += a[j] * (j === 2 ? 0.55 : Math.cos(j * 1.7) * 0.35); y += a[j] * (j === 2 ? 0.65 : Math.sin(j * 1.7) * 0.35); } return [x, y]; }
    const projected = points.map(raw), xs = projected.map(p => p[0]), ys = projected.map(p => p[1]); const minX = Math.min(...xs), maxX = Math.max(...xs), minY = Math.min(...ys), maxY = Math.max(...ys);
    const scale = Math.min((width - 2 * pad) / (maxX - minX || 1), (height - 2 * pad) / (maxY - minY || 1));
    function project(p) { const [x, y] = raw(p); return [width / 2 + (x - (minX + maxX) / 2) * scale, height / 2 - (y - (minY + maxY) / 2) * scale]; }
    return {positions: points.map(project), project};
  }
  function drawObject(diagram, id, x, y, width, height, highlights) {
    const o = object(diagram, id), semantic = diagram.spec.objects[id], localHeight = height - 66, layout = nativePositions(o, width, localHeight), positions = layout.positions;
    let out = '<g data-kind="' + o.kind + '" transform="translate(' + x + ',' + y + ')"><rect width="' + width + '" height="' + height + '" rx="13" class="native-panel"/>';
    out += text(18, 26, id, 'native-title', 'start') + text(width - 18, 26, o.kind + ' · dim ' + o.dimension, 'native-kind', 'end');
    out += '<g transform="translate(0,38)">';
    if (o.kind === 'abelian') {
      const lookup = new Map(o.points.map((p, i) => [key(p), i])), drawn = new Set();
      o.points.forEach((p, i) => { for (let j = 0; j < o.dimension; j++) { const next = p.map((z, h) => h === j ? modular(add(z, ONE), o.moduli[h]) : R(z)), ni = lookup.get(key(next)); if (ni === undefined || ni === i) continue; const edge = [Math.min(i, ni), Math.max(i, ni), j].join(':'); if (drawn.has(edge)) continue; drawn.add(edge); const a = positions[i], b = positions[ni]; out += '<line x1="' + a[0] + '" y1="' + a[1] + '" x2="' + b[0] + '" y2="' + b[1] + '" stroke="' + (j % 2 ? '#c3c9db' : '#a4b0ca') + '" stroke-width="1.6"' + (j % 2 ? ' stroke-dasharray="4 3"' : '') + '/>'; } });
    } else if (o.kind === 'poset') {
      layout.less.forEach((row, i) => row.forEach((isLess, j) => { if (isLess && !layout.less.some((middleRow, k) => layout.less[i][k] && middleRow[j])) { const a = positions[i], b = positions[j]; out += '<line x1="' + a[0] + '" y1="' + a[1] + '" x2="' + b[0] + '" y2="' + b[1] + '" class="hasse-edge"/>'; } }));
    } else {
      const polygons = o.dimension === 3 ? faces3(o.points) : o.dimension >= 2 ? [o.dimension === 2 ? hull2(o.points) : hull2(o.points.map(p => { const [a, b] = layout.project(p); return [String(Math.round(a * 100000)), String(Math.round(b * 100000))]; }))] : [];
      polygons.forEach((face, i) => { out += '<polygon points="' + face.map(j => positions[j].join(',')).join(' ') + '" fill="' + ['#f3a96c', '#f7c792', '#dfb29d', '#ffe0b1'][i % 4] + '" fill-opacity="0.38" stroke="#ad704c" stroke-width="1.5"/>'; });
      if (o.dimension === 1 && positions.length > 1) { const order = o.points.map((p, i) => i).sort((i, j) => compare(o.points[i][0], o.points[j][0])), a = positions[order[0]], b = positions[order[order.length - 1]]; out += '<line x1="' + a[0] + '" y1="' + a[1] + '" x2="' + b[0] + '" y2="' + b[1] + '" stroke="#ad704c" stroke-width="3"/>'; }
    }
    function rings(position, entries) { return entries.map((h, j) => '<circle data-highlight="' + h.role + '" cx="' + position[0] + '" cy="' + position[1] + '" r="' + (10 + 4 * j) + '" fill="none" stroke="' + COLORS[h.role] + '" stroke-width="2.4"><title>' + escape(h.label + ' ' + fmt(h.point)) + '</title></circle>').join(''); }
    o.points.forEach((p, i) => {
      const a = positions[i], label = semantic.labels ? semantic.labels[i] : 'v' + i, matches = highlights.filter(h => equal(h.point, p)), full = fmt(p);
      out += '<g data-native-index="' + i + '"><circle cx="' + a[0] + '" cy="' + a[1] + '" r="5" fill="' + (o.kind === 'poset' ? '#237a79' : o.kind === 'polytope' ? '#965431' : '#465e93') + '"/><title>' + escape(label + ' · index ' + i + ' · ' + full) + '</title>' + rings(a, matches);
      if (o.kind === 'abelian' && i === semantic.zero) out += '<rect x="' + (a[0] - 7) + '" y="' + (a[1] - 7) + '" width="14" height="14" rx="2" fill="none" stroke="#465e93"/>';
      out += text(a[0], a[1] - 15, label, 'point-label') + text(a[0], a[1] + 21, full.length > 36 ? 'x' + i + ' (see register)' : full, 'point-coord') + '</g>';
    });
    if (layout.project) highlights.filter(h => indexOf(o.points, h.point) < 0).forEach(h => { const a = layout.project(h.point); out += rings(a, [h]) + '<circle cx="' + a[0] + '" cy="' + a[1] + '" r="4" fill="' + COLORS[h.role] + '"/>' + text(a[0], a[1] - 17, h.label, 'point-label'); });
    out += '</g>' + text(18, height - 11, o.kind === 'abelian' ? 'Native addition is coordinatewise modulo ' + o.moduli.join(' × ') : o.kind === 'poset' ? 'Hasse edges · exact Boolean native coordinates' : o.dimension <= 2 ? 'Full convex hull · affine native coordinates' : 'Projected full convex hull · exact coordinates in register', 'panel-note', 'start') + '</g>';
    return out;
  }
  function scene(diagram, highlights, pathLeft = [], pathRight = []) {
    const ids = Object.keys(diagram.spec.objects), cols = Math.min(3, ids.length), width = 1120, panelWidth = (width - 32 - (cols - 1) * 18) / cols, panelHeight = 300, overviewRows = Math.ceil(ids.length / 4), overviewHeight = 68 + overviewRows * 90, height = overviewHeight + Math.ceil(ids.length / cols) * (panelHeight + 18) + 10;
    const overview = new Map(ids.map((id, i) => [id, [70 + (i % 4) * 285, 35 + Math.floor(i / 4) * 90]]));
    let out = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + width + ' ' + height + '" role="img" aria-label="Native diagram and geometric coordinates"><defs><marker id="arrow-neutral" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#81909d"/></marker><marker id="arrow-left" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="' + COLORS.left + '"/></marker><marker id="arrow-right" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="' + COLORS.right + '"/></marker></defs>';
    Object.entries(diagram.certificate.arrows).forEach(([id, a], index) => {
      const p = overview.get(a.source), q = overview.get(a.target); if (!p || !q) return;
      const left = pathLeft.includes(id), right = pathRight.includes(id), which = left ? 'left' : right ? 'right' : 'neutral', color = left ? COLORS.left : right ? COLORS.right : '#81909d';
      let d, lx, ly;
      if (a.source === a.target) { d = 'M' + (p[0] + 45) + ',' + p[1] + ' C' + (p[0] + 25) + ',' + (p[1] - 36) + ' ' + (p[0] + 110) + ',' + (p[1] - 36) + ' ' + (p[0] + 88) + ',' + p[1]; lx = p[0] + 66; ly = p[1] - 23; }
      else {
        const cx1 = p[0] + 65, cy1 = p[1] + 17.5, cx2 = q[0] + 65, cy2 = q[1] + 17.5, bend = 28 + index % 3 * 15, mx = (cx1 + cx2) / 2, my = (cy1 + cy2) / 2 + (cx1 < cx2 ? bend : -bend);
        function border(cx, cy) { const dx = mx - cx, dy = my - cy, scale = Math.min(dx ? 68 / Math.abs(dx) : Infinity, dy ? 20.5 / Math.abs(dy) : Infinity); return [cx + scale * dx, cy + scale * dy]; }
        const [x1, y1] = border(cx1, cy1), [x2, y2] = border(cx2, cy2);
        d = 'M' + x1 + ',' + y1 + ' Q' + mx + ',' + my + ' ' + x2 + ',' + y2; lx = (x1 + 2 * mx + x2) / 4; ly = (y1 + 2 * my + y2) / 4 - 5;
      }
      out += '<path d="' + d + '" fill="none" stroke="' + color + '" stroke-width="' + (left || right ? 3 : 1.4) + '" marker-end="url(#arrow-' + which + ')"><title>' + escape(id + ': ' + a.source + ' → ' + a.target + (left && right ? ' · on both paths' : '')) + '</title></path>' + text(lx, ly, id, 'arrow-label');
    });
    ids.forEach(id => { const p = overview.get(id); out += '<rect x="' + p[0] + '" y="' + p[1] + '" width="130" height="35" rx="8" fill="#f9fbfc" stroke="#b7c2ca"/>' + text(p[0] + 65, p[1] + 23, id, 'overview-label'); });
    ids.forEach((id, i) => { out += drawObject(diagram, id, 16 + (i % cols) * (panelWidth + 18), overviewHeight + Math.floor(i / cols) * (panelHeight + 18), panelWidth, panelHeight, highlights[id] || []); });
    return out + '</svg>';
  }
  function register(diagram) {
    let out = '';
    Object.entries(diagram.certificate.objects).forEach(([id, o]) => {
      const s = diagram.spec.objects[id]; out += '<details class="register-object"><summary>' + escape(id + ' · ' + o.kind + ' · dimension ' + o.dimension) + '</summary><table><thead><tr><th>Index</th><th>Input label / point</th><th>Native coordinates</th></tr></thead><tbody>';
      o.points.forEach((p, i) => { out += '<tr><td>' + i + '</td><td>' + escape(s.labels ? s.labels[i] : fmt(s.vertices[i])) + '</td><td><code>' + escape(fmt(p)) + '</code></td></tr>'; });
      out += '</tbody></table>';
      if (o.upsets) out += '<p>Coordinate upsets: ' + o.upsets.map((u, i) => '<code>u' + i + '={' + u.map(j => escape(s.labels[j])).join(', ') + '}</code>').join(' · ') + '. Envelope: 0 ≤ u ≤ 1 and uᵢ ≤ uⱼ whenever Uᵢ ⊆ Uⱼ.</p>';
      out += '</details>';
    });
    out += '<details class="register-object"><summary>Native arrow matrices and offsets</summary>';
    Object.entries(diagram.certificate.arrows).forEach(([id, a]) => { out += '<p><strong>' + escape(id + ': ' + a.source + ' → ' + a.target) + '</strong> <code>M = ' + escape('[' + a.matrix.map(fmt).join(', ') + ']') + '; b = ' + escape(fmt(a.offset)) + '</code></p>'; });
    return out + '</details>';
  }

  const state = {diagramIndex: 0, mode: 'paths', left: [], right: [], equal: null, fiber: null, twist: null, adjunction: null, error: ''};
  let diagrams = [], mounted = false;
  const dom = id => global.document.getElementById(id);
  const set = (id, value) => { dom(id).textContent = String(value); };
  function options(id, choices, selected = 0) { const el = dom(id); el.innerHTML = choices.map(([value, label]) => '<option value="' + escape(value) + '">' + escape(label) + '</option>').join(''); el.disabled = !choices.length; el.value = choices.length ? String(selected) : ''; }
  function integerControl(id) { const v = dom(id).value; if (!/^\d+$/.test(v)) return 0; return Number(v); }
  function label(diagram, id, i) { const s = diagram.spec.objects[id]; return (s.labels ? s.labels[i] : 'v' + i) + ' (index ' + i + ')  ' + fmt(object(diagram, id).points[i]); }
  function pointOptions(diagram, id) { return object(diagram, id).points.map((_, i) => [i, label(diagram, id, i)]); }
  function equationChanged(deferRender = false) {
    const d = diagrams[integerControl('diagram-select')], e = (d.spec.equations || [])[integerControl('equation-select')];
    if (e) { options('source-index', pointOptions(d, e.source)); dom('mixture-enable').checked = false; const n = object(d, e.source).points.length; dom('mixture-weights').value = Array(n).fill(n === 1 ? '1' : '1/' + n).join(', '); dom('mixture-control').hidden = object(d, e.source).kind !== 'polytope'; }
    if (deferRender !== true) render();
  }
  function exactChanged(deferRender = false) {
    const d = diagrams[integerControl('diagram-select')], e = (d.spec.exact_sequences || [])[integerControl('exact-select')];
    if (e) for (const id of ['quotient-select', 'carry-left', 'carry-right']) options(id, pointOptions(d, e.quotient));
    if (deferRender !== true) render();
  }
  function adjunctionChanged(deferRender = false) {
    const d = diagrams[integerControl('diagram-select')], a = (d.spec.adjunctions || [])[integerControl('adj-select')];
    if (a) { const l = d.spec.arrows[a.left]; options('adj-x', pointOptions(d, l.source)); options('adj-y', pointOptions(d, l.target)); }
    if (deferRender !== true) render();
  }
  function diagramChanged() {
    const d = diagrams[integerControl('diagram-select')]; state.diagramIndex = integerControl('diagram-select');
    options('equation-select', (d.spec.equations || []).map((e, i) => [i, e.id + (e.role ? ' · ' + e.role : '')]));
    options('exact-select', (d.spec.exact_sequences || []).map((e, i) => [i, e.id])); options('adj-select', (d.spec.adjunctions || []).map((a, i) => [i, a.id]));
    const modes = ['paths', 'fibers', 'adjunctions'], available = [(d.spec.equations || []).length, (d.spec.exact_sequences || []).length, (d.spec.adjunctions || []).length];
    modes.forEach((m, i) => { dom('mode-' + m).disabled = !available[i]; });
    state.mode = modes[available.findIndex(Boolean)] || 'paths';
    equationChanged(true); exactChanged(true); adjunctionChanged(true); dom('native-register').innerHTML = register(d); render();
  }
  function addHighlight(highlights, id, p, role, labelText) { (highlights[id] ||= []).push({point: p, role, label: labelText}); }
  function render() {
    if (!mounted || !diagrams.length) return state;
    const d = diagrams[integerControl('diagram-select')], s = d.spec, c = d.certificate, highlights = Object.create(null); state.diagramIndex = integerControl('diagram-select'); state.error = '';
    set('diagram-title', s.title); set('diagram-status', 'Certificate: ' + c.status); dom('diagram-status').setAttribute('data-status', c.status);
    set('diagram-summary', Object.keys(s.objects).length + ' native objects · ' + Object.keys(s.arrows).length + ' arrows · exact arithmetic');
    ['paths', 'fibers', 'adjunctions'].forEach(m => { dom('pane-' + m).hidden = state.mode !== m; dom('mode-' + m).setAttribute('aria-pressed', String(state.mode === m)); });
    let leftPath = [], rightPath = [];
    const eq = (s.equations || [])[integerControl('equation-select')];
    dom('no-equations').hidden = !!eq; dom('path-controls').hidden = !eq;
    if (eq) {
      set('path-left-code', eq.left.join(' → ') || 'identity'); set('path-right-code', eq.right.join(' → ') || 'identity');
      const claim = (c.equations || []).find(e => e.id === eq.id);
      set('equation-scope', claim ? 'Certificate equation: ' + (claim.valid ? 'valid' : 'false') + ' · ' + claim.scope + (eq.role ? ' · ' + eq.role : '') : 'Equation evaluated from native maps.');
      try {
        const selection = dom('mixture-enable').checked ? {weights: dom('mixture-weights').value.split(',').map(t => t.trim())} : integerControl('source-index');
        const l = trace(d, eq.source, eq.left, selection), r = trace(d, eq.source, eq.right, selection); state.left = l[l.length - 1].point; state.right = r[r.length - 1].point; state.equal = equal(state.left, state.right);
        set('chase-source', fmt(l[0].point)); set('chase-left', fmt(state.left)); set('chase-right', fmt(state.right)); set('chase-verdict', state.equal ? 'Equal native results' : 'Distinct native results'); dom('chase-verdict').setAttribute('data-valid', String(state.equal)); set('chase-error', '');
        for (const [id, tr] of [['path-left-steps', l], ['path-right-steps', r]]) dom(id).innerHTML = tr.map(t => '<li>' + escape((t.arrow ? t.arrow + ' → ' : '') + t.object + ': ' + fmt(t.point)) + '</li>').join('');
        if (state.mode === 'paths') { addHighlight(highlights, eq.source, l[0].point, 'source', 'source'); l.slice(1).forEach(t => addHighlight(highlights, t.object, t.point, 'left', 'left path')); r.slice(1).forEach(t => addHighlight(highlights, t.object, t.point, 'right', 'right path')); leftPath = eq.left; rightPath = eq.right; }
      } catch (error) { state.error = error.message; state.left = []; state.right = []; state.equal = null; set('chase-error', error.message); set('chase-left', '—'); set('chase-right', '—'); set('chase-verdict', 'Invalid source selection'); }
    }
    const ex = (s.exact_sequences || [])[integerControl('exact-select')];
    if (ex) {
      const f = fiber(d, ex.id, integerControl('quotient-select')); state.fiber = f;
      set('fiber-quotient', fmt(f.quotient_point)); set('fiber-output', f.indices.length ? f.indices.map(i => label(d, ex.middle, i)).join('\n') : 'Empty fiber');
      set('kernel-output', f.kernel_indices.map(i => label(d, ex.middle, i)).join('\n') || 'Empty zero fiber');
      set('fiber-summary', f.valid ? 'Exact: inclusion is injective; projection is surjective; image equals the zero fiber.' : 'Not exact: ' + (f.injective ? '' : 'inclusion is not injective. ') + (f.surjective ? '' : 'projection is not surjective. ') + 'Compare inclusion image with the zero fiber.');
      set('split-output', f.split === null ? 'Splitting is not defined for this failed exactness obligation.' : f.split ? 'Split: a native modular-linear section exists.' : 'Non-split: no modular-linear section exists.');
      const qi = integerControl('quotient-select');
      set('section-output', f.section ? 's' + fmt(f.quotient_point) + ' = ' + fmt(object(d, ex.middle).points[f.section.map[qi]]) + '\nSection matrix: [' + f.section.matrix.map(fmt).join(', ') + ']' : f.transversal ? 'Set-theoretic lift t' + fmt(f.quotient_point) + ' = ' + fmt(object(d, ex.middle).points[f.transversal[qi]]) : 'No exact-sequence transversal.');
      const carry = twist(d, ex.id, integerControl('carry-left'), integerControl('carry-right')); state.twist = carry;
      set('carry-output', carry ? 't(q) + t(r) = ' + fmt(carry.lift_sum) + '\nt(q + r) = ' + fmt(carry.sum_lift) + '\nc(q,r) = ' + fmt(carry.kernel_point) + ' in ' + ex.kernel + '\nt(q) + t(r) = i(c(q,r)) + t(q+r)' : 'Carry is defined after exactness succeeds.');
      if (state.mode === 'fibers') { addHighlight(highlights, ex.quotient, f.quotient_point, 'source', 'selected quotient'); f.indices.forEach(i => addHighlight(highlights, ex.middle, object(d, ex.middle).points[i], 'fiber', 'selected fiber')); f.kernel_indices.forEach(i => addHighlight(highlights, ex.middle, object(d, ex.middle).points[i], 'kernel', 'zero fiber')); object(d, ex.kernel).points.forEach(p => addHighlight(highlights, ex.kernel, p, 'kernel', 'kernel')); leftPath = [ex.inclusion, ex.projection]; }
    } else { state.fiber = null; state.twist = null; }
    const ad = (s.adjunctions || [])[integerControl('adj-select')];
    if (ad) {
      const x = integerControl('adj-x'), y = integerControl('adj-y'), a = adjunction(d, ad.id, x, y), l = s.arrows[ad.left]; state.adjunction = a;
      set('adj-left-truth', a.left_leq); set('adj-right-truth', a.right_leq); set('adj-left-inequality', 'L(x) = ' + fmt(a.left_point) + ' ≤ y = ' + fmt(object(d, l.target).points[y])); set('adj-right-inequality', 'x = ' + fmt(object(d, l.source).points[x]) + ' ≤ R(y) = ' + fmt(a.right_point));
      set('adj-verdict', a.equivalent ? 'The two inequalities agree at this pair.' : 'Adjunction fails at this pair.'); set('closure-output', fmt(a.closure)); set('interior-output', fmt(a.interior));
      set('fixed-source', a.fixed_source.map(i => label(d, l.source, i)).join('\n') || 'No fixed points'); set('fixed-target', a.fixed_target.map(i => label(d, l.target, i)).join('\n') || 'No fixed points');
      set('adj-images', 'image(R) indices: {' + a.image_right.join(', ') + '} · image(L) indices: {' + a.image_left.join(', ') + '}');
      if (state.mode === 'adjunctions') { addHighlight(highlights, l.source, object(d, l.source).points[x], 'source', 'x'); addHighlight(highlights, l.target, object(d, l.target).points[y], 'source', 'y'); addHighlight(highlights, l.target, a.left_point, 'left', 'L(x)'); addHighlight(highlights, l.source, a.right_point, 'right', 'R(y)'); addHighlight(highlights, l.source, a.closure, 'fixed', 'RL(x)'); addHighlight(highlights, l.target, a.interior, 'fixed', 'LR(y)'); leftPath = [ad.left]; rightPath = [ad.right]; }
    } else state.adjunction = null;
    dom('native-scene').innerHTML = scene(d, highlights, leftPath, rightPath);
    const extra = [];
    (c.pullbacks || []).forEach(p => extra.push(p.id + ': pullback ' + (p.valid ? 'certified' : 'obstructed') + '; commuting=' + p.commutes + ', injective=' + p.injective + ', onto=' + p.onto + ', comparison rank=' + p.comparison_rank + ', fiber generating points=' + p.fiber_generators.length));
    (c.dimensions || []).forEach(b => {
      const quantity = b.kind === 'affine_collision' ? 'source dimension of ' + s.arrows[b.arrow].source : 'joint dimension';
      const individual = b.kind === 'affine_collision' ? 'endpoint maximum of individual minima' : 'diagram maximum of individual minima';
      extra.push(b.id + ': ' + (c.status === 'obstructed' ? 'underlying arrow diagram; ' : '') + b.lower + ' ≤ ' + quantity + ' ≤ ' + b.upper + '; ' + individual + '=' + b.individual_max + (b.optimal ? '; sharp bound' : ''));
    });
    set('additional-obligations', extra.join('\n') || 'No additional pullback or dimension obligations in this input.');
    return state;
  }
  function mount(data) {
    diagrams = data; Q77.diagrams = diagrams; if (!Array.isArray(diagrams) || !diagrams.length) throw new Error('No diagrams were embedded.');
    options('diagram-select', diagrams.map((d, i) => [i, d.spec.title])); mounted = true;
    dom('diagram-select').addEventListener('change', diagramChanged); dom('equation-select').addEventListener('change', equationChanged); dom('exact-select').addEventListener('change', exactChanged); dom('adj-select').addEventListener('change', adjunctionChanged);
    ['source-index', 'mixture-enable', 'quotient-select', 'carry-left', 'carry-right', 'adj-x', 'adj-y'].forEach(id => dom(id).addEventListener('change', render)); dom('mixture-weights').addEventListener('input', render); dom('chase-run').addEventListener('click', render);
    ['paths', 'fibers', 'adjunctions'].forEach(m => dom('mode-' + m).addEventListener('click', () => { if (!dom('mode-' + m).disabled) { state.mode = m; render(); } })); diagramChanged();
    return state;
  }
  const Q77 = {chase, trace, fiber, twist, adjunction, mount, render, state, diagrams}; global.Q77 = Q77;
  if (typeof global.document !== 'undefined') { const data = dom('q77-data'); if (data) mount(JSON.parse(data.textContent)); }
})(globalThis);
