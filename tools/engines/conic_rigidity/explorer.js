(function (root, factory) {
  'use strict';
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.Q86 = api;
  if (typeof document !== 'undefined') {
    const start = () => api.mount(document);
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
    else start();
  }
})(typeof globalThis === 'undefined' ? this : globalThis, function () {
  'use strict';
  const check = (condition, message) => { if (!condition) throw new Error(message); };
  const gcd = (a, b) => { a = a < 0n ? -a : a; b = b < 0n ? -b : b; while (b) [a, b] = [b, a % b]; return a; };
  class Rational {
    constructor(n, d = 1n) {
      n = BigInt(n); d = BigInt(d);
      check(d !== 0n, 'zero rational denominator');
      if (d < 0n) { n = -n; d = -d; }
      const g = gcd(n, d);
      this.n = n / g; this.d = d / g;
    }
    plus(y) { y = q(y); return new Rational(this.n * y.d + y.n * this.d, this.d * y.d); }
    minus(y) { y = q(y); return new Rational(this.n * y.d - y.n * this.d, this.d * y.d); }
    times(y) { y = q(y); return new Rational(this.n * y.n, this.d * y.d); }
    over(y) { y = q(y); return new Rational(this.n * y.d, this.d * y.n); }
    neg() { return new Rational(-this.n, this.d); }
    compare(y) { y = q(y); const a = this.n * y.d - y.n * this.d; return a < 0n ? -1 : a > 0n ? 1 : 0; }
    toString() { return this.d === 1n ? String(this.n) : this.n + '/' + this.d; }
    number() { return Number(this.n) / Number(this.d); }
  }
  function q(x) {
    if (x instanceof Rational) return x;
    if (typeof x === 'bigint') return new Rational(x);
    if (typeof x === 'number') {
      check(Number.isSafeInteger(x), 'JSON rational scalars must be safe integers or strings');
      return new Rational(BigInt(x));
    }
    check(typeof x === 'string', 'invalid rational scalar');
    x = x.trim();
    if (/^[+-]?\d+\/[+-]?\d+$/.test(x)) {
      const [a, b] = x.split('/'); return new Rational(BigInt(a), BigInt(b));
    }
    if (/^[+-]?\d+$/.test(x)) return new Rational(BigInt(x));
    const m = /^([+-]?)(\d*)(?:\.(\d*))?(?:[eE]([+-]?\d+))?$/.exec(x);
    check(m && (m[2] || m[3]) && (x.includes('.') || /[eE]/.test(x)), 'invalid rational string: ' + x);
    const exponent = Number(m[4] || '0') - (m[3] || '').length;
    check(Number.isSafeInteger(exponent) && Math.abs(exponent) <= 10000, 'rational exponent out of range');
    const n = BigInt((m[1] || '') + (m[2] || '0') + (m[3] || ''));
    return exponent >= 0 ? new Rational(n * 10n ** BigInt(exponent)) : new Rational(n, 10n ** BigInt(-exponent));
  }
  const Z = q(0), O = q(1);
  const sum = xs => xs.reduce((a, b) => a.plus(b), Z);
  const dot = (a, b) => { check(a.length === b.length, 'dot-product dimension mismatch'); return sum(a.map((x, i) => q(x).times(b[i]))); };
  const zero = x => q(x).n === 0n;
  const zeros = (n, m) => Array.from({length: n}, () => Array.from({length: m}, () => Z));
  const eye = n => Array.from({length: n}, (_, i) => Array.from({length: n}, (_, j) => q(i === j ? 1 : 0)));
  function matrix(a) {
    check(Array.isArray(a) && a.every(Array.isArray), 'matrix must have row arrays');
    check(!a.length || a.every(r => r.length === a[0].length), 'ragged matrix');
    return a.map(r => r.map(q));
  }
  const trans = a => !a.length ? [] : Array.from({length: a[0].length}, (_, j) => a.map(r => r[j]));
  const mm = (a, b) => {
    const n = a.length, width = b.length ? b[0].length : 0;
    check(!n || a[0].length === b.length, 'matrix-product dimension mismatch');
    const bt = trans(b);
    return Array.from({length: n}, (_, i) => Array.from({length: width}, (_, j) => dot(a[i], bt[j])));
  };
  const equalMatrix = (a, b) => a.length === b.length && a.every((r, i) =>
    r.length === b[i].length && r.every((x, j) => q(x).compare(b[i][j]) === 0));
  const inner = (a, b) => { check(a.length === b.length, 'trace-pairing dimension mismatch'); return sum(a.map((r, i) => dot(r, b[i]))); };
  const quad = (a, v) => dot(v, a.map(r => dot(r, v)));
  function symmetric(a) {
    check(a.every(r => r.length === a.length) && equalMatrix(a, trans(a)), 'matrix must be symmetric and square');
    return a;
  }
  function rref(input, columns) {
    const a = matrix(input), width = a.length ? a[0].length : columns || 0, pivots = [];
    let r = 0;
    for (let c = 0; c < width && r < a.length; c++) {
      let k = r; while (k < a.length && zero(a[k][c])) k++;
      if (k === a.length) continue;
      [a[k], a[r]] = [a[r], a[k]];
      const p = a[r][c]; a[r] = a[r].map(x => x.over(p));
      for (let i = 0; i < a.length; i++) if (i !== r && !zero(a[i][c])) {
        const t = a[i][c]; a[i] = a[i].map((x, j) => x.minus(t.times(a[r][j])));
      }
      pivots.push(c); r++;
    }
    return {a, pivots, width};
  }
  const rank = a => rref(a).pivots.length;
  function nullspace(a, columns) {
    const rr = rref(a, columns), answer = [];
    for (let c = 0; c < rr.width; c++) if (!rr.pivots.includes(c)) {
      const v = Array.from({length: rr.width}, () => Z); v[c] = O;
      rr.pivots.forEach((p, i) => { v[p] = rr.a[i][c].neg(); }); answer.push(v);
    }
    return answer;
  }
  function inverse(a) {
    const n = a.length, rr = rref(a.map((r, i) => r.concat(eye(n)[i])));
    check(rr.pivots.slice(0, n).every((p, i) => p === i) && rr.pivots.length === n, 'singular matrix inverse');
    return rr.a.map(r => r.slice(n));
  }
  function determinant(input) {
    const a = matrix(input), n = a.length;
    check(a.every(r => r.length === n), 'determinant must be square');
    let result = O;
    for (let c = 0; c < n; c++) {
      let k = c; while (k < n && zero(a[k][c])) k++;
      if (k === n) return Z;
      if (k !== c) { [a[k], a[c]] = [a[c], a[k]]; result = result.neg(); }
      const p = a[c][c]; result = result.times(p);
      for (let i = c + 1; i < n; i++) {
        const t = a[i][c].over(p);
        for (let j = c + 1; j < n; j++) a[i][j] = a[i][j].minus(t.times(a[c][j]));
        a[i][c] = Z;
      }
    }
    return result;
  }
  // Independent rational congruence: S^T A S becomes diagonal. A zero-diagonal
  // off-diagonal pivot is replaced by the basis vector e_i+e_j, not an eigenvector.
  function congruence(input) {
    const a = symmetric(matrix(input)), n = a.length, S = eye(n), diag = [], counts = [0, 0, 0];
    function swap(i, j) {
      if (i === j) return;
      [a[i], a[j]] = [a[j], a[i]];
      for (const row of a) [row[i], row[j]] = [row[j], row[i]];
      for (const row of S) [row[i], row[j]] = [row[j], row[i]];
    }
    for (let k = 0; k < n; k++) {
      let p = k; while (p < n && zero(a[p][p])) p++;
      if (p === n) {
        let pair = null;
        for (let i = k; i < n && !pair; i++) for (let j = i + 1; j < n; j++)
          if (!zero(a[i][j])) { pair = [i, j]; break; }
        if (!pair) {
          for (let i = k; i < n; i++) { diag.push(Z); counts[2]++; }
          break;
        }
        const [i, j] = pair;
        for (let r = 0; r < n; r++) a[r][i] = a[r][i].plus(a[r][j]);
        for (let c = 0; c < n; c++) a[i][c] = a[i][c].plus(a[j][c]);
        for (let r = 0; r < n; r++) S[r][i] = S[r][i].plus(S[r][j]);
        p = i;
      }
      swap(k, p);
      const pivot = a[k][k], ratios = Array.from({length: n}, (_, j) => j > k ? a[k][j].over(pivot) : Z);
      diag.push(pivot); counts[pivot.compare(Z) > 0 ? 0 : 1]++;
      for (let r = 0; r < n; r++) for (let j = k + 1; j < n; j++)
        S[r][j] = S[r][j].minus(ratios[j].times(S[r][k]));
      for (let i = k + 1; i < n; i++) for (let j = k + 1; j < n; j++)
        a[i][j] = a[i][j].minus(ratios[i].times(pivot).times(ratios[j]));
      for (let i = k + 1; i < n; i++) a[i][k] = a[k][i] = Z;
    }
    return {inertia: counts, pivots: diag, S};
  }
  const negative = f => {
    const j = f.pivots.findIndex(x => x.compare(Z) < 0);
    check(j >= 0, 'a negative direction requires negative inertia');
    return f.S.map(r => r[j]);
  };
  function charpoly(a) {
    const n = a.length, coefficients = [O];
    let B = eye(n);
    for (let k = 1; k <= n; k++) {
      B = mm(a, B);
      const c = sum(B.map((r, i) => r[i])).neg().over(q(k));
      coefficients.push(c);
      for (let i = 0; i < n; i++) B[i][i] = B[i][i].plus(c);
    }
    return coefficients;
  }
  const encode = x => {
    if (x instanceof Rational) return x.toString();
    if (Array.isArray(x)) return x.map(encode);
    if (x && typeof x === 'object') return Object.fromEntries(Object.entries(x).map(([k, v]) => [k, encode(v)]));
    return x;
  };
  function distancesRaw(p) {
    return p.map(a => p.map(b => sum(a.map((x, k) => x.minus(b[k]).times(x.minus(b[k]))))));
  }
  const edgeLengths = (points, edges) => {
    const p = matrix(points);
    return edges.map(([i, j]) => sum(p[i].map((x, k) => x.minus(p[j][k]).times(x.minus(p[j][k])))).toString());
  };
  function isSquareFamily(c) {
    if (c.kind !== 'rigidity' || !Array.isArray(c.input.points) || c.input.points.length !== 4) return false;
    const p = matrix(c.input.points);
    if (!p.every(row => row.length === 2)) return false;
    const edges = c.input.edges.map(e => e.join(',')).sort();
    return JSON.stringify(edges) === JSON.stringify(['0,1', '0,3', '1,2', '2,3']) &&
      p[0].every(zero) && p[1][0].compare(O) === 0 && zero(p[1][1]) &&
      p[2][0].compare(O.plus(p[3][0])) === 0 && p[2][1].compare(p[3][1]) === 0 &&
      dot(p[3], p[3]).compare(O) === 0 && p[3][1].compare(Z) > 0;
  }
  function isCorrelationPencil(c) {
    if (c.kind !== 'lmi') return false;
    const A = c.input.A.map(matrix);
    if (!A.length || !A.every(a => a.length === 3 && a.every(row => row.length === 3))) return false;
    if (!A[0].every((row, i) => row[i].compare(O) === 0) || !zero(A[0][1][2])) return false;
    const dirs = A.slice(1);
    if (!dirs.every(a => a.every((row, i) => zero(row[i])) && zero(a[1][2]))) return false;
    return dirs.length === 0 || rank(dirs.map(a => [a[0][1], a[0][2]])) === 2;
  }
  function inspectEDM(c) {
    const D = symmetric(matrix(c.input.D)), n = D.length;
    check(n > 0 && D.every((r, i) => zero(r[i]) && r.every(x => x.compare(Z) >= 0)), 'invalid squared-distance matrix');
    const means = D.map(r => sum(r).over(q(n))), grand = sum(means).over(q(n));
    const G = D.map((r, i) => r.map((x, j) => x.minus(means[i]).minus(means[j]).plus(grand).over(q(-2))));
    const f = congruence(G), r = rank(G), euclidean = f.inertia[1] === 0;
    const cm = [[Z, ...Array(n).fill(O)], ...D.map(row => [O, ...row])];
    const summary = {id: c.id, kind: 'edm', rank: r, inertia: f.inertia, euclidean,
      min_dimension: euclidean ? r : null, cayley_menger: determinant(cm).toString()};
    const answer = {summary, D, gram: G, pivots: f.pivots, kernel: nullspace(G)};
    if (euclidean) {
      const W = trans(inverse(f.S)), selected = f.pivots.map((x, i) => x.compare(Z) > 0 ? i : -1).filter(i => i >= 0);
      answer.embedding = {W: W.map(row => selected.map(j => row[j])), radicands: selected.map(j => f.pivots[j])};
    } else {
      const v = negative(f), avg = sum(v).over(q(n));
      answer.negative_vector = v.map(x => x.minus(avg));
      answer.negative_value = quad(G, answer.negative_vector);
    }
    return answer;
  }
  function polynomial(input) {
    check(input && typeof input === 'object' && !Array.isArray(input), 'Laurent polynomial must be an exponent map');
    const p = new Map();
    for (const [e, value] of Object.entries(input)) {
      check(/^-?\d+$/.test(e) && Number.isSafeInteger(Number(e)), 'invalid Laurent exponent');
      const v = q(value); if (!zero(v)) p.set(Number(e), v);
    }
    return p;
  }
  const padd = (a, b) => {
    const r = new Map(a);
    for (const [e, v] of b) { const w = (r.get(e) || Z).plus(v); if (zero(w)) r.delete(e); else r.set(e, w); }
    return r;
  };
  const pscale = (a, scale) => new Map([...a].map(([e, v]) => [e, v.times(scale)]).filter(([, v]) => !zero(v)));
  const pmul = (a, b) => {
    let r = new Map();
    for (const [e, x] of a) for (const [f, y] of b) {
      const exponent = e + f;
      check(Number.isSafeInteger(exponent), 'Laurent exponent sum exceeds the exact integer range');
      r = padd(r, new Map([[exponent, x.times(y)]]));
    }
    return r;
  };
  const power = (x, n) => {
    x = q(x); if (n < 0) return O.over(power(x, -n));
    let r = O; while (n) { if (n % 2) r = r.times(x); x = x.times(x); n = Math.floor(n / 2); } return r;
  };
  const peval = (p, t) => sum([...p].map(([e, v]) => v.times(power(t, e))));
  function curveIdentity(c) {
    const raw = (c.certificate && c.certificate.curve) || c.input.curve;
    check(raw, 'weak infeasibility needs a Laurent approximation curve');
    const A = c.input.A.map(a => symmetric(matrix(a))), n = A[0].length, k = A.length - 1;
    check(Array.isArray(raw.x) && raw.x.length === k, 'curve parameter dimension');
    const x = raw.x.map(polynomial);
    check(Array.isArray(raw.factor) && raw.factor.length === n && raw.factor.every(Array.isArray), 'curve factor dimensions');
    const width = raw.factor.length ? raw.factor[0].length : 0;
    check(raw.factor.every(r => r.length === width), 'ragged curve factor');
    const C = raw.factor.map(r => r.map(polynomial)), residual = [];
    for (let i = 0; i < n; i++) {
      const row = [];
      for (let j = 0; j < n; j++) {
        let z = new Map();
        for (let a = 0; a < width; a++) z = padd(z, pmul(C[i][a], C[j][a]));
        let pencil = zero(A[0][i][j]) ? new Map() : new Map([[0, A[0][i][j]]]);
        for (let a = 0; a < k; a++) pencil = padd(pencil, pscale(x[a], A[a + 1][i][j]));
        const difference = padd(z, pscale(pencil, q(-1)));
        check([...difference.keys()].every(e => e < 0), 'weak-distance residual must have strictly negative Laurent exponents');
        row.push(difference);
      }
      residual.push(row);
    }
    return {A, x, C, residual};
  }
  function pencilAt(A, point) {
    check(point.length === A.length - 1, 'LMI point dimension mismatch');
    return A[0].map((r, i) => r.map((v, j) => sum([v, ...point.map((x, k) => q(x).times(A[k + 1][i][j]))])));
  }
  const combination = (coeff, matrices, n) => {
    check(coeff.length === matrices.length, 'matrix combination dimension mismatch');
    return Array.from({length: n}, (_, i) => Array.from({length: n}, (_, j) => sum(coeff.map((x, k) => q(x).times(matrices[k][i][j])))));
  };
  function inspectLMI(c) {
    const A = c.input.A.map(a => symmetric(matrix(a))), n = A[0] && A[0].length;
    check(n > 0 && A.every(a => a.length === n), 'invalid LMI pencil');
    const cert = c.certificate || {}, k = A.length - 1;
    const point = (cert.point || c.input.point || Array(k).fill('0')).map(q);
    const X = pencilAt(A, point), f = congruence(X);
    if (f.inertia[1] === 0) {
      const status = f.inertia[2] === 0 ? 'strict' : 'boundary';
      return {summary: {id: c.id, kind: 'lmi', status, face_dimensions: [n]}, matrix: X, point,
        pivots: f.pivots, inertia: f.inertia, kernel: nullspace(X),
        frames: [{dimension: n, type: 'feasible', matrix: X}]};
    }
    if (k === 0 && !cert.steps) {
      const v = negative(f), Y = v.map(x => v.map(y => x.times(y)));
      return {summary: {id: c.id, kind: 'lmi', status: 'strong', face_dimensions: [n]},
        matrix: X, pivots: f.pivots, inertia: f.inertia, negative_vector: v,
        frames: [{dimension: n, type: 'terminal', Y, contradiction: inner(Y, X), y: []}]};
    }
    check(Array.isArray(cert.B) && Array.isArray(cert.steps) && cert.final, 'selected point is outside the PSD cone; feasibility of the pencil is undecided without a certificate');
    const B = cert.B.map(b => symmetric(matrix(b)));
    check(B.every(b => b.length === n), 'equality constraint dimension mismatch');
    const packed = a => a.flatMap((r, i) => r.slice(i));
    const dimension = n * (n + 1) / 2 - rank(A.slice(1).map(packed));
    check(B.length === dimension && rank(B.map(packed)) === dimension, 'affine-pencil annihilator is not a complete independent basis');
    check(B.every(b => A.slice(1).every(a => zero(inner(b, a)))), 'annihilator does not annihilate a pencil direction');
    const b = B.map(x => inner(x, A[0]));
    check(Array.isArray(cert.b) && cert.b.length === b.length && cert.b.every((x, i) => q(x).compare(b[i]) === 0), 'retained affine right-hand sides are incorrect');
    let U = eye(n), dim = n;
    const frames = [], dimensions = [n];
    function replay(step, terminal) {
      check(Array.isArray(step.y) && step.y.length === b.length, 'separator multiplier dimension mismatch');
      const y = step.y.map(q), reduced = B.map(a => mm(mm(trans(U), a), U));
      const Y = combination(y, reduced, dim), g = congruence(Y), rhs = dot(y, b);
      check(equalMatrix(Y, matrix(step.Y)), 'separator matrix combination is incorrect');
      check(g.inertia[1] === 0, 'separator is not positive semidefinite');
      if (terminal) {
        check(rhs.compare(Z) < 0, 'terminal separation is not strict');
        frames.push({dimension: dim, type: 'terminal', y, Y, contradiction: rhs, U, reduced, pivots: g.pivots});
      } else {
        check(zero(rhs) && g.inertia[0] > 0, 'face exposure must be nonzero with zero affine pairing');
        const V = matrix(step.V), next = dim - g.inertia[0];
        check(V.length === dim && V.every(r => r.length === next), 'face basis dimensions are incorrect');
        check(rank(V) === next && mm(Y, V).every(r => r.every(zero)), 'face basis is not the entire separator kernel');
        frames.push({dimension: dim, next_dimension: next, type: 'exposure', y, Y, V, U, reduced, pivots: g.pivots, contradiction: rhs});
        U = mm(U, V); dim = next; dimensions.push(dim);
      }
    }
    cert.steps.forEach(s => replay(s, false)); replay(cert.final, true);
    const hasCurve = !!(cert.curve || c.input.curve);
    if (hasCurve) curveIdentity(c);
    const status = hasCurve ? 'weak' : cert.steps.length ? 'infeasible' : 'strong';
    check(!(hasCurve && !cert.steps.length), 'a strongly separated pencil cannot have a zero-distance curve');
    return {summary: {id: c.id, kind: 'lmi', status, face_dimensions: dimensions},
      matrix: X, point, inertia: f.inertia, B, b, frames, curve_verified: hasCurve};
  }
  function rigidityRaw(points, edges) {
    const n = points.length, d = points[0].length;
    return edges.map(([i, j]) => {
      const r = Array(n * d).fill(Z);
      for (let k = 0; k < d; k++) { r[i * d + k] = points[i][k].minus(points[j][k]); r[j * d + k] = r[i * d + k].neg(); }
      return r;
    });
  }
  function trivial(points) {
    const n = points.length, d = points[0].length, vectors = [];
    for (let k = 0; k < d; k++) vectors.push(points.flatMap(() => Array.from({length: d}, (_, j) => j === k ? O : Z)));
    for (let a = 0; a < d; a++) for (let b = a + 1; b < d; b++) {
      const u = Array(n * d).fill(Z);
      points.forEach((p, i) => { u[d * i + a] = p[b].neg(); u[d * i + b] = p[a]; }); vectors.push(u);
    }
    return vectors;
  }
  function laman(n, edges) {
    if (edges.length !== 2 * n - 3) return false;
    const selected = Array(n).fill(false);
    function visit(i, count) {
      if (i === n) return count < 2 || edges.filter(([a, b]) => selected[a] && selected[b]).length <= 2 * count - 3;
      selected[i] = false; if (!visit(i + 1, count)) return false;
      selected[i] = true; const result = visit(i + 1, count + 1); selected[i] = false; return result;
    }
    return visit(0, 0);
  }
  function stressMatrix(n, edges, weights) {
    const a = zeros(n, n);
    edges.forEach(([i, j], k) => {
      const w = weights[k]; a[i][i] = a[i][i].plus(w); a[j][j] = a[j][j].plus(w);
      a[i][j] = a[i][j].minus(w); a[j][i] = a[j][i].minus(w);
    });
    return a;
  }
  function selectStress(left, edges, n, d) {
    if (!left.length) return null;
    const candidates = [];
    for (const v of left) { candidates.push(v); candidates.push(v.map(x => x.neg())); }
    for (let i = 0; i < left.length; i++) for (let j = i + 1; j < left.length; j++)
      for (const a of [1, -1]) for (const b of [1, -1]) candidates.push(left[i].map((x, k) => x.times(q(a)).plus(left[j][k].times(q(b)))));
    for (const w of candidates) {
      const f = congruence(stressMatrix(n, edges, w));
      if (f.inertia[1] === 0 && f.inertia[0] === n - d - 1) return w;
    }
    return left[0];
  }
  function inspectRigidity(c) {
    const p = matrix(c.input.points), n = p.length, d = p[0] && p[0].length, edges = c.input.edges;
    check((d === 2 || d === 3) && n >= d + 1, 'framework dimension or vertex count is invalid');
    check(new Set(p.map(r => r.map(String).join(','))).size === n, 'vertices must have distinct positions');
    check(Array.isArray(edges) && edges.every(e => Array.isArray(e) && e.length === 2 &&
      e.every(Number.isSafeInteger) && 0 <= e[0] && e[0] < e[1] && e[1] < n), 'invalid framework edge');
    check(new Set(edges.map(e => e.join(','))).size === edges.length, 'duplicate framework edge');
    const affine = rank(p.slice(1).map(r => r.map((x, j) => x.minus(p[0][j]))));
    check(affine === d, 'the framework must have full affine span');
    const R = rigidityRaw(p, edges), r = rank(R), T = trivial(p);
    const left = nullspace(trans(R), edges.length), flexes = nullspace(R.concat(T), n * d);
    const conicRows = edges.map(([i, j]) => {
      const v = p[i].map((x, k) => x.minus(p[j][k])), row = [];
      for (let a = 0; a < d; a++) for (let b = a; b < d; b++) row.push(v[a].times(v[b]).times(q(a === b ? 1 : 2)));
      return row;
    });
    const conic = rank(conicRows), cert = c.certificate || {};
    const supplied = c.input.stress_weights || (cert.stress && cert.stress.weights);
    const weights = supplied ? supplied.map(q) : selectStress(left, edges, n, d);
    let stress = null;
    if (weights) {
      check(weights.length === edges.length && trans(R).every(row => zero(dot(row, weights))), 'stress is not in equilibrium');
      const omega = stressMatrix(n, edges, weights), f = congruence(omega);
      stress = {weights, omega, inertia: f.inertia, pivots: f.pivots, charpoly: charpoly(omega),
        universal: f.inertia[1] === 0 && f.inertia[0] === n - d - 1 && conic === d * (d + 1) / 2};
    }
    const summary = {id: c.id, kind: 'rigidity', rank: r, flex_dimension: flexes.length,
      self_stress_dimension: left.length, affine_rank: affine, conic_rank: conic,
      laman: d === 2 ? laman(n, edges) : null, universal: stress ? stress.universal : false,
      stress_inertia: stress ? stress.inertia : null, stress_charpoly: stress ? stress.charpoly.map(String) : null};
    const answer = {summary, points: p, edges, R, trivial: T, flexes, left_kernel: left, conic_rows: conicRows, stress,
      squared_edge_lengths: edgeLengths(p, edges)};
    const alt = c.input.alternate || cert.alternate;
    if (alt) {
      const a = matrix(alt);
      check(a.length === n && a.every(row => row.length === d), 'alternate framework dimension mismatch');
      check(JSON.stringify(edgeLengths(a, edges)) === JSON.stringify(edgeLengths(p, edges)), 'alternate does not preserve bar lengths');
      const dp = distancesRaw(p), da = distancesRaw(a), differences = [];
      for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++)
        if (dp[i][j].compare(da[i][j]) !== 0) differences.push({pair: [i, j], before: dp[i][j], after: da[i][j]});
      check(differences.length > 0, 'alternate must change at least one pairwise distance');
      answer.alternate = a; answer.alternate_differences = differences;
    }
    return answer;
  }
  function inspectCase(c) {
    check(c && typeof c.id === 'string' && c.input, 'invalid case');
    const f = {edm: inspectEDM, lmi: inspectLMI, rigidity: inspectRigidity}[c.kind];
    check(f, 'unknown case kind'); return encode(f(c));
  }
  const analyzeCase = c => inspectCase(c).summary;
  function elliptopeCase(x, y, id = 'elliptope_point') {
    x = q(x).toString(); y = q(y).toString();
    return {id, kind: 'lmi', input: {A: [[['1', x, y], [x, '1', '0'], [y, '0', '1']]]}};
  }
  function elliptopePoint(x, y) {
    const c = elliptopeCase(x, y), a = matrix(c.input.A[0]), f = congruence(a);
    return encode({point: [q(x), q(y)], matrix: a, inertia: f.inertia, pivots: f.pivots,
      determinant: determinant(a), status: f.inertia[1] ? 'outside' : f.inertia[2] ? 'boundary' : 'strict',
      negative_vector: f.inertia[1] ? negative(f) : null});
  }
  function applyAction(c, action) {
    if (action.type === 'elliptope') return elliptopeCase(action.x, action.y, c.id);
    check(c.kind === 'rigidity', 'this action requires a framework');
    const result = JSON.parse(JSON.stringify(c));
    const p = matrix(c.input.points), n = p.length, d = p[0].length;
    delete result.certificate; delete result.input.stress_weights; delete result.input.alternate;
    if (action.type === 'square') {
      check(isSquareFamily(c), 'four-bar motion requires the pinned unit four-cycle family');
      const t = q(action.t), den = O.plus(t.times(t)), x = O.minus(t.times(t)).over(den), y = t.times(q(2)).over(den);
      result.input.points = encode([[Z, Z], [O, Z], [O.plus(x), y], [x, y]]);
    } else if (action.type === 'poke') {
      check(Number.isSafeInteger(action.vertex) && action.vertex >= 0 && action.vertex < n, 'invalid selected vertex');
      check(Array.isArray(action.coords) && action.coords.length === d, 'vertex coordinate dimension');
      p[action.vertex] = action.coords.map(q); result.input.points = encode(p);
    } else if (action.type === 'alternate') {
      const details = inspectRigidity(c);
      check(details.alternate, 'this framework has no verified alternate realization');
      result.input.points = encode(details.alternate);
    } else if (action.type === 'infinitesimal') {
      const details = inspectRigidity(c);
      check(details.flexes.length > 0, 'this framework has no nontrivial infinitesimal flex');
      const u = details.flexes[0], scale = q(action.scale);
      result.input.points = encode(p.map((row, i) => row.map((x, j) => x.plus(scale.times(u[d * i + j])))));
    } else throw new Error('unknown state action');
    return result;
  }
  function faceState(c, stage) {
    const d = inspectCase(c);
    check(c.kind === 'lmi' && Number.isSafeInteger(stage) && stage >= 0 && stage < d.frames.length, 'invalid face stage');
    return d.frames[stage];
  }
  function evaluateCurve(c, t) {
    t = q(t); check(t.compare(O) >= 0, 'curve parameter must be at least one');
    const data = curveIdentity(c), C = data.C.map(row => row.map(p => peval(p, t)));
    const x = data.x.map(p => peval(p, t)), X = pencilAt(data.A, x), Zm = mm(C, trans(C));
    const residual = Zm.map((row, i) => row.map((v, j) => v.minus(X[i][j])));
    return encode({verified: true, t, x, matrix: X, psd_matrix: Zm, residual,
      residual_squared_norm: sum(residual.flat().map(v => v.times(v)))});
  }

  // Everything below this line is presentation. Number conversion is confined to
  // screen coordinates; every mathematical label is produced by the exact engine.
  const escape = x => String(x).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
  const svgNS = 'http://www.w3.org/2000/svg';
  function matrixHTML(a, title) {
    if (!a.length) return '<div class="matrix-block"><h4>' + escape(title) + '</h4><span class="empty-matrix">0 × 0</span></div>';
    const width = a[0].length;
    return '<div class="matrix-block"><h4>' + escape(title) + '</h4><div class="matrix-scroll"><table class="matrix" aria-label="' +
      escape(title) + '">' + a.map(row => '<tr>' + (row.length ? row.map(x => '<td>' + escape(x) + '</td>').join('') :
      '<td class="empty-matrix">empty row</td>') + '</tr>').join('') + '</table></div><small>' + a.length + ' × ' + width + '</small></div>';
  }
  const vectorHTML = (v, title) => matrixHTML([v], title);
  const badge = (title, value, tone = '') => '<div class="metric ' + tone + '"><span>' + escape(title) + '</span><strong>' + escape(value) + '</strong></div>';
  const pair = (label, text) => '<div class="fact"><span>' + escape(label) + '</span><strong>' + escape(text) + '</strong></div>';
  const polynomialText = coeffs => coeffs.map((x, i) => { const degree = coeffs.length - i - 1; return x + (degree ? '·λ' + (degree > 1 ? '^' + degree : '') : ''); }).join(' + ').replace(/\+ -/g, '− ');
  function mount(doc) {
    const embedded = doc.getElementById('q86-data');
    if (!embedded) return;
    let source;
    try { source = JSON.parse(embedded.textContent); } catch (error) { doc.body.textContent = 'Invalid embedded data: ' + error.message; return; }
    const cases = source.cases || [], byId = new Map(cases.map(c => [c.id, c]));
    check(cases.length > 0, 'the explorer needs at least one case');
    let selected = cases[0], current = selected, detail, stage = 0, projection = null, activeGroup = 'all', drag = null;
    const get = id => doc.getElementById(id);
    const title = c => c.title || c.id.replaceAll('_', ' ');
    const errorBox = get('error');
    function error(message) { errorBox.textContent = message || ''; errorBox.hidden = !message; }
    function run(action) {
      try { const result = action(); error(''); return result; } catch (e) { error(e.message); return null; }
    }
    function setCase(c) {
      selected = c; current = c; stage = 0;
      get('case-select').value = c.id; get('motion-note').textContent = '';
      render();
    }
    function navigation() {
      get('case-select').innerHTML = cases.map(c => '<option value="' + escape(c.id) + '">' + escape(title(c)) + '</option>').join('');
      const groups = [['all', 'All cases'], ['edm', 'Distance matrices'], ['lmi', 'Spectrahedra'], ['rigidity', 'Frameworks']];
      get('group-tabs').innerHTML = groups.map(([id, text]) => '<button type="button" data-group="' + id + '" class="' +
        (activeGroup === id ? 'active' : '') + '">' + text + '</button>').join('');
      get('case-list').innerHTML = cases.filter(c => activeGroup === 'all' || c.kind === activeGroup).map(c =>
        '<button type="button" class="case-card ' + (selected.id === c.id ? 'selected' : '') + '" data-case="' + escape(c.id) +
        '"><span class="case-kind">' + escape(c.kind.toUpperCase()) + '</span><strong>' + escape(title(c)) +
        '</strong><small>' + escape(c.description || '') + '</small></button>').join('');
      get('case-count').textContent = cases.length + ' exact cases';
    }
    function render() {
      const inspected = run(() => inspectCase(current));
      if (!inspected) return;
      detail = inspected;
      navigation(); get('case-select').value = selected.id;
      get('case-title').textContent = title(selected);
      get('case-description').textContent = selected.description || '';
      get('kind-label').textContent = current.kind.toUpperCase();
      get('edm-controls').hidden = current.kind !== 'edm';
      get('lmi-controls').hidden = current.kind !== 'lmi';
      get('rigidity-controls').hidden = current.kind !== 'rigidity';
      get('proof-details').innerHTML = '';
      if (current.kind === 'edm') renderEDM();
      if (current.kind === 'lmi') renderLMI();
      if (current.kind === 'rigidity') renderRigidity();
      get('state-json').textContent = JSON.stringify(detail.summary, null, 2);
    }
    function graphSVG(points, edges, weights, labels, abstract) {
      const numeric = points.map(p => p.map(x => q(x).number()));
      const projected = numeric.map(p => [p[0] - (p[2] || 0) * 0.35, p[1] + (p[2] || 0) * 0.25]);
      const xs = projected.map(p => p[0]), ys = projected.map(p => p[1]);
      const minX = Math.min(...xs), maxX = Math.max(...xs), minY = Math.min(...ys), maxY = Math.max(...ys);
      const width = 720, height = 420, scale = Math.min(560 / Math.max(1, maxX - minX), 280 / Math.max(1, maxY - minY));
      const ox = width / 2 - (minX + maxX) * scale / 2, oy = height / 2 + (minY + maxY) * scale / 2;
      projection = {scale, ox, oy};
      const screen = projected.map(([x, y]) => [ox + scale * x, oy - scale * y]);
      let html = '<svg xmlns="' + svgNS + '" viewBox="0 0 720 420" role="img" aria-label="Framework drawing" id="geometry-svg">' +
        '<defs><pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="0.7" fill="#d7dedf"/></pattern></defs>' +
        '<rect width="720" height="420" fill="url(#grid)"/>';
      edges.forEach(([i, j], k) => {
        const w = weights ? q(weights[k]).compare(Z) : 0, color = w > 0 ? '#176c99' : w < 0 ? '#b34b47' : '#87959c';
        html += '<line data-edge="' + i + ',' + j + '" x1="' + screen[i][0] + '" y1="' + screen[i][1] +
          '" x2="' + screen[j][0] + '" y2="' + screen[j][1] + '" stroke="' + color + '" stroke-width="' + (w ? 4 : 2.5) +
          '"' + (w < 0 ? ' stroke-dasharray="8 4"' : '') + '><title>' + escape(i + '–' + j + (weights ? ': stress ' + weights[k] : '') +
          (labels ? '; squared length ' + labels[k] : '')) + '</title></line>';
      });
      screen.forEach(([x, y], i) => {
        html += '<g class="joint" data-vertex="' + i + '"><circle cx="' + x + '" cy="' + y + '" r="9" fill="#263e4d" stroke="white" stroke-width="3"/>' +
          '<text x="' + (x + 14) + '" y="' + (y - 12) + '" class="joint-label">' + i + '</text><title>Vertex ' + i +
          ': (' + escape(points[i].join(', ')) + ')</title></g>';
      });
      html += '<text x="22" y="396" class="svg-caption">' + escape(abstract || (points[0].length > 2 ? 'Projected view · exact coordinates in the tables' : 'Drag a joint to a rational 1/16 grid point')) + '</text></svg>';
      get('canvas').innerHTML = html;
    }
    function renderEDM() {
      const s = detail.summary, target = current.input.target_dimension;
      get('metrics').innerHTML = badge('Gram rank', s.rank) + badge('Inertia (+, −, 0)', s.inertia.join(', '), s.euclidean ? 'good' : 'bad') +
        badge('Minimum dimension', s.euclidean ? s.min_dimension : 'No embedding');
      get('verdict').className = 'verdict ' + (s.euclidean ? 'good' : 'bad');
      get('verdict').textContent = s.euclidean
        ? 'Euclidean realization exists' + (target === undefined ? '' : s.rank <= target ? ' in the requested dimension.' : '; dimension ' + target + ' is obstructed by rank ' + s.rank + '.')
        : 'No Euclidean realization: a rational vector has negative Gram quadratic value.';
      const n = current.input.D.length, edges = [];
      for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) edges.push([i, j]);
      let points, note;
      if (s.euclidean) {
        const emb = detail.embedding;
        points = emb.W.map(row => [0, 1, 2].map(j => j < row.length ? q(row[j]).number() * Math.sqrt(q(emb.radicands[j]).number()) : 0));
        // Rational engine never receives these approximate drawing coordinates.
        points = points.map(row => row.map(x => String(x.toFixed(10))));
        note = 'Screen projection of W·diag(√radicands) · approximate drawing';
      } else {
        points = Array.from({length: n}, (_, i) => [String(Math.cos(2 * Math.PI * i / n).toFixed(10)), String(Math.sin(2 * Math.PI * i / n).toFixed(10))]);
        note = 'Abstract metric graph · this drawing is not a distance realization';
      }
      graphSVG(points, edges, null, edges.map(([i, j]) => current.input.D[i][j]), note);
      get('facts').innerHTML = pair('Cayley–Menger determinant', s.cayley_menger) +
        pair('Centered Gram', 'G = −½ JDJ') + pair('Target dimension', target === undefined ? 'Unrestricted' : target);
      let proof = matrixHTML(detail.D, 'Squared distances D') + matrixHTML(detail.gram, 'Centered Gram G') +
        vectorHTML(detail.pivots, 'Rational congruence pivots — not eigenvalues');
      if (!s.euclidean) proof += vectorHTML(detail.negative_vector, 'Exact obstruction vector v; sum v = 0') +
        '<div class="proof-callout">vᵀGv = <strong>' + escape(detail.negative_value) + ' &lt; 0</strong></div>';
      else proof += matrixHTML(detail.embedding.W, 'Rational embedding coefficients W') + vectorHTML(detail.embedding.radicands, 'Radicands; coordinates are Wᵢⱼ√rⱼ');
      proof += matrixHTML(detail.kernel, 'Gram kernel basis; one vector per row');
      get('proof-details').innerHTML = proof;
    }
    function faceSVG(frame) {
      const dims = detail.summary.face_dimensions, count = dims.length;
      let html = '<svg xmlns="' + svgNS + '" viewBox="0 0 720 420" role="img" aria-label="Facial reduction dimensions">' +
        '<rect width="720" height="420" fill="#f6f7f3"/><text x="32" y="42" class="svg-heading">All affine equalities stay in force</text>';
      dims.forEach((dim, i) => {
        const y = 90 + i * Math.min(64, 245 / Math.max(1, count - 1)), w = 570 - i * 44;
        html += '<rect x="' + (44 + i * 20) + '" y="' + y + '" width="' + w + '" height="45" rx="9" fill="' +
          (i === stage ? '#d9e9ed' : '#e8ece9') + '" stroke="' + (i === stage ? '#176c99' : '#c8d1ce') + '"/>' +
          '<text x="' + (62 + i * 20) + '" y="' + (y + 28) + '" class="svg-label">S₊ of order ' + dim +
          (i === 0 ? ' · initial cone' : ' · after exposure ' + i) + '</text>';
      });
      html += '<text x="32" y="382" class="svg-caption">' + escape(frame.type === 'terminal'
        ? 'Terminal contradiction: PSD trace ≥ 0, retained affine pairing = ' + frame.contradiction
        : frame.type === 'exposure' ? 'Face restriction: im(V) = ker(Y), with y·b = 0' : 'The selected matrix is positive semidefinite') + '</text></svg>';
      get('canvas').innerHTML = html; projection = null;
    }
    function diskSVG(point) {
      const x = q(point.point[0]).number(), y = q(point.point[1]).number();
      const bound = Math.max(1.25, Math.abs(x) + 0.2, Math.abs(y) + 0.2), scale = 160 / bound;
      get('canvas').innerHTML = '<svg xmlns="' + svgNS + '" viewBox="0 0 720 420" role="img" aria-label="Correlation spectrahedron disk">' +
        '<rect width="720" height="420" fill="#f6f7f3"/><line x1="90" y1="210" x2="630" y2="210" stroke="#bdc9cb"/>' +
        '<line x1="360" y1="30" x2="360" y2="390" stroke="#bdc9cb"/><circle cx="360" cy="210" r="' + scale +
        '" fill="#d9e9ed" stroke="#176c99" stroke-width="2"/><circle cx="' + (360 + x * scale) + '" cy="' + (210 - y * scale) +
        '" r="7" fill="' + (point.status === 'outside' ? '#b34b47' : '#263e4d') + '" stroke="white" stroke-width="2"/>' +
        '<text x="30" y="35" class="svg-heading">Correlation slice · z = 0</text><text x="30" y="390" class="svg-caption">PSD exactly when x² + y² ≤ 1</text>' +
        '<text x="639" y="215" class="svg-label">x</text><text x="368" y="28" class="svg-label">y</text></svg>';
      projection = null;
    }
    function renderLMI() {
      const s = detail.summary, chain = detail.frames.length > 1 || detail.frames[0].type === 'terminal';
      stage = Math.min(stage, detail.frames.length - 1);
      const frame = detail.frames[stage];
      get('metrics').innerHTML = badge('Classification', s.status) + badge('Face orders', s.face_dimensions.join(' → ')) +
        badge('Reductions', s.face_dimensions.length - 1);
      get('verdict').className = 'verdict ' + (s.status === 'strict' || s.status === 'boundary' ? 'good' : 'bad');
      get('verdict').textContent = ({strict: 'The displayed rational point makes the pencil positive definite.',
        boundary: 'The displayed rational point is feasible and singular.', strong: 'A single PSD separator proves strong infeasibility.',
        weak: 'Facial reduction proves infeasibility; the exact Laurent curve proves distance zero.',
        infeasible: 'Facial reduction proves infeasibility. No distance classification is asserted.'})[s.status];
      get('face-control').hidden = !chain; get('face-slider').max = detail.frames.length - 1; get('face-slider').value = stage;
      get('face-label').textContent = frame.type === 'exposure' ? 'Exposure ' + (stage + 1) : frame.type === 'terminal' ? 'Strict separation' : 'Feasible point';
      const correlation = isCorrelationPencil(current);
      get('correlation-controls').hidden = !correlation; get('curve-control').hidden = !detail.curve_verified;
      if (correlation) {
        const sourcePoint = [detail.matrix[0][1], detail.matrix[0][2]];
        get('corr-x').value = sourcePoint[0]; get('corr-y').value = sourcePoint[1];
        diskSVG(elliptopePoint(sourcePoint[0], sourcePoint[1]));
      } else faceSVG(frame);
      get('facts').innerHTML = pair('Current cone order', frame.dimension) +
        pair('Step', frame.type === 'exposure' ? 'PSD face exposure' : frame.type === 'terminal' ? 'Strict affine contradiction' : 'Rational feasible witness') +
        pair('Arithmetic', 'BigInt rational');
      let proof = matrixHTML(detail.matrix, 'Pencil matrix at the displayed point');
      if (detail.point) proof += vectorHTML(detail.point, 'Point coordinates');
      if (chain) {
        proof += vectorHTML(frame.y || [], 'Affine multipliers y') + matrixHTML(frame.Y, 'Recomputed separator Y');
        if (frame.V) proof += matrixHTML(frame.V, 'V; independent columns span ker(Y)');
        if (frame.U) proof += matrixHTML(frame.U, 'Accumulated face map U');
        if (frame.pivots) proof += vectorHTML(frame.pivots, 'Separator congruence pivots — not eigenvalues');
        proof += '<div class="proof-callout">Retained right-hand-side pairing y·b = <strong>' + escape(frame.contradiction) + '</strong></div>';
        if (detail.B) proof += '<details><summary>All original affine equalities</summary>' + vectorHTML(detail.b, 'b') +
          detail.B.map((b, i) => matrixHTML(b, 'B' + i + ': trace(B' + i + ' X) = ' + detail.b[i])).join('') + '</details>';
      } else proof += vectorHTML(detail.pivots, 'Congruence pivots — not eigenvalues') + matrixHTML(detail.kernel, 'Kernel basis');
      if (detail.curve_verified) {
        const cv = evaluateCurve(current, get('curve-t').value);
        proof += '<div class="proof-callout">The Laurent identity is verified coefficient by coefficient; every residual exponent is negative.</div>' +
          vectorHTML(cv.x, 'Curve x(t), t = ' + cv.t) + matrixHTML(cv.residual, 'Z(t) − A(x(t)); Z(t) is a rational Gram matrix') +
          pair('Squared Frobenius residual', cv.residual_squared_norm);
      }
      get('proof-details').innerHTML = proof;
    }
    function renderRigidity() {
      const s = detail.summary, d = current.input.points[0].length, n = current.input.points.length;
      get('metrics').innerHTML = badge('Rigidity rank', s.rank) + badge('Infinitesimal flexes', s.flex_dimension) + badge('Self-stresses', s.self_stress_dimension);
      get('verdict').className = 'verdict ' + (s.universal ? 'good' : '');
      get('verdict').textContent = s.universal ? 'Universally rigid: PSD stress of maximal rank, with no conic at infinity.'
        : detail.alternate ? (s.flex_dimension === 0 ? 'Infinitesimally rigid. ' : 'Infinitesimally flexible. ') +
          'A verified noncongruent realization preserves all bar lengths.'
        : 'Universal rigidity not certified by this stress.' + (s.flex_dimension ? ' A nontrivial infinitesimal flex exists.' : ' The framework is infinitesimally rigid.');
      const squareMode = isSquareFamily(current);
      get('square-control').hidden = !squareMode;
      if (squareMode) {
        const p3 = current.input.points[3], t = q(p3[1]).over(O.plus(p3[0]));
        get('square-slider').value = t.times(q(16)).number();
        get('square-t').textContent = 't = ' + t.toString();
      }
      get('alternate-button').hidden = !detail.alternate;
      get('infinitesimal-control').hidden = !detail.flexes.length;
      const previous = Number(get('vertex-select').value || 0);
      get('vertex-select').innerHTML = Array.from({length: n}, (_, i) => '<option value="' + i + '">Vertex ' + i + '</option>').join('');
      get('vertex-select').value = Math.min(previous, n - 1);
      get('poke-z-label').hidden = d !== 3;
      fillVertex();
      graphSVG(current.input.points, current.input.edges, detail.stress && detail.stress.weights, detail.squared_edge_lengths, null);
      get('facts').innerHTML = pair('Affine rank', s.affine_rank) + pair('Quadratic direction rank', s.conic_rank + ' / ' + d * (d + 1) / 2) +
        pair('Laman counts', s.laman === null ? 'Planar criterion does not apply' : s.laman ? 'Pass' : 'Not a Laman graph') +
        pair('Stress inertia (+, −, 0)', s.stress_inertia ? s.stress_inertia.join(', ') : 'No self-stress');
      let proof = matrixHTML(current.input.points, 'Exact vertex coordinates') + vectorHTML(detail.squared_edge_lengths, 'Squared bar lengths in edge order') +
        matrixHTML(detail.R, 'Rigidity matrix R') + matrixHTML(detail.flexes, 'Nontrivial infinitesimal flex basis; orthogonal to rigid motions');
      if (detail.stress) {
        proof += vectorHTML(detail.stress.weights, 'Equilibrium bar stresses; positive tension, negative compression') + matrixHTML(detail.stress.omega, 'Stress matrix Ω') +
          vectorHTML(detail.stress.pivots, 'Rational congruence pivots — not eigenvalues') +
          '<div class="proof-callout">Exact characteristic polynomial det(λI − Ω):<br><strong>' + escape(polynomialText(detail.stress.charpoly)) + '</strong></div>';
        if (s.universal && s.stress_inertia[0] === 1) {
          const trace = detail.stress.omega.reduce((a, row, i) => q(a).plus(row[i]).toString(), '0');
          proof += pair('Exact stress eigenvalues', trace + ', and ' + (n - 1) + ' zeros');
        } else proof += '<p class="muted">Stress eigenvalues are the roots of the displayed exact characteristic polynomial. Pivots are not eigenvalues.</p>';
      }
      if (detail.alternate_differences) proof += '<div class="proof-callout">Verified flip witness: ' +
        detail.alternate_differences.map(x => 'squared distance ' + x.pair.join('–') + ' changes ' + x.before + ' → ' + x.after).map(escape).join('; ') + '.</div>';
      if (selected.id.includes('singular_k33')) proof += '<div class="proof-callout">The conic condition on vertices y = x² is distinct from a conic at infinity on edge directions. An infinitesimal displacement changes bar lengths at second order.</div>';
      proof += matrixHTML(detail.conic_rows, 'Edge-direction quadratic evaluation; full rank excludes a conic at infinity');
      get('proof-details').innerHTML = proof;
    }
    function fillVertex() {
      if (current.kind !== 'rigidity') return;
      const i = Number(get('vertex-select').value || 0), p = current.input.points[i];
      get('poke-x').value = p[0]; get('poke-y').value = p[1]; get('poke-z').value = p[2] || '0';
    }
    function mutate(action, message) {
      const changed = run(() => {
        const result = applyAction(current, action); inspectCase(result); return result;
      });
      if (!changed) {
        const message = errorBox.textContent;
        render(); error(message);
        return;
      }
      const before = edgeLengths(selected.input.points, selected.input.edges);
      current = changed;
      const after = edgeLengths(current.input.points, current.input.edges);
      const residuals = after.map((x, i) => q(x).minus(before[i]).toString());
      get('motion-note').textContent = message + ' Squared-bar changes: [' + residuals.join(', ') + '].';
      render();
    }
    get('case-select').addEventListener('change', e => setCase(byId.get(e.target.value)));
    get('case-list').addEventListener('click', e => { const b = e.target.closest('[data-case]'); if (b) setCase(byId.get(b.dataset.case)); });
    get('group-tabs').addEventListener('click', e => { const b = e.target.closest('[data-group]'); if (b) { activeGroup = b.dataset.group; navigation(); } });
    get('reset-button').addEventListener('click', () => setCase(selected));
    get('vertex-select').addEventListener('change', fillVertex);
    get('poke-button').addEventListener('click', () => {
      const coords = [get('poke-x').value, get('poke-y').value];
      if (current.input.points[0].length === 3) coords.push(get('poke-z').value);
      mutate({type: 'poke', vertex: Number(get('vertex-select').value), coords}, 'Rational vertex edit; bars may change.');
    });
    get('square-slider').addEventListener('input', e => {
      const t = q(e.target.value).over(q(16)).toString(); get('square-t').textContent = 't = ' + t;
      mutate({type: 'square', t}, 'Exact finite four-bar motion.');
    });
    get('alternate-button').addEventListener('click', () => mutate({type: 'alternate'}, 'Verified equal-bar alternate realization.'));
    get('infinitesimal-button').addEventListener('click', () => mutate({type: 'infinitesimal', scale: get('infinitesimal-scale').value},
      'Infinitesimal displacement only; this is not asserted to be a finite flex.'));
    get('face-slider').addEventListener('input', e => { stage = Number(e.target.value); render(); });
    get('curve-t').addEventListener('input', () => render());
    get('correlation-button').addEventListener('click', () => run(() => {
      const point = elliptopePoint(get('corr-x').value, get('corr-y').value);
      current = elliptopeCase(point.point[0], point.point[1], selected.id);
      stage = 0; render(); diskSVG(point);
      get('verdict').textContent = point.status === 'outside'
        ? 'This selected matrix is outside the PSD cone. The correlation family still has feasible points.'
        : point.status === 'boundary' ? 'This selected matrix is PSD and lies on the boundary.' : 'This selected matrix is positive definite.';
      get('motion-note').textContent = 'Exact selected-point test: det = ' + point.determinant + '; inertia = (' + point.inertia.join(', ') + ').';
    }));
    get('canvas').addEventListener('pointerdown', e => {
      if (current.kind !== 'rigidity' || current.input.points[0].length !== 2) return;
      const joint = e.target.closest('[data-vertex]'), svg = get('geometry-svg');
      if (!joint || !svg || !projection) return;
      drag = {vertex: Number(joint.dataset.vertex), svg, projection: {...projection}, point: null};
      get('vertex-select').value = drag.vertex; fillVertex();
      get('canvas').setPointerCapture(e.pointerId); e.preventDefault();
    });
    get('canvas').addEventListener('pointermove', e => {
      if (!drag) return;
      const rect = drag.svg.getBoundingClientRect();
      const scale = Math.min(rect.width / 720, rect.height / 420);
      const offsetX = (rect.width - 720 * scale) / 2, offsetY = (rect.height - 420 * scale) / 2;
      const sx = (e.clientX - rect.left - offsetX) / scale, sy = (e.clientY - rect.top - offsetY) / scale;
      const x = Math.round((sx - drag.projection.ox) / drag.projection.scale * 16);
      const y = Math.round((drag.projection.oy - sy) / drag.projection.scale * 16);
      drag.point = [q(x).over(q(16)).toString(), q(y).over(q(16)).toString()];
      get('poke-x').value = drag.point[0]; get('poke-y').value = drag.point[1];
      const px = drag.projection.ox + x / 16 * drag.projection.scale, py = drag.projection.oy - y / 16 * drag.projection.scale;
      const joint = drag.svg.querySelector('[data-vertex="' + drag.vertex + '"]');
      joint.querySelector('circle').setAttribute('cx', px); joint.querySelector('circle').setAttribute('cy', py);
      joint.querySelector('text').setAttribute('x', px + 14); joint.querySelector('text').setAttribute('y', py - 12);
      drag.svg.querySelectorAll('[data-edge]').forEach(line => {
        const [i, j] = line.dataset.edge.split(',').map(Number);
        if (i === drag.vertex) { line.setAttribute('x1', px); line.setAttribute('y1', py); }
        if (j === drag.vertex) { line.setAttribute('x2', px); line.setAttribute('y2', py); }
      });
    });
    function endDrag() {
      if (!drag) return; const saved = drag; drag = null;
      if (saved.point) mutate({type: 'poke', vertex: saved.vertex, coords: saved.point}, 'Dragged vertex on the exact 1/16 coordinate grid; bars may change.');
    }
    get('canvas').addEventListener('pointerup', endDrag);
    get('canvas').addEventListener('pointercancel', () => { drag = null; render(); });
    setCase(selected);
  }
  return {canonical: x => q(x).toString(), add: (x, y) => q(x).plus(y).toString(),
    compare: (x, y) => q(x).compare(y), inertia: a => congruence(a).inertia,
    analyzeCase, inspectCase, applyAction, elliptopeCase, elliptopePoint, faceState, evaluateCurve, edgeLengths,
    distances: points => encode(distancesRaw(matrix(points))), mount};
});
