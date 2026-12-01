(function (root, factory) {
  'use strict';
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  root.Q68Viewer = api;
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';

  const DEFAULT_LIMITS = {maxNodes: 512, maxEdges: 3000};
  const FULL_LIMITS = {maxNodes: 8192, maxEdges: 60000};
  const COLORS = ['#126b72', '#d38727', '#7455aa', '#c34f51', '#356bad', '#799734'];
  const titles = {rect_shell: 'Rectangular shell growth', cyclic: 'Cyclic residue family',
    cyclic_product: 'Product of cyclic groups', cube: 'Cartesian cube graph', path_swaps: 'Path-swap graph'};
  const lawNames = {commutative: 'Commutative', exponent_two: 'Every square is the identity',
    nontrivial: 'More than one element', mul_commutative: 'Multiplication commutes',
    no_zero_divisors: 'No nonzero zero divisors', reduced: 'No nonzero nilpotents',
    total: 'Total order', connected: 'Connected order graph', has_least: 'Has a least element',
    has_greatest: 'Has a greatest element', deterministic: 'Action-deterministic',
    deadlock_free: 'Every state has a successor', acyclic: 'No directed cycle',
    safe: 'No reachable bad observation', all_reachable: 'Every state is reachable'};
  function esc(value) {
    return String(value).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;',
      '"': '&quot;', "'": '&#39;'}[c]));
  }
  function range(n) { return Array.from({length: n}, (_, i) => i); }
  function exactInteger(value) {
    if (!Number.isSafeInteger(value)) throw new Error('Browser exact-integer range exceeded');
    return value;
  }
  function exactProduct(a, b) { return exactInteger(exactInteger(a) * exactInteger(b)); }
  function exactSum(a, b) { return exactInteger(exactInteger(a) + exactInteger(b)); }
  function affine(pair, n) { return exactSum(exactProduct(pair[0], n), pair[1]); }
  function choose(n, k) {
    if (k < 0 || n < 0 || k > n) return 0;
    k = Math.min(k, n - k);
    let result = 1n;
    for (let i = 1; i <= k; i++) {
      result = result * BigInt(n - k + i) / BigInt(i);
      if (result > BigInt(Number.MAX_SAFE_INTEGER)) throw new Error('Preview count exceeds exact JavaScript integer range');
    }
    return Number(result);
  }
  function checkedCounts(record, n) {
    if (!Number.isInteger(n) || n < 1 || n > 12 || n < record.n0)
      throw new Error('n must be an integer in the certified preview range 1..12 and at least n0');
    const p = record.parameters;
    let counts;
    if (record.kind === 'rect_shell') {
      const width = affine(p.width, n), height = affine(p.height, n);
      counts = {width, height, cells: exactProduct(width, height),
        next_shell: exactProduct(affine(p.width, n + 1), affine(p.height, n + 1)) - exactProduct(width, height)};
    } else if (record.kind === 'cyclic') {
      const modulus = affine(p.modulus, n);
      counts = {modulus, vertices: modulus, arcs: modulus};
    } else if (record.kind === 'cyclic_product') {
      const pp = affine(p.p, n), q = affine(p.q, n);
      const vertices = exactProduct(pp, q);
      counts = {p: pp, q, vertices, arcs: exactProduct(2, vertices)};
    } else if (record.kind === 'cube') {
      const dimension = affine(p.dimension, n);
      counts = {dimension, vertices: exactInteger(2 ** dimension),
        edges: dimension === 0 ? 0 : exactProduct(dimension, 2 ** (dimension - 1))};
    } else if (record.kind === 'path_swaps') {
      const east = affine(p.east, n), north = affine(p.north, n);
      const length = exactSum(east, north);
      if (length > 4096) throw new Error('Browser word length limit is 4096');
      counts = {east, north, vertices: choose(length, east),
        edges: exactProduct(length - 1, choose(length - 2, east - 1)), dimension: exactProduct(east, north)};
    } else throw new Error('Unsupported certified schematic kind: ' + record.kind);
    for (const value of Object.values(counts)) if (!Number.isSafeInteger(value) || value < 0)
      throw new Error('Preview count exceeds exact nonnegative integer range');
    return counts;
  }
  function find(records, id, kind) {
    const record = records.find(item => item.id === id);
    if (!record) throw new Error('Unknown ' + kind + ': ' + id);
    return record;
  }
  function initial(bundle) {
    if (bundle.schematics.length) {
      const item = bundle.schematics[0];
      return {mode: 'schematic', id: item.id, n: Math.max(1, item.n0)};
    }
    if (bundle.hierarchies.length) return {mode: 'hierarchy', id: bundle.hierarchies[0].id, path: []};
    throw new Error('The bundle has no schematic or hierarchy');
  }
  function scopeFor(hierarchy, path) {
    let level = hierarchy.levels.length - 1, scope = range(hierarchy.levels[level].size);
    for (const step of path) {
      if (step.level !== level || !scope.includes(step.node) || level === 0)
        throw new Error('Invalid quotient-fiber path');
      level--;
      scope = hierarchy.steps[level].map.flatMap((image, i) => image === step.node ? [i] : []);
    }
    return {level, scope};
  }
  function relationEdges(kind, level) {
    if (kind === 'lts') return level.edges.map(edge => edge.slice());
    if (kind !== 'poset') return [];
    const edges = [];
    for (let x = 0; x < level.size; x++) for (let y = 0; y < level.size; y++) {
      if (x === y || !level.leq[x][y]) continue;
      let cover = true;
      for (let z = 0; z < level.size; z++) if (z !== x && z !== y && level.leq[x][z] && level.leq[z][y]) {
        cover = false; break;
      }
      if (cover) edges.push([x, '≤', y]);
    }
    return edges;
  }
  function scopedOperations(level, scope) {
    const result = {};
    for (const [name, operation] of Object.entries(level.ops || {})) {
      const rows = [];
      function visit(inputs, index) {
        if (inputs.length === operation.arity) {
          rows.push(inputs.concat(operation.table[index])); return;
        }
        for (const value of scope) visit(inputs.concat(value), index * level.size + value);
      }
      visit([], 0); result[name] = rows;
    }
    return result;
  }
  function factorState(hierarchy, factor, value) {
    const product = hierarchy.factorization;
    if (!product || !Number.isInteger(factor) || factor < 0 || factor >= product.factors.length)
      throw new Error('Unknown direct-product factor');
    if (!Number.isInteger(value) || value < 0 || value >= product.factors[factor].size)
      throw new Error('Coordinate value is outside the selected factor');
    const scope = product.map.flatMap((coordinates, source) => coordinates[factor] === value ? [source] : []);
    return {factor, value, scope,
      coordinates: scope.map(source => ({source, coordinates: product.map[source].slice()})),
      operations: scopedOperations(hierarchy.levels[0], scope)};
  }
  function materialize(bundle, current) {
    if (current.mode === 'schematic') {
      const item = find(bundle.schematics, current.id, 'schematic');
      return {mode: 'schematic', id: item.id, kind: item.kind, n: current.n,
        counts: checkedCounts(item, current.n)};
    }
    const h = find(bundle.hierarchies, current.id, 'hierarchy');
    const {level, scope} = scopeFor(h, current.path), selected = new Set(scope);
    const allEdges = relationEdges(h.kind, h.levels[level]);
    return {mode: 'hierarchy', id: h.id, kind: h.kind, level, scope,
      path: current.path.map(item => ({level: item.level, node: item.node})),
      source_members: scope.flatMap(i => h.levels[level].members[i]).sort((a, b) => a - b),
      edges: allEdges.filter(([s, , t]) => selected.has(s) && selected.has(t)),
      boundary_edges: allEdges.filter(([s, , t]) => selected.has(s) !== selected.has(t)),
      operations: scopedOperations(h.levels[level], scope)};
  }
  function state(bundle, actions) {
    let current = initial(bundle);
    for (const action of actions || []) {
      if (action.type === 'schematic') {
        const item = find(bundle.schematics, action.id, 'schematic');
        current = {mode: 'schematic', id: item.id, n: Math.max(1, item.n0)};
      } else if (action.type === 'hierarchy') {
        find(bundle.hierarchies, action.id, 'hierarchy');
        current = {mode: 'hierarchy', id: action.id, path: []};
      } else if (action.type === 'n') {
        if (current.mode !== 'schematic') throw new Error('n is available only in schematic mode');
        checkedCounts(find(bundle.schematics, current.id, 'schematic'), action.n);
        current = {...current, n: action.n};
      } else if (action.type === 'zoom') {
        if (current.mode !== 'hierarchy') throw new Error('Zoom is available only in hierarchy mode');
        const h = find(bundle.hierarchies, current.id, 'hierarchy'), view = scopeFor(h, current.path);
        if (view.level === 0) throw new Error('Already at the finest level');
        if (!Number.isInteger(action.node) || !view.scope.includes(action.node)) throw new Error('Zoom node is not visible in the current scope');
        current = {...current, path: current.path.concat({level: view.level, node: action.node})};
      } else if (action.type === 'out') {
        if (current.mode !== 'hierarchy') throw new Error('Zoom out is available only in hierarchy mode');
        current = {...current, path: current.path.slice(0, -1)};
      } else throw new Error('Unknown viewer action: ' + action.type);
    }
    return materialize(bundle, current);
  }

  function instantiate(record, n, limits) {
    const counts = checkedCounts(record, n), cap = {...DEFAULT_LIMITS, ...(limits || {})};
    const nodes = [], edges = [], cells = [];
    if (record.kind === 'rect_shell') {
      for (let i = 0; i < Math.min(counts.cells, cap.maxNodes); i++)
        cells.push({id: i, x: i % counts.width, y: Math.floor(i / counts.width)});
      return {counts, nodes, edges, cells, totalNodes: 0, totalEdges: 0,
        truncated: cells.length !== counts.cells};
    }
    const totalNodes = counts.vertices, totalEdges = counts.edges ?? counts.arcs;
    const shown = Math.min(totalNodes, cap.maxNodes);
    function addEdge(source, target, label, directed) {
      if (source < shown && target < shown && edges.length < cap.maxEdges)
        edges.push({source, target, label, directed});
    }
    if (record.kind === 'cyclic') {
      for (let i = 0; i < shown; i++) {
        const angle = -Math.PI / 2 + 2 * Math.PI * i / totalNodes;
        nodes.push({id: i, label: String(i), x: 400 + 230 * Math.cos(angle), y: 275 + 220 * Math.sin(angle)});
        addEdge(i, (i + 1) % totalNodes, '+1', true);
      }
    } else if (record.kind === 'cyclic_product') {
      for (let i = 0; i < shown; i++) {
        const x = Math.floor(i / counts.q), y = i % counts.q;
        nodes.push({id: i, label: '(' + x + ',' + y + ')',
          x: 65 + 665 * (counts.p === 1 ? 0.5 : x / (counts.p - 1)),
          y: 70 + 400 * (counts.q === 1 ? 0.5 : y / (counts.q - 1))});
        addEdge(i, ((x + 1) % counts.p) * counts.q + y, 'p', true);
        addEdge(i, x * counts.q + (y + 1) % counts.q, 'q', true);
      }
    } else if (record.kind === 'cube') {
      const d = counts.dimension;
      for (let i = 0; i < shown; i++) {
        for (let bit = 0; bit < d; bit++) {
          const value = Math.floor(i / 2 ** bit) % 2;
          if (value === 0) addEdge(i, i + 2 ** bit, String(bit + 1), false);
        }
        // Strictly convex vertex positions keep a chord interior away from
        // every other vertex. Crossings of chord interiors remain nonsemantic.
        const angle = -Math.PI / 2 + 2 * Math.PI * i / totalNodes;
        nodes.push({id: i, label: i.toString(2).padStart(d, '0'),
          x: totalNodes === 1 ? 400 : 400 + 340 * Math.cos(angle),
          y: totalNodes === 1 ? 275 : 275 + 225 * Math.sin(angle)});
      }
    } else if (record.kind === 'path_swaps') {
      const words = [];
      const word = Array(counts.east).fill('E').concat(Array(counts.north).fill('N'));
      while (words.length < shown) {
        words.push(word.join(''));
        let pivot = word.length - 2;
        while (pivot >= 0 && word[pivot] >= word[pivot + 1]) pivot--;
        if (pivot < 0) break;
        let successor = word.length - 1;
        while (word[successor] <= word[pivot]) successor--;
        [word[pivot], word[successor]] = [word[successor], word[pivot]];
        for (let left = pivot + 1, right = word.length - 1; left < right; left++, right--)
          [word[left], word[right]] = [word[right], word[left]];
      }
      const index = new Map(words.map((word, i) => [word, i])), ranks = new Map();
      const inv = word => {
        let north = 0, rank = 0;
        for (const letter of word) { if (letter === 'N') north++; else rank += north; }
        return rank;
      };
      for (const word of words) { const r = inv(word); ranks.set(r, (ranks.get(r) || 0) + 1); }
      const used = new Map();
      for (let i = 0; i < words.length; i++) {
        const word = words[i], r = inv(word), row = used.get(r) || 0;
        used.set(r, row + 1);
        nodes.push({id: i, label: word, x: 40 + 720 * (counts.dimension ? r / counts.dimension : 0.5),
          y: 45 + 455 * (row + 1) / (ranks.get(r) + 1)});
        for (let j = 0; j + 1 < word.length; j++) if (word.slice(j, j + 2) === 'EN') {
          const neighbor = word.slice(0, j) + 'NE' + word.slice(j + 2);
          if (index.has(neighbor)) addEdge(i, index.get(neighbor), String(j + 1), false);
        }
      }
    }
    return {counts, nodes, edges, cells, totalNodes, totalEdges,
      truncated: nodes.length !== totalNodes || edges.length !== totalEdges};
  }

  function svgStart(label) {
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 550" role="img" aria-label="' + esc(label) + '">' +
      '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="#72868b"/></marker></defs>';
  }
  function glyphRadius(graph, record) {
    let radius = graph.nodes.length > 2000 ? 1.8 : graph.nodes.length > 256 ? 3 : graph.nodes.length > 80 ? 5 : 12;
    if (record.kind === 'cube' && graph.totalNodes > 1)
      radius = Math.min(radius, 2 * 225 * Math.sin(Math.PI / graph.totalNodes) / 3);
    if (record.kind === 'cyclic' && graph.totalNodes > 1)
      radius = Math.min(radius, 2 * 220 * Math.sin(Math.PI / graph.totalNodes) / 3);
    if (record.kind === 'cyclic_product') {
      const {p, q} = graph.counts;
      radius = Math.min(radius, p > 1 ? 665 / (p - 1) / 8 : Infinity,
        q > 1 ? 400 / (q - 1) / 8 : Infinity);
    }
    return radius;
  }
  function productRoute(graph, edge, radius, suppliedPositions) {
    const positions = suppliedPositions || new Map(graph.nodes.map(node => [node.id, node]));
    const a = positions.get(edge.source), b = positions.get(edge.target), {p, q} = graph.counts;
    if (!a || !b) throw new Error('Routed edge endpoint is absent from the drawing');
    const dxGap = p > 1 ? 665 / (p - 1) : 80, dyGap = q > 1 ? 400 / (q - 1) : 80;
    if (a.id === b.id) {
      const sign = edge.label === 'p' ? 1 : -1;
      const extent = radius + Math.min(18, dxGap / 4, dyGap / 4);
      return [{x: a.x + sign * radius, y: a.y}, {x: a.x + sign * extent, y: a.y},
        {x: a.x + sign * extent, y: a.y - sign * extent},
        {x: a.x, y: a.y - sign * extent}, {x: a.x, y: a.y - sign * radius}];
    }
    const wrapsP = edge.label === 'p' && Math.floor(edge.source / q) === p - 1;
    const wrapsQ = edge.label === 'q' && edge.source % q === q - 1;
    if (wrapsP) {
      const lane = a.y - Math.min(28, dyGap / 2);
      return [{x: a.x, y: a.y - radius}, {x: a.x, y: lane},
        {x: b.x, y: lane}, {x: b.x, y: b.y - radius}];
    }
    if (wrapsQ) {
      const lane = a.x + Math.min(28, dxGap / 2);
      return [{x: a.x + radius, y: a.y}, {x: lane, y: a.y},
        {x: lane, y: b.y}, {x: b.x + radius, y: b.y}];
    }
    const dx = b.x - a.x, dy = b.y - a.y, distance = Math.hypot(dx, dy);
    return [{x: a.x + dx * radius / distance, y: a.y + dy * radius / distance},
      {x: b.x - dx * radius / distance, y: b.y - dy * radius / distance}];
  }
  function edgeSvg(edge, nodes, radius, large, index, productGraph) {
    const a = nodes.get(edge.source), b = nodes.get(edge.target);
    if (!a || !b) return '';
    const arrow = edge.directed ? ' marker-end="url(#arrow)"' : '';
    const title = '<title>' + esc(edge.source + ' —' + edge.label + '→ ' + edge.target) + '</title>';
    const stroke = edge.label === 'q' ? '#d38727' : '#72868b';
    const attr = ' data-edge-source="' + edge.source + '" data-edge-target="' + edge.target + '" fill="none" stroke="' + stroke + '" stroke-width="' + (large ? 0.5 : 1.3) + '" opacity="' + (large ? 0.24 : 0.65) + '"' + arrow;
    if (productGraph) {
      const points = productRoute(productGraph, edge, radius, nodes);
      return '<polyline' + attr + ' points="' + points.map(point => point.x + ',' + point.y).join(' ') + '">' + title + '</polyline>';
    }
    if (a.id === b.id) {
      const extent = radius + 14 + (index % 3) * 8;
      const top = Math.max(8, a.y - extent * 3);
      return '<path' + attr + ' d="M ' + (a.x - radius / 2) + ' ' + (a.y - radius) + ' C ' + (a.x - extent * 2) + ' ' + top + ' ' + (a.x + extent * 2) + ' ' + top + ' ' + (a.x + radius / 2) + ' ' + (a.y - radius) + '">' + title + '</path>';
    }
    const dx = b.x - a.x, dy = b.y - a.y, distance = Math.hypot(dx, dy) || 1;
    const x1 = a.x + dx * radius / distance, y1 = a.y + dy * radius / distance;
    const x2 = b.x - dx * radius / distance, y2 = b.y - dy * radius / distance;
    if (edge.directed && !large) {
      const bend = edge.label === 'q' ? 11 : 7;
      const cx = (x1 + x2) / 2 - dy * bend / distance, cy = (y1 + y2) / 2 + dx * bend / distance;
      return '<path' + attr + ' d="M ' + x1 + ' ' + y1 + ' Q ' + cx + ' ' + cy + ' ' + x2 + ' ' + y2 + '">' + title + '</path>';
    }
    return '<line' + attr + ' x1="' + x1 + '" y1="' + y1 + '" x2="' + x2 + '" y2="' + y2 + '">' + title + '</line>';
  }
  function graphSvg(graph, record) {
    if (record.kind === 'rect_shell') {
      const c = graph.counts, size = Math.min(700 / c.width, 450 / c.height), ox = (800 - size * c.width) / 2;
      const oy = (550 - size * c.height) / 2;
      let result = svgStart('Exact unit cells of the selected rectangular grid');
      for (const cell of graph.cells) {
        const oldW = Math.max(0, c.width - record.parameters.width[0]);
        const oldH = Math.max(0, c.height - record.parameters.height[0]);
        const shell = cell.x >= oldW || cell.y >= oldH;
        result += '<rect data-cell="' + cell.id + '" x="' + (ox + cell.x * size) + '" y="' + (oy + (c.height - 1 - cell.y) * size) + '" width="' + size + '" height="' + size + '" fill="' + (shell ? '#e7ad4c' : '#b9d7d5') + '" stroke="#fff" stroke-width="1.2"><title>Cell (' + cell.x + ',' + cell.y + ')</title></rect>';
      }
      return result + '<text x="400" y="530" text-anchor="middle" fill="#56656b" font-size="15">' + c.width + ' × ' + c.height + ' unit cells · amber: latest shell</text></svg>';
    }
    const large = graph.nodes.length > 256, radius = glyphRadius(graph, record);
    const positions = new Map(graph.nodes.map(node => [node.id, node]));
    let result = svgStart('Concrete instance: ' + record.id);
    graph.edges.forEach((edge, i) => { result += edgeSvg(edge, positions, radius, large, i, record.kind === 'cyclic_product' ? graph : null); });
    for (const node of graph.nodes) {
      result += '<g data-instance-node="' + node.id + '"><title>' + esc(node.id + ': ' + node.label) + '</title><circle cx="' + node.x + '" cy="' + node.y + '" r="' + radius + '" fill="#126b72" stroke="#fff" stroke-width="' + (large ? 0.3 : 1.1) + '"/>';
      if (graph.nodes.length <= 48) result += '<text x="' + node.x + '" y="' + (node.y + radius + 16) + '" text-anchor="middle" font-size="' + (node.label.length > 8 ? 9 : 12) + '" fill="#253a43">' + esc(node.label) + '</text>';
      result += '</g>';
    }
    return result + '</svg>';
  }
  function affineText(pair) {
    const [a, b] = pair;
    if (a === 0) return String(b);
    return (a === 1 ? 'n' : a + 'n') + (b ? (b > 0 ? ' + ' : ' − ') + Math.abs(b) : '');
  }
  function finiteTemplate(record) {
    const p = record.parameters;
    const header = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 230" role="img" aria-label="Finite symbolic rule, not a sampled proof"><defs><pattern id="repeat" width="10" height="10" patternUnits="userSpaceOnUse"><path d="M0 10L10 0" stroke="#c4dada" stroke-width="2"/></pattern></defs>';
    const text = (x, y, label, size = 15) => '<text x="' + x + '" y="' + y + '" text-anchor="middle" font-size="' + size + '" fill="#263d45">' + esc(label) + '</text>';
    if (record.kind === 'rect_shell') {
      const dw = p.width[0] === 0 ? 0 : 30, dh = p.height[0] === 0 ? 0 : 30;
      return header +
        '<rect id="template-old-grid" x="70" y="70" width="240" height="120" fill="url(#repeat)" stroke="#126b72"/><rect id="template-right-strip" x="310" y="70" width="' + dw + '" height="120" fill="#f0ce91" stroke="#b17a24"/><rect id="template-top-strip" x="70" y="' + (70 - dh) + '" width="' + (240 + dw) + '" height="' + dh + '" fill="#f0ce91" stroke="#b17a24"/><rect x="85" y="105" width="210" height="49" fill="#ffffff" fill-opacity=".94"/>' +
        text(190, 123, 'integer cell indices', 12) + text(190, 143, '0≤x<w(n), 0≤y<h(n)', 12) + text(190, 215, 'w(n) = ' + affineText(p.width)) +
        text(220, 24, 'h(n) = ' + affineText(p.height) + ' · successor = old grid ⊔ shell', 13) +
        text(325, 110, dw ? 'Δw' : 'Δw=0', 12) + text(185, 57, dh ? 'Δh' : 'Δh=0', 12) + '</svg>';
    }
    if (record.kind === 'cyclic') return header +
      '<rect x="45" y="58" width="350" height="105" rx="8" fill="#d5e7e5" stroke="#126b72"/>' +
      text(220, 30, 'm(n) = ' + affineText(p.modulus)) + text(220, 86, 'vertex index i: 0 ≤ i < m(n)', 15) +
      text(220, 120, 'successor(i) = (i+1) mod m(n)', 16) + text(220, 147, 'the target may equal the source', 12) +
      text(220, 188, 'm=1: one loop · m=2: opposite directed arcs', 12) +
      text(220, 211, 'successor growth replaces the wrap interface', 12) + '</svg>';
    if (record.kind === 'cyclic_product') return header +
      '<rect x="90" y="62" width="255" height="115" fill="url(#repeat)" stroke="#126b72"/>' +
      text(218, 110, '(i,j) ↦ (i+1 mod p,j)', 14) + text(218, 140, '(i,j) ↦ (i,j+1 mod q)', 14) +
      text(220, 28, 'p(n) = ' + affineText(p.p) + ' · q(n) = ' + affineText(p.q)) +
      text(220, 209, 'two labeled wrap interfaces; p×q distinct pairs', 13) + '</svg>';
    if (record.kind === 'cube') return header +
      '<rect x="35" y="65" width="150" height="110" rx="8" fill="#d5e7e5" stroke="#126b72"/><rect x="255" y="65" width="150" height="110" rx="8" fill="#d5e7e5" stroke="#126b72"/><path d="M185 85H255M185 120H255M185 155H255" stroke="#d38727" stroke-width="2"/>' +
      text(110, 115, 'Qd × {0}') + text(330, 115, 'Qd × {1}') + text(220, 30, 'd(n) = ' + affineText(p.dimension)) +
      text(220, 200, 'Qd+1 = two copies + coordinate matching', 13) +
      text(220, 220, 'n → n+1: repeat ' + p.dimension[0] + ' times' + (p.dimension[0] === 0 ? ' (identity)' : ''), 12) + '</svg>';
    return header +
      '<rect x="60" y="60" width="320" height="120" rx="8" fill="#d5e7e5" stroke="#126b72"/>' +
      text(220, 96, 'words with e copies of E and r copies of N', 13) +
      text(220, 130, 'u EN v  ↔  u NE v', 20) + text(220, 158, 'one adjacent swap = one graph edge', 13) +
      text(220, 28, 'e(n) = ' + affineText(p.east) + ' · r(n) = ' + affineText(p.north)) +
      text(220, 209, 'vertex identity is the entire word', 13) + '</svg>';
  }
  function countCards(counts) {
    return Object.entries(counts).map(([key, value]) => '<div class="count"><b>' + value.toLocaleString('en-US') + '</b><span>' + esc(key.replaceAll('_', ' ')) + '</span></div>').join('');
  }
  function shortLabel(label, limit) { return label.length > limit ? label.slice(0, limit - 1) + '…' : label; }
  function hierarchySvg(h, s) {
    const level = h.levels[s.level], count = s.scope.length;
    if (h.kind === 'group' || h.kind === 'ring') {
      const op = level.ops.mul, shown = s.scope, cell = Math.min(34, 335 / Math.max(1, shown.length));
      const x = (800 - cell * shown.length) / 2, y = 170;
      let result = svgStart('Global quotient operation with selected fiber inputs');
      shown.forEach((node, i) => {
        const cx = 400 + (i - (shown.length - 1) / 2) * Math.min(80, 680 / shown.length);
        const chipWidth = Math.min(62, 650 / shown.length), fontSize = chipWidth < 30 ? 8 : 16;
        result += '<g data-zoom-node="' + node + '" tabindex="0" role="button" aria-label="Expand quotient index ' + node + '"><rect x="' + (cx - chipWidth / 2) + '" y="28" width="' + chipWidth + '" height="63" rx="5" fill="#d5e7e5" stroke="#126b72"/><text x="' + cx + '" y="52" text-anchor="middle" font-size="' + fontSize + '" fill="#263d45">#' + node + '</text>' + (chipWidth > 30 ? '<text x="' + cx + '" y="74" text-anchor="middle" font-size="11" fill="#52656c">' + level.members[node].length + ' source</text>' : '') + '<title>' + esc(level.labels[node]) + '; original indices {' + level.members[node].join(', ') + '}</title></g>';
      });
      result += '<text x="400" y="128" text-anchor="middle" font-size="14" fill="#52656c">Multiplication · exact quotient indices · amber results leave the selected subset</text>';
      shown.forEach((a, r) => {
        result += '<text x="' + (x - 10) + '" y="' + (y + (r + 0.66) * cell) + '" text-anchor="end" font-size="11" fill="#52656c">' + a + '</text>';
        shown.forEach((b, c) => {
          const out = op.table[a * level.size + b], outside = !shown.includes(out);
          result += '<rect data-operation-cell="' + a + ',' + b + ',' + out + '" x="' + (x + c * cell) + '" y="' + (y + r * cell) + '" width="' + cell + '" height="' + cell + '" fill="' + (outside ? '#f1d39d' : COLORS[out % COLORS.length]) + '" opacity="' + (outside ? '1' : '.18') + '" stroke="#fff"/><title>' + a + ' · ' + b + ' = ' + out + (outside ? ' (outside selected subset)' : '') + '</title>';
          if (shown.length <= 25) result += '<text x="' + (x + (c + .5) * cell) + '" y="' + (y + (r + .66) * cell) + '" text-anchor="middle" font-size="' + Math.min(13, cell * .4) + '" fill="#263d45">' + out + '</text>';
        });
      });
      shown.forEach((node, i) => { result += '<text x="' + (x + (i + .5) * cell) + '" y="' + (y - 8) + '" text-anchor="middle" font-size="11" fill="#52656c">' + node + '</text>'; });
      return result + '</svg>';
    }
    const nodes = s.scope.map((node, i) => {
      let x = 400, y = 280;
      if (count > 1) {
        const angle = -Math.PI / 2 + 2 * Math.PI * i / count;
        x += 270 * Math.cos(angle); y += 190 * Math.sin(angle);
      }
      return {id: node, x, y, label: level.labels[node]};
    });
    const positions = new Map(nodes.map(node => [node.id, node]));
    const radius = count > 20 ? 14 : 28;
    let result = svgStart('Exact selected quotient vertices and relation edges');
    s.edges.forEach(([a, label, b], i) => { result += edgeSvg({source: a, target: b, label, directed: true}, positions, radius, false, i); });
    s.boundary_edges.forEach(([a, label, b], i) => {
      const selected = positions.get(a) || positions.get(b), outgoing = positions.has(a);
      const ex = selected.x > 400 ? Math.min(775, selected.x + 70) : Math.max(25, selected.x - 70);
      const ey = selected.y + (i % 3 - 1) * 22;
      result += '<path d="M' + selected.x + ' ' + selected.y + ' L' + ex + ' ' + ey + '" fill="none" stroke="#b77a23" stroke-dasharray="4 3"' + (outgoing && h.kind === 'lts' ? ' marker-end="url(#arrow)"' : '') + '><title>Boundary: ' + a + ' —' + esc(label) + '→ ' + b + '</title></path>';
    });
    for (const node of nodes) {
      const observationList = h.kind === 'lts' ? (level.observations[node.id] || []) : [];
      const observations = observationList.join(', ');
      result += '<g data-zoom-node="' + node.id + '" tabindex="0" role="button" aria-label="Expand quotient index ' + node.id + '"><circle cx="' + node.x + '" cy="' + node.y + '" r="' + radius + '" fill="' + (observationList.includes('bad') ? '#f4c9bf' : '#d5e7e5') + '" stroke="#126b72" stroke-width="2"/>';
      if (h.kind === 'lts' && level.initial.includes(node.id)) result += '<circle cx="' + node.x + '" cy="' + node.y + '" r="' + (radius + 5) + '" fill="none" stroke="#126b72" stroke-width="1"/>';
      result += '<text x="' + node.x + '" y="' + (node.y + 5) + '" text-anchor="middle" font-size="' + (count > 20 ? 11 : 15) + '" fill="#263d45">#' + node.id + '</text><text x="' + node.x + '" y="' + (node.y + radius + 20) + '" text-anchor="middle" font-size="11" fill="#52656c">' + level.members[node.id].length + ' original</text><title>' + esc(node.label) + '; original indices {' + level.members[node.id].join(', ') + '}' + (observations ? '; observations ' + esc(observations) : '') + '</title></g>';
    }
    return result + '</svg>';
  }
  function lawTable(h, s) {
    const ledger = h.ledger[s.level], original = h.ledger[0];
    if (!ledger || !ledger.laws) return '<p>No law ledger supplied.</p>';
    return '<table><thead><tr><th>Law of the whole level</th><th>Original</th><th>Current</th><th>Evidence</th></tr></thead><tbody>' +
      Object.entries(ledger.laws).map(([name, law]) => {
        const source = original && original.laws[name];
        return '<tr><td>' + esc(lawNames[name] || name) + '</td><td>' + (source ? (source.holds ? 'true' : 'false · witness ' + esc(JSON.stringify(source.witness))) : '—') + '</td><td><span class="truth ' + (law.holds ? 'yes' : 'no') + '">' + law.holds + '</span></td><td>' + (law.holds ? 'exhaustive check · E' : 'witness ' + esc(JSON.stringify(law.witness)) + ' · E') + '</td></tr>';
      }).join('') + '</tbody></table><p class="fine-print">The truth values apply to the entire quotient at this level. They do not assert laws of the selected subset. External verification has tier E; the minimum native tier of each law is not classified here. Exact membership of original indices has tier A.</p>';
  }
  function refinementHtml(refinement) {
    if (!refinement) return '';
    const trace = refinement.trace || {};
    const states = trace.states || [], actions = trace.actions || [];
    const traceText = states.length ? states.map((state, i) => String(state) + (i < actions.length ? ' —' + actions[i] + '→ ' : '')).join('') : JSON.stringify(trace);
    const lifted = JSON.stringify(refinement.prefixes[refinement.prefixes.length - 1]);
    const targetEndpoints = JSON.stringify(refinement.concrete_endpoints || []);
    return '<h3>Counterexample-guided refinement</h3><p>The coarse existential quotient admits the trace <code>' + esc(traceText) + '</code>. Its concrete lifts end at <code data-lifted-endpoints="' + esc(lifted) + '">' + esc(lifted) + '</code>. Intersecting with the target set gives <code data-target-endpoints="' + esc(targetEndpoints) + '">' + esc(targetEndpoints) + '</code>.</p><p>Split coarse index <b>' + esc(refinement.split_block) + '</b> by original indices <code>' + esc(JSON.stringify(refinement.split_subset)) + '</code>. Target set: <code>' + esc(JSON.stringify(refinement.targets)) + '</code>.</p><dl class="compact"><dt>Coarse target reachable</dt><dd>' + esc(refinement.coarse_reachable) + '</dd><dt>Fine target reachable</dt><dd>' + esc(refinement.fine_reachable) + '</dd><dt>Refined target reachable</dt><dd>' + esc(refinement.refined_reachable) + '</dd></dl><p class="fine-print">A coarse target claim can be spurious even when its action word lifts. The checked refinement separates target membership. The main hierarchy navigation follows its own certified maps.</p>';
  }
  function factorHtml(hierarchy, selected) {
    const product = hierarchy.factorization;
    if (!product) return '';
    const button = (factor, value) => '<button data-factor-index="' + factor + '" data-factor-value="' + value + '" aria-label="Expand factor ' + factor + ' coordinate ' + value + '" style="padding:3px 7px;font-size:11px">' + value + '</button>';
    let html = '<h3>Direct-product coordinates</h3><p>The joint coordinate tuple identifies exactly one original index. Each coordinate projection is separate from the hierarchy chain. Click a coordinate to inspect its exact original preimage.</p>';
    if (product.factors.length === 2) {
      const inverse = new Map(product.map.map((tuple, source) => [tuple.join(','), source]));
      html += '<div style="overflow:auto"><table><thead><tr><th>F0 \\ F1</th>' + range(product.factors[1].size).map(value => '<th>' + button(1, value) + '</th>').join('') + '</tr></thead><tbody>';
      for (let a = 0; a < product.factors[0].size; a++) html += '<tr><th>' + button(0, a) + '</th>' + range(product.factors[1].size).map(b => '<td data-factor-cell="' + a + ',' + b + '">' + inverse.get(a + ',' + b) + '</td>').join('') + '</tr>';
      html += '</tbody></table></div><p class="fine-print">Grid entries are original indices; row and column headings are factor coordinates.</p>';
    } else {
      product.factors.forEach((factor, i) => { html += '<p>F' + i + ' (' + factor.size + ' coordinates): ' + range(factor.size).map(value => button(i, value)).join(' ') + '</p>'; });
    }
    if (product.hierarchy_ids) html += '<p>' + product.hierarchy_ids.map((id, i) => '<button data-factor-hierarchy="' + esc(id) + '" style="margin:3px;font-size:11px">Explore F' + i + ' tower</button>').join(' ') + '</p>';
    if (!selected) return html + '<p class="fine-print">No factor coordinate selected.</p>';
    html += '<h3>F' + selected.factor + ' coordinate ' + selected.value + ' · exact fine fiber</h3><p>Original indices <code>{' + selected.scope.join(', ') + '}</code>. This subset is not asserted to be a subalgebra.</p><table><thead><tr><th>Original index / label</th><th>Joint tuple</th></tr></thead><tbody>';
    for (const row of selected.coordinates) html += '<tr data-factor-source="' + row.source + '"><td>#' + row.source + ' · ' + esc(hierarchy.levels[0].labels[row.source]) + '</td><td>(' + row.coordinates.join(', ') + ')</td></tr>';
    html += '</tbody></table><details open><summary>Exact operations on this fiber’s inputs</summary><pre>' + esc(JSON.stringify(selected.operations, null, 2)) + '</pre></details>';
    return html;
  }
  function warrantLayout(hierarchy, step, focus) {
    if (!Number.isInteger(step) || step < 0 || step >= hierarchy.steps.length)
      throw new Error('Warrant step is outside the certified hierarchy');
    const map = hierarchy.steps[step].map, count = hierarchy.levels[step + 1].size;
    if (!Array.isArray(focus) || focus.length !== 2 || focus.some(x => !Number.isInteger(x) || x < 0 || x >= map.length))
      throw new Error('Warrant focus must be a pair of source-level indices');
    const members = range(count).map(fiber => map.flatMap((image, source) => image === fiber ? [source] : []));
    const columns = Math.min(3, count), rectangleWidth = (760 - 14 * (columns - 1)) / columns;
    const pointColumns = Math.max(1, Math.min(6, Math.floor((rectangleWidth - 40) / 34)));
    const rectangleHeight = 62 + 34 * Math.ceil(Math.max(...members.map(xs => xs.length)) / pointColumns);
    const rectangles = range(count).map(fiber => ({fiber,
      x: 20 + (fiber % columns) * (rectangleWidth + 14),
      y: 20 + Math.floor(fiber / columns) * (rectangleHeight + 14),
      width: rectangleWidth, height: rectangleHeight}));
    const points = [];
    for (const rectangle of rectangles) {
      const xs = members[rectangle.fiber], localColumns = Math.min(pointColumns, xs.length);
      xs.forEach((source, j) => points.push({source, fiber: rectangle.fiber,
        x: rectangle.x + (localColumns === 1 ? rectangle.width / 2 :
          26 + (j % localColumns) * (rectangle.width - 52) / (localColumns - 1)),
        y: rectangle.y + 45 + Math.floor(j / pointColumns) * 34}));
    }
    points.sort((a, b) => a.source - b.source);
    return {width: 800, height: 26 + Math.ceil(count / columns) * (rectangleHeight + 14),
      source_level: step, rectangles, points, focus: focus.slice()};
  }
  function warrantSvg(hierarchy, record) {
    const layout = warrantLayout(hierarchy, record.step, record.focus);
    let svg = '<svg data-warrant-diagram="' + esc(record.id) + '" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 ' + layout.height + '" role="img" aria-label="Source-level points in their exact quotient fibers">';
    for (const r of layout.rectangles) svg += '<rect data-cue-fiber="' + r.fiber + '" x="' + r.x + '" y="' + r.y + '" width="' + r.width + '" height="' + r.height + '" rx="5" fill="#f2f7f5" stroke="#a9c7c3"/><text x="' + (r.x + 12) + '" y="' + (r.y + 19) + '" font-size="11" fill="#52656c">quotient index ' + r.fiber + '</text>';
    for (const point of layout.points) {
      svg += '<g data-cue-source="' + point.source + '" data-cue-membership="' + point.fiber + '"><circle cx="' + point.x + '" cy="' + point.y + '" r="4" fill="#263d45"/><text x="' + point.x + '" y="' + (point.y + 26) + '" text-anchor="middle" font-size="10" fill="#52656c">' + point.source + '</text>';
      layout.focus.forEach((source, i) => {
        if (source === point.source) svg += '<circle cx="' + point.x + '" cy="' + point.y + '" r="' + (9 + 5 * i) + '" fill="none" stroke="' + (i ? '#d38727' : '#126b72') + '" stroke-width="2"/>';
      });
      svg += '<title>Source level M' + record.step + ' index ' + point.source + '; quotient image ' + point.fiber + '; original preimage {' + hierarchy.levels[record.step].members[point.source].join(', ') + '}</title></g>';
    }
    return svg + '</svg>';
  }
  function warrantHtml(warrants, hierarchies) {
    if (!warrants || !warrants.length) return '<p>No cue-comparison certificates in this bundle.</p>';
    return '<p>Each distinct source index is one distinct point, strictly within its exact quotient-fiber rectangle. Teal and amber rings select the two focus indices; equal indices use the same point. These geometric cues depend only on the certified map and the selected indices.</p><p>Each classification is computed over the stated finite family of ordered pairs. A Universal cue is true for every pair in that family; it does not imply the task answer unless its semantic bridge is true.</p>' + warrants.map(record => {
      const claim = record.claimed;
      const hierarchy = find(hierarchies, record.hierarchy, 'warrant hierarchy');
      return '<h3>' + esc(record.id) + ' · ' + esc(record.task) + '</h3><p>Source level M' + record.step + ' of ' + esc(record.hierarchy) + ' · focus (' + record.focus.join(', ') + ') · ' + claim.case_count + ' ordered pairs.</p><div class="template">' + warrantSvg(hierarchy, record) + '</div><table><thead><tr><th>Cue</th><th>Class</th><th>Semantic bridge</th></tr></thead><tbody>' + claim.cue_names.map((cue, i) => '<tr><td>' + esc(cue) + '</td><td>' + esc(claim.classes[i]) + '</td><td>' + claim.semantic_bridge[i] + '</td></tr>').join('') + '</tbody></table>';
    }).join('');
  }
  function mount(document, bundle) {
    const el = id => document.getElementById(id);
    let actions = [], current = state(bundle, actions), full = false, factorSelection = null;
    el('schematic-select').innerHTML = bundle.schematics.map(item => '<option value="' + esc(item.id) + '">' + esc(item.id) + '</option>').join('');
    el('hierarchy-select').innerHTML = bundle.hierarchies.map(item => '<option value="' + esc(item.id) + '">' + esc(item.id) + '</option>').join('');
    el('bundle-summary').textContent = bundle.schematics.length + ' schematics · ' + bundle.hierarchies.length + ' hierarchies · exact finite certificates';
    el('deception-list').innerHTML = (bundle.deceptions || []).map(item => '<details><summary>' + esc(item.id) + ' · rejected control</summary><pre>' + esc(JSON.stringify(item, null, 2)) + '</pre></details>').join('') || '<p>No deception controls in this bundle.</p>';
    el('warrant-list').innerHTML = warrantHtml(bundle.warrants, bundle.hierarchies);
    function render() {
      const isSchematic = current.mode === 'schematic';
      el('schematic-controls').hidden = !isSchematic;
      el('hierarchy-controls').hidden = isSchematic;
      el('schematic-panel').hidden = !isSchematic;
      el('hierarchy-panel').hidden = isSchematic;
      el('law-panel').hidden = isSchematic;
      el('full-control').hidden = !isSchematic;
      el('mode-schematic').setAttribute('aria-selected', String(isSchematic));
      el('mode-hierarchy').setAttribute('aria-selected', String(!isSchematic));
      el('app-error').textContent = '';
      if (isSchematic) {
        const item = find(bundle.schematics, current.id, 'schematic');
        el('schematic-select').value = item.id;
        el('n-slider').value = String(current.n);
        el('n-slider').min = String(Math.max(1, item.n0));
        el('n-value').textContent = String(current.n);
        el('n-prev').disabled = current.n <= Math.max(1, item.n0);
        el('n-next').disabled = current.n >= 12;
        el('schematic-kind').textContent = titles[item.kind] || item.kind;
        el('schematic-diagram').innerHTML = finiteTemplate(item);
        el('formula').textContent = Object.entries(item.parameters).map(([name, value]) => name + '(n) = ' + affineText(value)).join(' · ');
        el('certificate-details').textContent = JSON.stringify(item.certificate || {}, null, 2);
        const preview = (item.preview || []).find(row => row.n === current.n);
        const matches = preview && Object.keys(current.counts).every(key => preview.counts[key] === current.counts[key]);
        el('preview-agreement').textContent = preview ? (matches ? 'Exact decoded counts agree with the checked preview.' : 'Mismatch: decoded counts differ from the supplied preview.') : 'No supplied preview for this selected n.';
        el('preview-agreement').className = 'notice ' + (matches ? 'success' : 'warning');
        el('render-title').textContent = 'Concrete instance · n = ' + current.n;
        el('render-subtitle').textContent = 'The finite rule is checked for all n ≥ ' + item.n0 + '; this drawing is one decoded instance.';
        const graph = instantiate(item, current.n, full ? FULL_LIMITS : DEFAULT_LIMITS);
        el('diagram').innerHTML = graphSvg(graph, item);
        el('counts').innerHTML = countCards(current.counts);
        const tally = item.kind === 'rect_shell' ? graph.cells.length + ' of ' + current.counts.cells + ' cells' :
          graph.nodes.length.toLocaleString('en-US') + ' of ' + graph.totalNodes.toLocaleString('en-US') + ' vertices; ' + graph.edges.length.toLocaleString('en-US') + ' of ' + graph.totalEdges.toLocaleString('en-US') + ' edges/arcs';
        el('render-note').innerHTML = '<b>' + (graph.truncated ? 'PARTIAL DRAWING. ' : 'Complete instance drawing. ') + '</b>' + tally + '. ' +
          (graph.truncated ? 'Rendering is capped at ' + (full ? FULL_LIMITS.maxNodes : DEFAULT_LIMITS.maxNodes) + ' vertices/cells and ' + (full ? FULL_LIMITS.maxEdges : DEFAULT_LIMITS.maxEdges) + ' edges. Exact totals above are unchanged. ' : '') +
          (graph.nodes.length > 256 ? 'Dense display: labels are suppressed and some vertex glyphs are subpixel. ' : '') +
          (item.kind === 'rect_shell' ? 'Cells are the declared unit squares.' : 'Vertex dots denote graph vertices. A projected edge crossing without a dot is not an incidence; no planarity claim is made. Hover a vertex or edge for exact identity.');
      } else {
        const h = find(bundle.hierarchies, current.id, 'hierarchy'), level = h.levels[current.level];
        el('hierarchy-select').value = h.id;
        el('zoom-out').disabled = current.path.length === 0;
        el('level-strip').innerHTML = h.levels.map((record, i) => '<span class="level ' + (i === current.level ? 'active' : '') + '">M' + i + '<b>' + record.size + '</b></span>').join('<span class="level-arrow">→</span>');
        el('fiber-summary').textContent = current.path.length ?
          'Exact fiber subset at level ' + current.level + ': ' + current.scope.length + ' quotient indices, ' + current.source_members.length + ' original indices.' :
          'Whole coarsest quotient: ' + level.size + ' indices, ' + h.levels[0].size + ' original indices.';
        el('fiber-members').innerHTML = current.scope.map(i => '<details><summary>#' + i + ' · ' + esc(shortLabel(level.labels[i], 70)) + ' · ' + level.members[i].length + ' original</summary><code>{' + level.members[i].join(', ') + '}</code></details>').join('');
        const base = h.ledger[0] && h.ledger[0].laws, laws = h.ledger[current.level] && h.ledger[current.level].laws;
        const changed = base && laws ? Object.keys(laws).filter(name => base[name] && laws[name].holds !== base[name].holds) : [];
        el('hidden-distinctions').innerHTML = changed.length ? '<h3>Truth changed by quotienting</h3><ul>' + changed.map(name => '<li>' + esc(lawNames[name] || name) + ': original <b>' + base[name].holds + '</b>' + (!base[name].holds ? ' with witness <code>' + esc(JSON.stringify(base[name].witness)) + '</code>' : '') + ', current <b>' + laws[name].holds + '</b>. This coarse truth cannot determine the original truth.</li>').join('') + '</ul>' : '<p>No truth value in this finite ledger differs from the original at this level. ' + (level.members.some(xs => xs.length > 1) ? 'The map still identifies distinct original indices.' : 'Each displayed index has exactly one original preimage.') + '</p>';
        const outsideOps = Object.values(current.operations).reduce((sum, rows) => sum + rows.filter(row => !current.scope.includes(row[row.length - 1])).length, 0);
        el('boundary-panel').innerHTML = '<h3>Scope and boundary</h3><p>' + (h.kind === 'group' || h.kind === 'ring' ? outsideOps + ' displayed operation results lie outside the selected subset. A quotient fiber is not asserted to be a subalgebra.' : current.boundary_edges.length + ' relation edges cross the selected subset boundary. All self-loops remain explicit.') + '</p>' +
          (current.boundary_edges.length ? '<details><summary>Exact crossing edges</summary><pre>' + esc(current.boundary_edges.map(([s, label, t]) => s + ' —' + label + '→ ' + t).join('\n')) + '</pre></details>' : '') +
          (Object.keys(current.operations).length ? '<details><summary>All operations on selected inputs</summary><pre>' + esc(JSON.stringify(current.operations, null, 2)) + '</pre></details>' : '');
        el('refinement-panel').innerHTML = refinementHtml(h.refinement);
        el('factor-panel').innerHTML = factorHtml(h, factorSelection && factorSelection.id === h.id ?
          factorState(h, factorSelection.factor, factorSelection.value) : null);
        el('law-ledger').innerHTML = lawTable(h, current);
        el('render-title').textContent = 'Level M' + current.level + ' · ' + (current.path.length ? 'selected quotient fiber' : 'whole quotient');
        el('render-subtitle').textContent = current.level ? 'Click an index to expand its exact preimage under the next finer certified map.' : 'Original indices reached. No finer map is claimed.';
        el('diagram').innerHTML = hierarchySvg(h, current);
        el('counts').innerHTML = countCards({level_size: level.size, visible_indices: current.scope.length, original_indices: current.source_members.length,
          ...(h.kind === 'group' || h.kind === 'ring' ? {multiplication_cells: current.scope.length ** 2} :
            {internal_edges: current.edges.length, boundary_edges: current.boundary_edges.length})});
        el('render-note').innerHTML = '<b>Exact membership; global law ledger.</b> ' +
          (h.kind === 'poset' ? 'Arrows run from lower to upper along Hasse covers of the full displayed quotient, restricted to this scope. ' : h.kind === 'lts' ? 'Directed arcs are the exact quotient relation. A loop can represent a cycle in a collapsed fiber. Double circles mark initial states. ' : 'Table outputs are exact quotient indices, including results outside a selected fiber. ') +
          'Projected line crossings are not incidences; drawing positions do not encode order. Dashed stubs identify boundary edges; their full identities are listed at left.';
        el('metrics-details').textContent = JSON.stringify(h.metrics || {}, null, 2);
      }
    }
    function dispatch(action) {
      try {
        const nextActions = actions.concat(action), next = state(bundle, nextActions);
        actions = nextActions; current = next;
        if (action.type === 'hierarchy' || action.type === 'schematic') factorSelection = null;
        render(); return current;
      } catch (error) { el('app-error').textContent = error.message; throw error; }
    }
    el('schematic-select').addEventListener('change', event => dispatch({type: 'schematic', id: event.target.value}));
    el('hierarchy-select').addEventListener('change', event => dispatch({type: 'hierarchy', id: event.target.value}));
    el('mode-schematic').addEventListener('click', () => {
      if (bundle.schematics.length) dispatch({type: 'schematic', id: el('schematic-select').value || bundle.schematics[0].id});
    });
    el('mode-hierarchy').addEventListener('click', () => {
      if (bundle.hierarchies.length) dispatch({type: 'hierarchy', id: el('hierarchy-select').value || bundle.hierarchies[0].id});
    });
    el('n-slider').addEventListener('input', event => dispatch({type: 'n', n: Number(event.target.value)}));
    el('n-prev').addEventListener('click', () => dispatch({type: 'n', n: current.n - 1}));
    el('n-next').addEventListener('click', () => dispatch({type: 'n', n: current.n + 1}));
    el('zoom-out').addEventListener('click', () => dispatch({type: 'out'}));
    el('full-render').addEventListener('change', event => { full = Boolean(event.target.checked); render(); });
    el('factor-panel').addEventListener('click', event => {
      if (current.mode !== 'hierarchy') return;
      const link = event.target.closest && event.target.closest('[data-factor-hierarchy]');
      if (link) { dispatch({type: 'hierarchy', id: link.getAttribute('data-factor-hierarchy')}); return; }
      const target = event.target.closest && event.target.closest('[data-factor-index]');
      if (!target) return;
      const factor = Number(target.getAttribute('data-factor-index')), value = Number(target.getAttribute('data-factor-value'));
      const h = find(bundle.hierarchies, current.id, 'hierarchy');
      factorState(h, factor, value);
      factorSelection = {id: h.id, factor, value}; render();
    });
    function zoomEvent(event) {
      if (current.mode !== 'hierarchy' || current.level === 0) return;
      const target = event.target.closest && event.target.closest('[data-zoom-node]');
      if (target) dispatch({type: 'zoom', node: Number(target.getAttribute('data-zoom-node'))});
    }
    el('diagram').addEventListener('click', zoomEvent);
    el('diagram').addEventListener('keydown', event => {
      if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); zoomEvent(event); }
    });
    render();
    return {dispatch, getState: () => JSON.parse(JSON.stringify(current)),
      getFactorState: () => factorSelection ? factorState(find(bundle.hierarchies, factorSelection.id, 'hierarchy'), factorSelection.factor, factorSelection.value) : null};
  }
  return {state, instantiate, factorState, warrantLayout, glyphRadius, productRoute, mount};
});
