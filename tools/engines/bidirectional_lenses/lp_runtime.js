/* Q73 exact two-dimensional rational LP. No packages or network access. */
(function (root) {
  "use strict";

  function gcd(a, b) {
    a = a < 0n ? -a : a;
    b = b < 0n ? -b : b;
    while (b) { const r = a % b; a = b; b = r; }
    return a;
  }

  class Rational {
    constructor(n, d = 1n) {
      if (!d) throw new Error("Zero rational denominator");
      if (d < 0n) { n = -n; d = -d; }
      const g = gcd(n, d);
      this.n = n / g;
      this.d = d / g;
    }
    add(b) { b = q(b); return new Rational(this.n * b.d + b.n * this.d, this.d * b.d); }
    sub(b) { b = q(b); return new Rational(this.n * b.d - b.n * this.d, this.d * b.d); }
    mul(b) { b = q(b); return new Rational(this.n * b.n, this.d * b.d); }
    div(b) { b = q(b); return new Rational(this.n * b.d, this.d * b.n); }
    neg() { return new Rational(-this.n, this.d); }
    abs() { return this.n < 0n ? this.neg() : this; }
    cmp(b) { b = q(b); const v = this.n * b.d - b.n * this.d; return v < 0n ? -1 : v > 0n ? 1 : 0; }
    eq(b) { return this.cmp(b) === 0; }
    nz() { return this.n !== 0n; }
    toString() { return this.d === 1n ? String(this.n) : String(this.n) + "/" + String(this.d); }
    toJSON() { return this.toString(); }
  }

  function q(value) {
    if (value instanceof Rational) return value;
    if (typeof value === "bigint") return new Rational(value);
    if (typeof value === "number") {
      if (!Number.isSafeInteger(value)) throw new Error("Use an integer or decimal/fraction string, not a binary float");
      return new Rational(BigInt(value));
    }
    if (typeof value !== "string") throw new Error("Invalid rational parameter");
    if (/[^\x00-\x7f]/.test(value)) throw new Error("Rational input strings must be ASCII");
    const s = value.trim();
    const f = /^([+-]?\d+)[ \t\n\r\f\v]*\/[ \t\n\r\f\v]*([+-]?\d+)$/.exec(s);
    if (f) return new Rational(BigInt(f[1]), BigInt(f[2]));
    const d = /^([+-]?)(?:(\d+)(?:\.(\d*))?|\.(\d+))(?:[eE]([+-]?\d+))?$/.exec(s);
    if (!d) throw new Error("Invalid rational parameter: " + s);
    const frac = d[3] === undefined ? (d[4] || "") : d[3];
    let n = BigInt((d[2] || "0") + frac);
    if (d[1] === "-") n = -n;
    const exponent = BigInt(d[5] || "0") - BigInt(frac.length);
    return exponent >= 0n ? new Rational(n * 10n ** exponent) : new Rational(n, 10n ** (-exponent));
  }

  const zero = q(0), one = q(1);
  const dot = (a, b) => a.reduce((v, x, i) => v.add(x.mul(b[i])), zero);
  const det = (a, b) => a[0].mul(b[1]).sub(a[1].mul(b[0]));
  const neg = a => a.map(x => x.neg());
  const any = a => a.some(x => x.nz());
  const zeros = n => Array.from({length: n}, () => zero);
  const equal = (a, b) => a.length === b.length && a.every((x, i) => x.eq(b[i]));
  const min = a => a.reduce((x, y) => x.cmp(y) <= 0 ? x : y);
  const max = a => a.reduce((x, y) => x.cmp(y) >= 0 ? x : y);
  const sum = a => a.reduce((x, y) => x.add(y), zero);
  function lex(a, b) {
    for (let i = 0; i < Math.min(a.length, b.length); ++i) { const c = a[i].cmp(b[i]); if (c) return c; }
    return a.length - b.length;
  }
  function unique(vectors) {
    const map = new Map();
    for (const v of vectors) map.set(v.map(String).join(","), v.slice());
    return [...map.values()].sort(lex);
  }
  function json(value) {
    if (value instanceof Rational) return value.toString();
    if (Array.isArray(value)) return value.map(json);
    if (value && typeof value === "object") return Object.fromEntries(Object.entries(value).map(([k, v]) => [k, json(v)]));
    return value;
  }
  function model(raw) {
    if (!raw || !Array.isArray(raw.A) || !Array.isArray(raw.b) || !Array.isArray(raw.c)) throw new Error("Expected model with A, b, c");
    const A = raw.A.map(a => a.map(q)), b = raw.b.map(q), c = raw.c.map(q);
    if (A.some(a => a.length !== 2) || b.length !== A.length || c.length !== 2) throw new Error("Expected A with two columns, one b per row, and c of length two");
    return {A, b, c};
  }
  function rank(source) {
    const rows = source.filter(any).map(a => a.slice());
    if (!rows.length) return 0;
    let k = 0;
    for (let j = 0; j < rows[0].length; ++j) {
      const pivot = rows.findIndex((a, i) => i >= k && a[j].nz());
      if (pivot < 0) continue;
      [rows[k], rows[pivot]] = [rows[pivot], rows[k]];
      let scale = rows[k][j];
      rows[k] = rows[k].map(x => x.div(scale));
      for (let i = k + 1; i < rows.length; ++i) {
        scale = rows[i][j];
        rows[i] = rows[i].map((x, p) => x.sub(scale.mul(rows[k][p])));
      }
      if (++k === rows.length) break;
    }
    return k;
  }

  function feasible(A, b, strict = null, dimension = null) {
    const n = A.length ? A[0].length : (dimension === null ? 0 : dimension), m = A.length;
    strict = strict === null ? Array(m).fill(false) : strict.slice();
    const rows = A.map((a, i) => ({a: a.slice(), z: b[i], s: strict[i], w: Array.from({length: m}, (_, j) => q(Number(i === j)))}));
    function reduceRows(current) {
      const kept = new Map();
      for (let {a, z, s, w} of current) {
        const nonzero = a.find(x => x.nz());
        if (nonzero === undefined) {
          if (z.cmp(zero) < 0 || (!z.nz() && s)) return {rows: null, contradiction: {multipliers: w, rhs: z, strict: s}};
          continue;
        }
        const scale = nonzero.abs();
        a = a.map(x => x.div(scale)); z = z.div(scale); w = w.map(x => x.div(scale));
        const key = a.map(String).join(","), old = kept.get(key);
        if (!old || z.cmp(old.z) < 0 || (z.eq(old.z) && s && !old.s)) kept.set(key, {a, z, s, w});
      }
      return {rows: [...kept.values()], contradiction: null};
    }
    function solve(current, dim) {
      const reduced = reduceRows(current);
      if (reduced.contradiction) return {point: null, infeasibility: reduced.contradiction};
      current = reduced.rows;
      if (!dim) return {point: [], infeasibility: null};
      const pos = current.filter(r => r.a[dim - 1].cmp(zero) > 0), nn = current.filter(r => r.a[dim - 1].cmp(zero) < 0);
      const projected = current.filter(r => !r.a[dim - 1].nz()).map(r => ({...r, a: r.a.slice(0, -1)}));
      for (const r of pos) for (const s of nn) {
        const p = r.a[dim - 1], v = s.a[dim - 1].neg();
        projected.push({a: r.a.slice(0, -1).map((x, i) => x.div(p).add(s.a[i].div(v))), z: r.z.div(p).add(s.z.div(v)), s: r.s || s.s, w: r.w.map((x, i) => x.div(p).add(s.w[i].div(v)))});
      }
      const out = solve(projected, dim - 1);
      if (out.infeasibility) return out;
      const lows = [], highs = [];
      for (const r of current) if (r.a[dim - 1].nz()) {
        const bound = r.z.sub(dot(r.a.slice(0, -1), out.point)).div(r.a[dim - 1]);
        (r.a[dim - 1].cmp(zero) > 0 ? highs : lows).push([bound, r.s]);
      }
      const low = lows.length ? max(lows.map(v => v[0])) : null, high = highs.length ? min(highs.map(v => v[0])) : null;
      const ls = lows.some(v => v[0].eq(low) && v[1]), hs = highs.some(v => v[0].eq(high) && v[1]);
      const zeroOK = (low === null || low.cmp(zero) < 0 || (!low.nz() && !ls)) && (high === null || high.cmp(zero) > 0 || (!high.nz() && !hs));
      let value;
      if (zeroOK) value = zero;
      else if (low !== null && high !== null) value = low.add(high).div(q(2));
      else if (low !== null) value = low.add(q(Number(ls)));
      else if (high !== null) value = high.sub(q(Number(hs)));
      else value = zero;
      return {point: out.point.concat([value]), infeasibility: null};
    }
    return solve(rows, n);
  }

  function rays2(A) {
    const candidates = [[one, zero], [one.neg(), zero], [zero, one], [zero, one.neg()]];
    for (const a of A) candidates.push([a[1].neg(), a[0]], [a[1], a[0].neg()], neg(a));
    const rays = [];
    for (const d of candidates) if (any(d) && A.every(a => dot(a, d).cmp(zero) <= 0)) {
      const scale = sum(d.map(x => x.abs()));
      rays.push(d.map(x => x.div(scale)));
    }
    return unique(rays);
  }

  function polyhedron(A, b, knownPoint = null) {
    const point = knownPoint === null ? feasible(A, b, null, 2).point : knownPoint;
    if (point === null) return null;
    let vertices = [];
    for (let i = 0; i < A.length; ++i) for (let j = i + 1; j < A.length; ++j) {
      const delta = det(A[i], A[j]);
      if (!delta.nz()) continue;
      const x = [b[i].mul(A[j][1]).sub(A[i][1].mul(b[j])).div(delta), A[i][0].mul(b[j]).sub(b[i].mul(A[j][0])).div(delta)];
      if (A.every((a, k) => dot(a, x).cmp(b[k]) <= 0)) vertices.push(x);
    }
    vertices = unique(vertices);
    let generators = vertices.concat([point]);
    for (let i = 0; i < A.length; ++i) if (any(A[i])) {
      const boundary = feasible(A.concat([neg(A[i])]), b.concat([b[i].neg()]), null, 2).point;
      if (boundary !== null) generators.push(boundary);
    }
    generators = unique(generators);
    const rays = rays2(A), dim = rank(generators.map(v => v.map((x, k) => x.sub(point[k]))).concat(rays));
    return {A, b, anchor: point, vertices, generators, rays, dimension: dim, bounded: !rays.length, generator_semantics: "conv(generators)+cone(rays)"};
  }

  function dualVertices(A, c) {
    const m = A.length, points = [];
    if (!any(c)) return [zeros(m)];
    for (let i = 0; i < m; ++i) {
      const a = A[i], k = a.findIndex(x => x.nz());
      if (k >= 0) {
        const t = c[k].div(a[k]);
        if (t.cmp(zero) >= 0 && equal(a.map(x => t.mul(x)), c)) { const y = zeros(m); y[i] = t; points.push(y); }
      }
    }
    for (let i = 0; i < m; ++i) for (let j = i + 1; j < m; ++j) {
      const delta = det(A[i], A[j]);
      if (delta.nz()) {
        const u = det(c, A[j]).div(delta), v = det(A[i], c).div(delta);
        if (u.cmp(zero) >= 0 && v.cmp(zero) >= 0) { const y = zeros(m); y[i] = u; y[j] = v; points.push(y); }
      }
    }
    return unique(points);
  }

  function dualRays(A) {
    const m = A.length, rays = [];
    function add(indices, values) {
      if (values.every(x => x.cmp(zero) < 0)) values = neg(values);
      if (!values.every(x => x.cmp(zero) > 0)) return;
      const total = sum(values), y = zeros(m);
      indices.forEach((i, k) => { y[i] = values[k].div(total); });
      rays.push(y);
    }
    for (let i = 0; i < m; ++i) if (!any(A[i])) add([i], [one]);
    for (let i = 0; i < m; ++i) for (let j = i + 1; j < m; ++j) {
      if (!det(A[i], A[j]).nz() && any(A[i]) && any(A[j])) {
        const k = A[i][0].nz() ? 0 : 1;
        if (A[i][k].mul(A[j][k]).cmp(zero) < 0) add([i, j], [A[j][k].abs(), A[i][k].abs()]);
      }
    }
    for (let i = 0; i < m; ++i) for (let j = i + 1; j < m; ++j) for (let k = j + 1; k < m; ++k) add([i, j, k], [det(A[j], A[k]), det(A[k], A[i]), det(A[i], A[j])]);
    return unique(rays);
  }

  function analyzeRaw(raw) {
    const {A, b, c} = model(raw), normalized = {A, b, c};
    const pf = feasible(A, b, null, 2), dv = dualVertices(A, c), dr = dualRays(A);
    const p = {status: null, feasible_point: pf.point, vertices: [], optimal_point: null, value: null, improving_ray: null, farkas: null, optimal_face: null};
    const d = {status: null, feasible_point: dv.length ? dv[0] : null, vertices: dv, rays: dr, optimal_point: null, value: null, improving_ray: null, infeasibility_witness: null, optimal_face: null};
    const coupling = {status: "infeasible", classification: "coupled_infeasible", law: "primal_dual_optimal_pair", fiber_cardinality: "zero", fiber_dimension: null};
    const result = {model: normalized, convention: "primal_max_dual_min", primal: p, dual: d, coupling, complementary_slackness: [], selection: "Displayed witnesses are deterministic computational choices, not canonical or equivariant lifts."};
    if (!dv.length) {
      const sep = feasible(A.concat([neg(c)]), zeros(A.length).concat([one.neg()]), null, 2).point;
      if (sep === null) throw new Error("Dual cone alternative failed");
      d.status = "infeasible"; d.infeasibility_witness = sep;
    }
    if (pf.point === null) {
      p.status = "infeasible"; p.farkas = pf.infeasibility.multipliers.slice();
      if (dv.length) { d.status = "unbounded"; d.improving_ray = p.farkas; }
      coupling.reason = "No feasible primal point; Farkas multiplier names the inconsistent constraint combination.";
      return result;
    }
    const poly = polyhedron(A, b, pf.point);
    p.vertices = poly.vertices; p.feasible_region = poly;
    if (!dv.length) {
      p.status = "unbounded"; p.improving_ray = d.infeasibility_witness;
      coupling.reason = "The primal objective improves along a feasible recession ray; no dual feasible vector exists.";
      return result;
    }
    const value = min(dv.map(y => dot(b, y))), odv = dv.filter(y => dot(b, y).eq(value)), odr = dr.filter(r => !dot(b, r).nz());
    const faceA = A.concat([c, neg(c)]), faceB = b.concat([value, value.neg()]);
    const x = feasible(faceA, faceB, null, 2).point;
    if (x === null) throw new Error("Primal/dual attainment failed");
    const y = odv[0], pface = polyhedron(faceA, faceB, x), ddim = rank(odv.map(z => z.map((v, j) => v.sub(y[j]))).concat(odr));
    const dface = {vertices: odv, rays: odr, anchor: y, dimension: ddim, bounded: !odr.length, generator_semantics: "conv(vertices)+cone(rays)"};
    Object.assign(p, {status: "optimal", optimal_point: x, value, optimal_face: pface});
    Object.assign(d, {status: "optimal", optimal_point: y, value, optimal_face: dface});
    const fdim = pface.dimension + ddim;
    Object.assign(coupling, {status: "feasible", classification: fdim ? "ambiguous_multi_lift" : "unique_sync", fiber_cardinality: fdim ? "continuum" : "one", fiber_dimension: fdim, reason: "All optimal lifts are the Cartesian product of the stated primal and dual optimal faces."});
    result.complementary_slackness = A.map((a, i) => ({index: i, slack: b[i].sub(dot(a, x)), dual: y[i], active: dot(a, x).eq(b[i]), positive: y[i].cmp(zero) > 0, product: y[i].mul(b[i].sub(dot(a, x)))}));
    return result;
  }
  const analyze = raw => json(analyzeRaw(raw));

  function membership(raw, xx, yy) {
    const {A, b, c} = model(raw), x = xx.map(q), y = yy.map(q);
    if (x.length !== 2 || y.length !== A.length) return {valid: false, reason: "Witness dimensions disagree with the model"};
    const slacks = A.map((a, i) => b[i].sub(dot(a, x)));
    const equations = [0, 1].map(k => sum(A.map((a, j) => a[k].mul(y[j]))).sub(c[k]));
    const gap = dot(b, y).sub(dot(c, x));
    const valid = slacks.every(s => s.cmp(zero) >= 0) && y.every(v => v.cmp(zero) >= 0) && !any(equations) && !gap.nz();
    return json({valid, slacks, dual_equation_residual: equations, duality_gap: gap, products: slacks.map((s, i) => s.mul(y[i]))});
  }

  function edit(raw, pane, index, value) {
    const {A, b, c} = model(raw); value = q(value);
    if (["primal", "dual", "primal.b", "dual.objective", "b"].includes(pane)) {
      if (!Number.isInteger(index) || index < 0 || index >= b.length) throw new Error("Constraint index out of range");
      b[index] = value;
    } else if (["objective", "c"].includes(pane)) {
      if (index !== 0 && index !== 1) throw new Error("Objective index out of range");
      c[index] = value;
    } else if (pane === "A") {
      if (!Array.isArray(index) || index.length !== 2 || !Number.isInteger(index[0]) || index[0] < 0 || index[0] >= A.length || (index[1] !== 0 && index[1] !== 1)) throw new Error("Matrix index out of range");
      A[index[0]][index[1]] = value;
    } else throw new Error("Unknown LP pane");
    return json({A, b, c});
  }

  function changes(before, after) {
    const out = {dual_objective: [], primal_coordinates: [], dual_coordinates: [], primal_active: [], dual_positive: []};
    before.model.b.forEach((v, i) => { if (v !== after.model.b[i]) out.dual_objective.push(i); });
    if (before.coupling.status !== "feasible" || after.coupling.status !== "feasible") return out;
    for (const [name, side] of [["primal_coordinates", "primal"], ["dual_coordinates", "dual"]]) before[side].optimal_point.forEach((v, i) => { if (v !== after[side].optimal_point[i]) out[name].push(i); });
    for (const [name, field] of [["primal_active", "active"], ["dual_positive", "positive"]]) before.complementary_slackness.forEach((v, i) => { if (v[field] !== after.complementary_slackness[i][field]) out[name].push(i); });
    return out;
  }

  function counterfactual(raw, index, value) {
    const before = analyze(raw), after = analyze(edit(raw, "primal", index, value));
    return {scope: "specified_rational_intervention", source: {parameter: "b", index, before: before.model.b[index], after: after.model.b[index]}, before, after, changed: changes(before, after), witness_loss: before.coupling.status === "feasible" && after.coupling.status !== "feasible", selection_scope: "Changes compare the displayed deterministic witnesses; global relational dependence is returned by dependencies()."};
  }

  function affineCost(v, b, index) { return [dot(v, b).sub(v[index].mul(b[index])), v[index]]; }
  function cellSample(lower, upper, baseline = null) {
    let t;
    if (lower === null && upper === null) t = zero;
    else if (lower === null) t = upper.sub(one);
    else if (upper === null) t = lower.add(one);
    else t = lower.add(upper).div(q(2));
    if (baseline !== null && t.eq(baseline)) t = upper === null ? t.add(one) : t.add(upper).div(q(2));
    return t;
  }

  function parametricFaces(A, b, c, index) {
    const vertices = dualVertices(A, c), rays = dualRays(A), costs = vertices.map(v => affineCost(v, b, index)), rcosts = rays.map(v => affineCost(v, b, index));
    const rootMap = new Map();
    for (const [alpha, beta] of rcosts) if (beta.nz()) { const r = alpha.neg().div(beta); rootMap.set(String(r), r); }
    for (let i = 0; i < costs.length; ++i) for (let j = i + 1; j < costs.length; ++j) {
      const alpha = costs[i][0].sub(costs[j][0]), beta = costs[i][1].sub(costs[j][1]);
      if (beta.nz()) { const r = alpha.neg().div(beta); rootMap.set(String(r), r); }
    }
    const roots = [...rootMap.values()].sort((x, y) => x.cmp(y)), cells = [], bounds = [null, ...roots, null];
    for (let j = 0; j + 1 < bounds.length; ++j) {
      cells.push({kind: "open_interval", lower: bounds[j], upper: bounds[j + 1], sample: cellSample(bounds[j], bounds[j + 1], b[index])});
      if (bounds[j + 1] !== null) { const t = bounds[j + 1]; cells.push({kind: "point", lower: t, upper: t, sample: t}); }
    }
    for (const cell of cells) {
      const t = cell.sample, negative = [];
      rcosts.forEach(([alpha, beta], j) => { if (alpha.add(beta.mul(t)).cmp(zero) < 0) negative.push(j); });
      if (!vertices.length || negative.length) {
        Object.assign(cell, {coupled_status: "infeasible", reason: !vertices.length ? "dual_infeasible" : "primal_infeasible", negative_ray_indices: negative, optimal_vertex_indices: [], zero_ray_indices: [], value_affine: null});
        continue;
      }
      const values = costs.map(([alpha, beta]) => alpha.add(beta.mul(t))), best = min(values), iv = [], ir = [];
      values.forEach((v, j) => { if (v.eq(best)) iv.push(j); });
      rcosts.forEach(([alpha, beta], j) => { if (!alpha.add(beta.mul(t)).nz()) ir.push(j); });
      Object.assign(cell, {coupled_status: "feasible", reason: null, negative_ray_indices: [], optimal_vertex_indices: iv, zero_ray_indices: ir, value_affine: {constant: costs[iv[0]][0], slope: costs[iv[0]][1]}});
      cell.dual_coordinate_ranges = A.map((_, k) => {
        const lo = min(iv.map(j => vertices[j][k])), hi = ir.some(j => rays[j][k].cmp(zero) > 0) ? null : max(iv.map(j => vertices[j][k]));
        return {min: lo, max: hi, max_unbounded: hi === null, can_be_positive: hi === null || hi.cmp(zero) > 0, can_be_zero: !lo.nz()};
      });
    }
    return {critical_values: roots, dual_vertices: vertices, dual_rays: rays, vertex_costs: costs.map(([a, k]) => ({constant: a, slope: k})), ray_costs: rcosts.map(([a, k]) => ({constant: a, slope: k})), cells};
  }

  function cellSystem(A, b, c, index, cell) {
    const rows = A.map((a, j) => [q(-Number(j === index)), ...a]), rhs = b.map((z, j) => j === index ? zero : z), strict = Array(A.length).fill(false);
    const alpha = cell.value_affine.constant, beta = cell.value_affine.slope;
    rows.push([beta.neg(), ...c], [beta, ...neg(c)]); rhs.push(alpha, alpha.neg()); strict.push(false, false);
    const open = cell.kind === "open_interval";
    if (cell.lower !== null) { rows.push([one.neg(), zero, zero]); rhs.push(cell.lower.neg()); strict.push(open); }
    if (cell.upper !== null) { rows.push([one, zero, zero]); rhs.push(cell.upper); strict.push(open); }
    return {rows, rhs, strict};
  }

  function dependencies(raw, index, witness = null) {
    const {A, b, c} = model(raw);
    if (!Number.isInteger(index) || index < 0 || index >= A.length) throw new Error("Constraint index out of range");
    const base = analyzeRaw(raw), partition = parametricFaces(A, b, c, index);
    const result = {scope: "all_rational_fixed_complement_optimal_pairs", source: {parameter: "b", index, baseline: b[index]}, semantics: "A mark is dependent iff some rational t != baseline and some optimal pair at t changes that mark relative to the stated base pair.", base_witness: null, perturbations_exist: false, dependent: {dual_objective: [], primal_coordinates: [], dual_coordinates: [], primal_active: [], dual_positive: []}, witnesses: {}, invariance_certificates: {}, ...partition};
    if (base.coupling.status !== "feasible") { result.base_status = "no_optimal_pair"; return json(result); }
    let x0, y0;
    if (witness === null) { x0 = base.primal.optimal_point; y0 = base.dual.optimal_point; }
    else {
      x0 = witness.x.map(q); y0 = witness.y.map(q);
      if (!membership(raw, x0, y0).valid) throw new Error("Base witness is not an optimal pair");
    }
    result.base_witness = {x: x0, y: y0}; result.base_status = "optimal_pair";
    const active0 = A.map((a, j) => dot(a, x0).eq(b[j])), positive0 = y0.map(v => v.cmp(zero) > 0), vertices = partition.dual_vertices, rays = partition.dual_rays;
    const eligible = partition.cells.map((cell, k) => [k, cell]).filter(([, cell]) => cell.coupled_status === "feasible" && !(cell.kind === "point" && cell.sample.eq(b[index])));
    result.perturbations_exist = Boolean(eligible.length);
    if (!eligible.length) return json(result);
    result.dependent.dual_objective = [index];
    function putWitness(mark, target, cellIndex, t, x, y) {
      result.dependent[mark].push(target); result.witnesses[mark + ":" + target] = {cell: cellIndex, parameter: t, x, y};
    }
    for (const mark of ["dual_coordinates", "dual_positive"]) for (let j = 0; j < A.length; ++j) {
      let found = false;
      for (const [cellIndex, cell] of eligible) {
        const candidates = cell.optimal_vertex_indices.map(k => vertices[k]);
        candidates.push(...cell.zero_ray_indices.map(k => candidates[0].map((v, p) => v.add(rays[k][p]))));
        const y = candidates.find(v => mark === "dual_coordinates" ? !v[j].eq(y0[j]) : (v[j].cmp(zero) > 0) !== positive0[j]);
        if (y !== undefined) {
          const t = cell.sample, bb = b.slice(); bb[index] = t;
          const val = dot(bb, y), x = feasible(A.concat([c, neg(c)]), bb.concat([val, val.neg()]), null, 2).point;
          putWitness(mark, j, cellIndex, t, x, y); found = true; break;
        }
      }
      if (!found) result.invariance_certificates[mark + ":" + j] = {kind: "all_parametric_dual_face_ranges", cells: eligible.map(([k]) => k)};
    }
    for (const [mark, count] of [["primal_coordinates", 2], ["primal_active", A.length]]) for (let j = 0; j < count; ++j) {
      const failures = []; let found = false;
      for (const [cellIndex, cell] of eligible) {
        const {rows, rhs, strict} = cellSystem(A, b, c, index, cell);
        const exclusions = cell.kind === "point" ? [null] : [[[one, zero, zero], b[index]], [[one.neg(), zero, zero], b[index].neg()]];
        let variations;
        if (mark === "primal_coordinates") {
          const vector = zeros(3); vector[j + 1] = one;
          variations = [[[vector], [x0[j]], [true]], [[neg(vector)], [x0[j].neg()], [true]]];
        } else {
          const vector = [q(-Number(j === index)), ...A[j]], bound = j === index ? zero : b[j];
          variations = active0[j] ? [[[vector], [bound], [true]]] : [[[vector, neg(vector)], [bound, bound.neg()], [false, false]]];
        }
        for (let side = 0; side < exclusions.length; ++side) {
          const exclusion = exclusions[side], erows = exclusion === null ? [] : [exclusion[0]], erhs = exclusion === null ? [] : [exclusion[1]], estrict = exclusion === null ? [] : [true];
          for (let variation = 0; variation < variations.length; ++variation) {
            const [vrows, vrhs, vstrict] = variations[variation], rr = rows.concat(erows, vrows), bb = rhs.concat(erhs, vrhs), ss = strict.concat(estrict, vstrict);
            const out = feasible(rr, bb, ss, 3);
            if (out.point !== null) {
              const [t, ...x] = out.point, y = vertices[cell.optimal_vertex_indices[0]];
              putWitness(mark, j, cellIndex, t, x, y); found = true; break;
            }
            failures.push({cell: cellIndex, baseline_side: exclusion === null ? null : side, variation, certificate: out.infeasibility});
          }
          if (found) break;
        }
        if (found) break;
      }
      if (!found) result.invariance_certificates[mark + ":" + j] = {kind: "strict_fourier_motzkin_alternatives", tests: failures};
    }
    return json(result);
  }

  function verifyInfeasibility(AA, bb, strict, certificate) {
    const A = AA.map(a => a.map(q)), b = bb.map(q), weights = certificate.multipliers.map(q);
    if (weights.length !== A.length || weights.some(w => w.cmp(zero) < 0)) return false;
    const n = A.length ? A[0].length : 0;
    for (let j = 0; j < n; ++j) if (sum(A.map((a, i) => weights[i].mul(a[j]))).nz()) return false;
    const bound = dot(weights, b);
    return bound.cmp(zero) < 0 || (!bound.nz() && weights.some((w, i) => w.cmp(zero) > 0 && strict[i]));
  }

  function squareSolve(matrix, rhs) {
    const n = matrix.length, rows = matrix.map((a, i) => a.concat([rhs[i]]));
    for (let k = 0; k < n; ++k) {
      const pivot = rows.findIndex((row, j) => j >= k && row[k].nz());
      if (pivot < 0) return null;
      [rows[k], rows[pivot]] = [rows[pivot], rows[k]];
      let scale = rows[k][k];
      rows[k] = rows[k].map(x => x.div(scale));
      for (let j = 0; j < n; ++j) if (j !== k) {
        scale = rows[j][k];
        rows[j] = rows[j].map((x, i) => x.sub(scale.mul(rows[k][i])));
      }
    }
    return rows.map(row => row[n]);
  }

  function* supports(n, count, start = 0, prefix = []) {
    if (!count) { yield prefix; return; }
    for (let i = start; i <= n - count; ++i) yield* supports(n, count - 1, i + 1, prefix.concat([i]));
  }

  function euclideanProject(B, d, E, f, reference) {
    const n = reference.length, independent = [], equalityIndices = [];
    E.forEach((row, i) => { if (rank(independent.concat([row])) > independent.length) { independent.push(row); equalityIndices.push(i); } });
    const equalityRank = independent.length;
    for (let count = 0; count <= Math.min(B.length, n - equalityRank); ++count) for (const support of supports(B.length, count)) {
      const H = independent.concat(support.map(i => B[i]));
      if (rank(H) !== H.length) continue;
      const h = equalityIndices.map(i => f[i]).concat(support.map(i => d[i]));
      const gram = H.map(a => H.map(b => dot(a, b)));
      const multipliers = squareSolve(gram, H.map((a, i) => dot(a, reference).sub(h[i])));
      if (multipliers === null || multipliers.slice(equalityRank).some(v => v.cmp(zero) < 0)) continue;
      const point = reference.map((v, k) => v.sub(sum(H.map((row, j) => multipliers[j].mul(row[k])))));
      if (B.some((a, i) => dot(a, point).cmp(d[i]) > 0) || E.some((a, i) => !dot(a, point).eq(f[i]))) continue;
      const eqmult = zeros(E.length), ineqmult = zeros(B.length);
      equalityIndices.forEach((i, j) => { eqmult[i] = multipliers[j]; });
      support.forEach((i, j) => { ineqmult[i] = multipliers[equalityRank + j]; });
      const distance = sum(point.map((v, i) => { const diff = v.sub(reference[i]); return diff.mul(diff); }));
      return {point, equality_multipliers: eqmult, inequality_multipliers: ineqmult, distance_squared: distance};
    }
    throw new Error("Nonempty closed polyhedron has no enumerated Euclidean KKT projection");
  }

  function lift(raw, baselineWitness, options = null) {
    if (!options || typeof options !== "object" || Object.keys(options).length !== 1 || options.metric !== "euclidean") throw new Error("Explicit options {'metric': 'euclidean'} are required");
    const {A, b, c} = model(raw);
    if (!baselineWitness || typeof baselineWitness !== "object" || Object.keys(baselineWitness).sort().join(",") !== "x,y") throw new Error("Expected baseline_witness with x and y");
    const x0 = baselineWitness.x.map(q), y0 = baselineWitness.y.map(q);
    if (x0.length !== 2 || y0.length !== A.length) throw new Error("Reference-pair dimensions disagree with the target model");
    const analysisResult = analyzeRaw(raw), dim = analysisResult.coupling.fiber_dimension;
    const result = {policy: "euclidean", model: {A, b, c}, baseline_witness: {x: x0, y: y0}, status: analysisResult.coupling.status, classification: "coupled_infeasible", fiber_dimension: dim, witness: null, distance_squared: null, primal_kkt: null, dual_kkt: null};
    if (result.status !== "feasible") return json(result);
    const value = analysisResult.primal.value, p = euclideanProject(A, b, [c], [value], x0), m = A.length;
    const B = Array.from({length: m}, (_, i) => Array.from({length: m}, (_, j) => q(-Number(i === j))));
    const E = [0, 1].map(k => A.map(a => a[k])).concat([b]);
    const d = euclideanProject(B, zeros(m), E, c.concat([value]), y0);
    Object.assign(result, {classification: dim === 0 ? "unique_sync" : "canonical_equivariant_lift", witness: {x: p.point, y: d.point}, distance_squared: p.distance_squared.add(d.distance_squared), primal_kkt: p, dual_kkt: d});
    return json(result);
  }

  function displayNumber(value) {
    const r = q(value);
    if (!r.n) return 0;
    const sign = r.n < 0n ? "-" : "", numerator = (r.n < 0n ? -r.n : r.n).toString(), denominator = r.d.toString();
    const a = numerator.slice(0, 17), b = denominator.slice(0, 17);
    const mantissa = (Number(a) / 10 ** (a.length - 1)) / (Number(b) / 10 ** (b.length - 1));
    return Number(sign + mantissa.toPrecision(17) + "e" + (numerator.length - denominator.length));
  }

  const api = {analyze, analysis: analyze, edit, membership, counterfactual, dependencies, lift, verifyInfeasibility, rational: value => q(value).toString(), displayNumber};
  root.Q73LP = api;
  if (typeof module !== "undefined" && module.exports) module.exports = api;
})(typeof globalThis !== "undefined" ? globalThis : this);
