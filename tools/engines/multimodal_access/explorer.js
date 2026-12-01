"use strict";

(() => {
  const projections = {
    full: "Full channels", hue: "Dichromatic hue merger",
    grid: "Coarse grid", both: "Hue merger + coarse grid",
  };
  const focusKeys = new Set(["ArrowDown", "ArrowRight", "ArrowUp", "ArrowLeft", "Home", "End"]);
  const readers = {vis:"Visual", seq:"Sequential", coarse:"Coarse"};
  const noop = {id:"noop", anchor:["20/1", "420/1"]};

  function parseExact(text) {
    let needsFallback = false;
    const result = JSON.parse(text, (_, value, entry) => {
      if (typeof value !== "number" || Number.isSafeInteger(value)) return value;
      if (/^-?\d+$/.test(entry?.source ?? "")) return BigInt(entry.source);
      if (!entry) needsFallback = true;
      return value;
    });
    if (!needsFallback) return result;
    const token = /"(?:[^"\\]|\\[\s\S])*"|-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?/g;
    const strings = [...text.matchAll(token)].filter(match => match[0][0] === '"').map(match => JSON.parse(match[0]));
    let prefix = "\u0000Q88";
    while (strings.some(value => value.startsWith(prefix))) prefix += "_";
    return JSON.parse(text.replace(token, item => {
      return /^-?\d+$/.test(item) && !Number.isSafeInteger(Number(item)) ? JSON.stringify(prefix + item) : item;
    }), (_, value) => typeof value === "string" && value.startsWith(prefix) ? BigInt(value.slice(prefix.length)) : value);
  }

  function stringifyExact(value) {
    if (typeof value === "bigint") return value.toString();
    if (Array.isArray(value)) return "[" + value.map(stringifyExact).join(",") + "]";
    if (value !== null && typeof value === "object") {
      return "{" + Object.entries(value).map(([key, item]) => JSON.stringify(key) + ":" + stringifyExact(item)).join(",") + "}";
    }
    return JSON.stringify(value);
  }

  function gcd(a, b) {
    a = a < 0n ? -a : a;
    while (b !== 0n) [a, b] = [b, a % b];
    return a;
  }

  class Rational {
    constructor(n, d) {
      if (d === 0n) throw new RangeError("Zero denominator.");
      if (d < 0n) [n, d] = [-n, -d];
      const factor = gcd(n, d);
      this.n = n / factor;
      this.d = d / factor;
    }
  }

  function rational(value) {
    if (value instanceof Rational) return value;
    if (typeof value === "bigint" || Number.isSafeInteger(value)) return new Rational(BigInt(value), 1n);
    if (typeof value === "string" && /^-?\d+\/[1-9]\d*$/.test(value)) {
      const [n, d] = value.split("/").map(BigInt);
      return new Rational(n, d);
    }
    throw new TypeError("Expected an exact rational coordinate.");
  }

  function addRational(l, r) {
    const a = rational(l), b = rational(r);
    return new Rational(a.n * b.d + b.n * a.d, a.d * b.d);
  }

  function subtract(l, r) {
    const a = rational(l), b = rational(r);
    return new Rational(a.n * b.d - b.n * a.d, a.d * b.d);
  }

  function multiply(l, r) {
    const a = rational(l), b = rational(r);
    return new Rational(a.n * b.n, a.d * b.d);
  }

  function divide(l, r) {
    const a = rational(l), b = rational(r);
    return new Rational(a.n * b.d, a.d * b.n);
  }

  function compare(l, r) {
    const difference = subtract(l, r).n;
    return difference === 0n ? 0 : difference < 0n ? -1 : 1;
  }

  function floor(value) {
    const {n, d} = rational(value);
    return n < 0n ? (n - d + 1n) / d : n / d;
  }

  function rationalText(value, divisor = 1) {
    const {n, d} = divide(value, divisor);
    return n + "/" + d;
  }

  function numeric(value) {
    return value instanceof Rational || typeof value === "bigint" || Number.isSafeInteger(value);
  }

  function equals(l, r) {
    if (numeric(l) && numeric(r)) return compare(l, r) === 0;
    if (Array.isArray(l) && Array.isArray(r)) {
      return l.length === r.length && l.every((value, index) => equals(value, r[index]));
    }
    return l === r;
  }

  function expression(expr, vars = {}) {
    if (!Array.isArray(expr)) return expr;
    const [op, ...args] = expr;
    const at = index => expression(args[index], vars);
    if (op === "var") return vars[args[0]];
    if (op === "rat") return divide(args[0], args[1]);
    if (op === "if") return at(0) ? at(1) : at(2);
    if (op === "and") return args.every((_, index) => at(index));
    if (op === "or") return args.some((_, index) => at(index));
    const values = args.map((_, index) => at(index));
    const [a, b] = values;
    switch (op) {
      case "not": return !a;
      case "list": return values;
      case "eq": return equals(a, b);
      case "ne": return !equals(a, b);
      case "lt": return compare(a, b) < 0;
      case "le": return compare(a, b) <= 0;
      case "sub": return subtract(a, b);
      case "div": return divide(a, b);
      case "mod": {
        const x = rational(a).n, y = rational(b).n;
        const rest = x % y;
        return rest < 0n ? rest + y : rest;
      }
      case "xor": return a !== b;
      case "add": return values.reduce(addRational, 0n);
      case "mul": return values.reduce(multiply, 1n);
      case "min": return values.reduce((x, y) => compare(x, y) < 0 ? x : y);
      case "max": return values.reduce((x, y) => compare(x, y) > 0 ? x : y);
      default: throw new RangeError("Unknown expression operation " + op);
    }
  }

  function projectScene(scene, projection, epsilon) {
    if (!Object.hasOwn(projections, projection)) throw new RangeError("Unknown projection " + projection);
    const grid = projection === "grid" || projection === "both";
    const hue = projection === "hue" || projection === "both";
    const step = grid ? expression(epsilon) : null;
    return Object.fromEntries(Object.entries(scene).map(([id, attrs]) => [id, {
      ...attrs,
      x: grid ? rationalText(floor(divide(attrs.x, step))) : attrs.x,
      y: grid ? rationalText(floor(divide(attrs.y, step))) : attrs.y,
      hue: hue && ["red", "green"].includes(attrs.hue) ? "merged" : attrs.hue,
    }]));
  }

  function collinear(points) {
    for (let i = 0; i < points.length; i += 1) {
      for (let j = i + 1; j < points.length; j += 1) {
        for (let k = j + 1; k < points.length; k += 1) {
          const a = points[i], b = points[j], c = points[k];
          const left = multiply(subtract(b.x, a.x), subtract(c.y, a.y));
          const right = multiply(subtract(b.y, a.y), subtract(c.x, a.x));
          if (compare(left, right) !== 0) return false;
        }
      }
    }
    return true;
  }

  function nativeProbe(scene, probe) {
    const op = probe.op;
    if (op === "attr") return scene[probe.entity][probe.attr];
    if (op === "collinear") return collinear(probe.entities.map(id => scene[id]));
    if (["same_x", "same_y", "same_hue"].includes(op)) {
      const feature = op.slice(5);
      const first = scene[probe.entities[0]][feature];
      return probe.entities.every(id => scene[id][feature] === first);
    }
    if (["le_x", "le_y"].includes(op)) {
      const feature = op.slice(3);
      return compare(scene[probe.left][feature], scene[probe.right][feature]) <= 0;
    }
    if (op === "in_rect") {
      const point = scene[probe.point], low = scene[probe.low], high = scene[probe.high];
      return ["x", "y"].every(key => compare(low[key], point[key]) <= 0 && compare(point[key], high[key]) <= 0);
    }
    throw new RangeError("Unknown native probe " + op);
  }

  function observation(layout, scene, reader) {
    if (reader === "vis") return layout.visual.map(probe => nativeProbe(scene, probe));
    if (reader !== "seq") throw new RangeError("Unknown reader " + reader);
    const entities = Object.fromEntries(Object.entries(layout.access.entity_sites).map(([id, site]) => [site, id]));
    return layout.sequential.map(probe => nativeProbe(scene, {...probe, entity:entities[probe.site]}));
  }

  function toLinear(visual) {
    return {
      tag:"subject", context:visual.context,
      children:[["entities", "entity"], ["witnesses", "witness"], ["actions", "action"]].map(([tag, singular]) => ({
        tag, children:visual[tag].map(({id, ...fields}) => ({tag:singular, key:id, fields})),
      })),
      access:visual.access,
    };
  }

  function toVisual(linear) {
    return {
      context:linear.context,
      ...Object.fromEntries(linear.children.map(({tag, children}) => [tag, children.map(({key, fields}) => ({id:key, ...fields}))])),
      access:linear.access,
    };
  }

  function step(visual, id) {
    const state = visual.context.state;
    const action = visual.actions.find(item => item.id === id);
    if (id === noop.id || action) return {state:id === noop.id ? state : action.target, accepted:true, action:id, reason:"legal"};
    return {state, accepted:false, action:null, reason:"illegal"};
  }

  function pointer(visual, x, y) {
    const distances = [noop, ...visual.actions].map(({id, anchor}) => {
      const dx = subtract(x, anchor[0]), dy = subtract(y, anchor[1]);
      return {action:id, distance:rationalText(addRational(multiply(dx, dx), multiply(dy, dy)))};
    });
    let smallest = distances[0].distance;
    let candidates = [distances[0].action];
    for (const {action, distance} of distances.slice(1)) {
      const order = compare(distance, smallest);
      if (order < 0) {
        smallest = distance;
        candidates = [action];
      } else if (order === 0) candidates.push(action);
    }
    const result = candidates.length === 1 ? step(visual, candidates[0])
      : {state:visual.context.state, accepted:false, action:null, reason:"tie"};
    return {...result, distances};
  }

  function navigateFocus(ids, focus, key) {
    if (ids.length === 0) return {focus:null};
    const index = ids.indexOf(focus);
    const delta = {ArrowDown:1, ArrowRight:1, ArrowUp:-1, ArrowLeft:-1};
    if (key === "Home") return {focus:ids[0]};
    if (key === "End") return {focus:ids.at(-1)};
    if (!Object.hasOwn(delta, key)) throw new RangeError("Unknown focus key " + key);
    return {focus:ids[Math.max(0, Math.min(ids.length - 1, index + delta[key]))]};
  }

  function navigateSite(access, site, key) {
    const current = access.nodes.find(node => node.id === site);
    const parent = access.nodes.find(node => node.children.includes(site));
    let next;
    let cost = 1;
    if (key === "parent") next = parent?.id;
    else if (key === "first_child") next = current.children[0];
    else if (key === "next_sibling") next = parent?.children[parent.children.indexOf(site) + 1];
    else if (key === "previous_sibling") next = parent?.children[parent.children.indexOf(site) - 1];
    else if (/^child:\d+$/.test(key)) {
      const index = Number(key.slice(6));
      next = current.children[index];
      cost = index + 1;
    } else throw new RangeError("Unknown site key " + key);
    return next === undefined ? {site, cost:0, accepted:false} : {site:next, cost, accepted:true};
  }

  function query(world, request) {
    const {spec, certificate} = world;
    const layout = spec.layouts.find(item => item.id === request.layout);
    const result = certificate.layouts.find(item => item.id === request.layout);
    const index = request.state;
    const {visual, linear} = result.bridge[index];
    const {projection = "full", repaired = true} = request;
    const scene = () => projectScene(result.scenes[repaired ? "repaired" : "raw"][index], projection, layout.epsilon);
    const kind = request.kind;
    if (kind === "view") {
      return {visual, linear, answers:certificate.answers[index], focus_ids:result.lens.focus_ids[index], scene:scene()};
    }
    if (kind === "step") return step(visual, request.action);
    if (kind === "pointer") return pointer(visual, request.x, request.y);
    if (kind === "observe") return observation(layout, scene(), request.reader);
    if (kind === "navigate") {
      return Object.hasOwn(request, "site") ? navigateSite(layout.access, request.site, request.key)
        : navigateFocus(result.lens.focus_ids[index], request.focus, request.key);
    }
    throw new RangeError("Unknown query " + kind);
  }

  function selection(worlds, state) {
    const world = worlds[state.world];
    const layout = world.spec.layouts[state.layout];
    const result = world.certificate.layouts[state.layout];
    return {world, layout, result, base:{layout:layout.id, state:state.state}};
  }

  function createState(worlds, overrides = {}) {
    const start = {
      world:0, layout:0, state:0, task:0, projection:"full", repaired:true,
      travel:0, last:null, ...overrides,
    };
    const {layout, result} = selection(worlds, start);
    return {focus:result.lens.focus_ids[start.state][0] ?? null, site:layout.access.root, ...start};
  }

  function atState(worlds, model, state, preferred = model.focus) {
    const {result} = selection(worlds, model);
    const available = result.lens.focus_ids[state];
    return {...model, state, focus:available.includes(preferred) ? preferred : available[0] ?? null};
  }

  function reduce(worlds, model, event) {
    const {world, layout, result, base} = selection(worlds, model);
    const {type} = event;
    if (type === "world") return createState(worlds, {world:event.value, projection:model.projection, repaired:model.repaired});
    if (type === "layout") {
      return createState(worlds, {
        world:model.world, layout:event.value, state:model.state, task:model.task,
        projection:model.projection, repaired:model.repaired,
      });
    }
    if (type === "state") return atState(worlds, {...model, last:null}, event.value);
    if (["task", "projection", "repaired"].includes(type)) return {...model, [type]:event.value};
    if (type === "reset_site") return {...model, site:layout.access.root, travel:0};
    if (type === "navigate_site") {
      const moved = navigateSite(layout.access, model.site, event.key);
      return {...model, site:moved.site, travel:model.travel + moved.cost};
    }
    if (type === "focus") {
      return result.lens.focus_ids[model.state].includes(event.focus) ? {...model, focus:event.focus} : model;
    }
    if (type === "key") {
      if (focusKeys.has(event.key)) return {...model, ...navigateFocus(result.lens.focus_ids[model.state], model.focus, event.key)};
      if (["Enter", " "].includes(event.key) && model.focus?.startsWith("a:")) {
        return reduce(worlds, model, {type:"action", action:model.focus.slice(2)});
      }
      return model;
    }
    if (type === "action" || type === "pointer") {
      const last = query(world, type === "action" ? {kind:"step", ...base, action:event.action}
        : {kind:"pointer", ...base, x:event.x, y:event.y});
      if (!last.accepted || last.action === noop.id) return {...model, last};
      return atState(worlds, {...model, last}, last.state, "a:" + last.action);
    }
    throw new RangeError("Unknown event " + type);
  }

  const api = {parseExact, stringifyExact, addRational, rationalText, projectScene, nativeProbe,
    toLinear, toVisual, navigateFocus, navigateSite, query, createState, reduce};
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  if (typeof window !== "undefined") window.Q88 = api;

  const svgNS = "http://www.w3.org/2000/svg";
  const SVG_HEIGHT = 480;
  const STRIP_TOP = 393;

  function decimal(value) {
    const {n, d} = rational(value);
    const units = n * 1000000n / d;
    const digits = (units < 0n ? -units : units).toString().padStart(7, "0");
    return (units < 0n ? "-" : "") + digits.slice(0, -6) + "." + digits.slice(-6);
  }

  function frame(layout, result, projection, width) {
    const points = result.scenes.raw.flatMap(scene => Object.values(projectScene(scene, projection, layout.epsilon)));
    const dimension = key => points.reduce(([low, high], point) => [
      low === null || compare(point[key], low) < 0 ? point[key] : low,
      high === null || compare(point[key], high) > 0 ? point[key] : high,
    ], [null, null]).map(value => value ?? 0);
    const [minX, maxX] = dimension("x"), [minY, maxY] = dimension("y");
    const dx = subtract(maxX, minX), dy = subtract(maxY, minY);
    const span = value => compare(value, 0) === 0 ? 1 : value;
    const xScale = divide(width - 205, span(dx)), yScale = divide(238, span(dy));
    const scale = compare(xScale, yScale) < 0 ? xScale : yScale;
    const midX = divide(addRational(minX, maxX), 2), midY = divide(addRational(minY, maxY), 2);
    return ({x, y}) => ({
      x:decimal(addRational(divide(width, 2), multiply(subtract(x, midX), scale))),
      y:decimal(addRational(181, multiply(subtract(y, midY), scale))),
    });
  }

  function color(hue) {
    const named = {
      red:"#bc3c48", green:"#287558", merged:"#6d5370", blue:"#3466b4",
      orange:"#ad561f", purple:"#7f4db0", cyan:"#1e7b8d", yellow:"#ac7314",
      black:"#1f2c3a", white:"#8191a1", grey:"#617385", gray:"#617385",
    };
    if (Object.hasOwn(named, hue)) return named[hue];
    const hash = Array.from(hue).reduce((value, character) => (value * 31 + character.codePointAt(0)) % 360, 0);
    return "hsl(" + hash + " 52% 40%)";
  }

  function mount(root, data) {
    const {worlds} = data;
    const doc = root.ownerDocument;
    const lookup = id => root.querySelector("#" + id);
    const visualPane = lookup("visual-pane");
    const linearPane = lookup("linear-pane");
    const announce = lookup("edit-status");
    const controls = {
      world:lookup("world-select"), layout:lookup("layout-select"), state:lookup("state-select"),
      projection:lookup("projection-select"), task:lookup("task-select"), repaired:lookup("repair-toggle"),
    };
    let model = createState(worlds);
    let gesture = null;

    function element(tag, attrs = {}, children = [], namespace = null) {
      const node = namespace ? doc.createElementNS(namespace, tag) : doc.createElement(tag);
      for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
      for (const item of children) if (item !== null) node.append(item);
      return node;
    }
    const html = element;
    const svg = (tag, attrs, children) => element(tag, attrs, children, svgNS);
    const div = (className, children) => html("div", {class:className}, children);
    const txt = stringifyExact;
    const code = value => html("code", {}, [value]);
    const value = item => code(txt(item));
    const compact = items => items.length ? items.join(", ") : "∅";
    const exactCost = cost => cost === null ? "∞" : String(cost);

    function setOptions(select, entries, current) {
      const expected = entries.map(([id, label]) => [String(id), label]);
      const options = Array.from(select.options);
      if (options.length !== expected.length || options.some((option, index) =>
        option.value !== expected[index][0] || option.textContent !== expected[index][1])) {
        select.replaceChildren(...expected.map(([id, label]) => html("option", {value:id}, [label])));
      }
      select.value = String(current);
    }

    function fields(pairs) {
      return html("dl", {class:"fields"}, pairs.flatMap(([key, content]) => [
        html("dt", {}, [key]), html("dd", {}, [content]),
      ]));
    }

    function table(headers, rows) {
      return div("table-wrap", [html("table", {}, [
        html("thead", {}, [html("tr", {}, headers.map(label => html("th", {scope:"col"}, [label])))]),
        html("tbody", {}, rows.map(row => html("tr", {}, row.map(cell => html("td", {}, [cell]))))),
      ])]);
    }

    function details(label, contents) {
      return html("details", {}, [html("summary", {}, [label]), ...contents]);
    }

    function semanticFocus() {
      const {result} = selection(worlds, model);
      const visual = result.bridge[model.state].visual;
      const group = {e:"entities", w:"witnesses", a:"actions"}[model.focus?.[0]];
      const focused = group && visual[group].find(({id}) => id === model.focus.slice(2));
      const related = focused?.incidence ?? [];
      for (const pane of [visualPane, linearPane]) {
        for (const node of pane.querySelectorAll("[data-focus]")) {
          const selected = node.dataset.focus === model.focus;
          node.setAttribute("tabindex", selected ? "0" : "-1");
          if (selected) node.setAttribute("aria-current", "true");
          else node.removeAttribute("aria-current");
          const incident = pane === visualPane && node.dataset.focus.startsWith("e:") && related.includes(node.dataset.focus.slice(2));
          node.toggleAttribute("data-incident", incident && !selected);
        }
      }
      lookup("focused-record-heading").textContent = focused ? "Focused record · " + focused.label : "Focused record";
      lookup("focused-record").replaceChildren(focused
        ? fields(recordFields({entities:"entity", witnesses:"witness", actions:"action"}[group], focused.id, focused))
        : html("p", {class:"quiet"}, ["No semantic focus in this state."]));
    }

    function restoreFocus(pane) {
      if (!pane || model.focus === null) return;
      const node = Array.from(pane.querySelectorAll("[data-focus]")).find(item => item.dataset.focus === model.focus);
      node?.focus();
    }

    function dispatch(event, pane = null) {
      model = reduce(worlds, model, event);
      const {type} = event;
      if (["key", "focus"].includes(type) && !(type === "key" && ["Enter", " "].includes(event.key))) {
        semanticFocus();
      } else render();
      if (type !== "focus") restoreFocus(pane);
    }

    function placeLabel(point, width, estimate, preferred, placed) {
      const x = Number(point.x), y = Number(point.y);
      const available = {"-1":x - 24, "1":width - x - 24};
      const fitting = [1, -1].filter(direction => available[direction] >= estimate);
      const directions = fitting.length ? fitting : [available[1] >= available[-1] ? 1 : -1];
      const offsets = [preferred, preferred + 27, preferred - 27, preferred + 54, preferred - 54, 0];
      let fallback;
      for (const offset of offsets) {
        const row = y + offset;
        if (row < 52 || row > 352) continue;
        for (const direction of directions) {
          const room = available[direction], length = Math.min(room, estimate);
          const bounds = {x0:direction > 0 ? x + 18 : x - 18 - length,
            x1:direction > 0 ? x + 18 + length : x - 18, y0:row - 17, y1:row + 14};
          const chosen = {offset, direction, room, bounds};
          fallback ??= chosen;
          if (placed.some(other => bounds.x0 < other.x1 && other.x0 < bounds.x1 &&
            bounds.y0 < other.y1 && other.y0 < bounds.y1)) continue;
          placed.push(bounds);
          return chosen;
        }
      }
      placed.push(fallback.bounds);
      return fallback;
    }

    function sceneGlyph(entity, attrs, point, preferredLabelOffset, width, placed) {
      const id = "e:" + entity.id;
      const fill = color(attrs.hue);
      const family = Number(BigInt(attrs.shape) % 4n);
      const caption = entity.label + (attrs.number === null ? "" : " · " + attrs.number);
      const detail = attrs.hue + " · shape " + attrs.shape;
      const captionWidth = Array.from(caption).length * 9;
      const detailWidth = Array.from(detail).length * 7;
      const {direction, room, offset:labelOffset} = placeLabel(
        point, width, Math.max(captionWidth, detailWidth), preferredLabelOffset, placed,
      );
      const annotation = (text, y, className, estimate) => svg("text", {
        x:18 * direction, y, class:className, "text-anchor":direction > 0 ? "start" : "end",
        ...(estimate > room ? {textLength:room, lengthAdjust:"spacingAndGlyphs"} : {}),
      }, [text]);
      const radius = 11;
      const glyphs = [
        ["circle", {cx:0, cy:0, r:radius}],
        ["polygon", {points:"0,-13 13,0 0,13 -13,0"}],
        ["rect", {x:-radius, y:-radius, width:2 * radius, height:2 * radius, rx:1}],
        ["polygon", {points:"0,-13 13,10 -13,10"}],
      ];
      const [shape, shapeAttrs] = glyphs[family];
      return svg("g", {
        transform:"translate(" + point.x + " " + point.y + ")", "data-focus":id,
        "data-attrs":txt(attrs), class:"glyph", role:"button", tabindex:"-1",
        "aria-label":entity.label + ", projected attributes " + txt(attrs),
      }, [
        svg("title", {}, [entity.label + " " + txt(attrs)]),
        svg("circle", {class:"focus-ring", cx:0, cy:0, r:17}),
        svg(shape, {...shapeAttrs, fill, class:"glyph-shape"}),
        labelOffset ? svg("path", {d:"M " + 10 * direction + " 5 L " + 17 * direction + " " + (labelOffset - 10), class:"label-leader"}) : null,
        annotation(caption, labelOffset - 4, "glyph-label", captionWidth),
        annotation(detail, labelOffset + 11, "glyph-detail", detailWidth),
      ]);
    }

    function drawSVG(layout, result, visual, scene, width) {
      const svgRoot = svg("svg", {
        id:"q88-scene", viewBox:"0 0 " + width + " " + SVG_HEIGHT, role:"group",
        "aria-labelledby":"svg-title svg-description", "data-projection":model.projection, "data-repaired":String(model.repaired),
      }, [
        svg("title", {id:"svg-title"}, ["Projected geometry and action handles"]),
        svg("desc", {id:"svg-description"}, ["The points and shapes show projected attributes. The action strip selects the nearest enabled handle to an integer drop location. A tie retains the state."]),
        svg("rect", {width, height:SVG_HEIGHT, class:"scene-paper"}),
        svg("text", {x:20, y:28, class:"svg-kicker"}, [projections[model.projection]]),
        svg("text", {x:width - 20, y:28, "text-anchor":"end", class:"svg-meta"}, ["STATE " + model.state]),
      ]);
      const point = frame(layout, result, model.projection, width);
      const positions = Object.fromEntries(visual.entities.map(({id}) => [id, point(scene[id])]));
      for (const entity of visual.entities) {
        if (entity.kind !== "edge") continue;
        const [a, b] = entity.incidence.map(id => positions[id]);
        svgRoot.append(svg("line", {x1:a.x, y1:a.y, x2:b.x, y2:b.y, class:"scene-edge"}));
      }
      const counts = new Map();
      const labels = [];
      for (const entity of visual.entities) {
        const attrs = scene[entity.id];
        const key = attrs.x + "," + attrs.y;
        const index = counts.get(key) ?? 0;
        counts.set(key, index + 1);
        const offset = index === 0 ? 0 : Math.ceil(index / 2) * 29 * (index % 2 === 0 ? -1 : 1);
        svgRoot.append(sceneGlyph(entity, attrs, positions[entity.id], offset, width, labels));
      }
      svgRoot.append(svg("line", {x1:20, x2:width - 20, y1:378, y2:378, class:"scene-divider"}));
      svgRoot.append(svg("rect", {x:5,y:STRIP_TOP,width:width - 10,height:80,rx:5,class:"action-strip"}));

      function anchor(action) {
        const [x, y] = action.anchor.map(decimal);
        const attrs = action.id === noop.id ? {"aria-hidden":"true"}
          : {role:"button", tabindex:"-1", "data-focus":"a:" + action.id, "aria-label":action.label + ", to state " + action.target};
        const caption = action.id === noop.id ? "Stay" : action.label;
        const shortened = caption.length > 17 ? caption.slice(0, 16) + "…" : caption;
        return svg("g", {...attrs, class:"action-handle", transform:"translate(" + x + " " + y + ")"}, [
          svg("title", {}, [caption]),
          svg("circle", {cx:0,cy:0,r:14,class:"focus-ring"}),
          svg("circle", {cx:0,cy:0,r:6,class:"handle-point"}),
          svg("text", {x:0,y:23,"text-anchor":"middle",class:"handle-label"}, [shortened]),
        ]);
      }
      svgRoot.append(anchor(noop));
      for (const action of visual.actions) svgRoot.append(anchor(action));
      svgRoot.append(svg("text", {x:width - 19,y:464,"text-anchor":"end",class:"svg-meta"}, ["D2 DROP STRIP"]));
      return svgRoot;
    }

    function recordHeading(focus, label, kind, active) {
      const attrs = {type:"button", class:"record-button", "data-focus":focus, tabindex:"-1"};
      if (typeof active === "boolean") attrs["data-active"] = String(active);
      return html("button", attrs, [html("span", {}, [label]), html("small", {}, [kind])]);
    }

    function visualContent(layout, result, view, actionCount) {
      const {visual, scene} = view;
      const width = Math.max(704, 120 * (actionCount - 1) + 180);
      const witnesses = visual.witnesses.map(witness => recordHeading("w:" + witness.id, witness.label,
        witness.active ? "Active" : "Inactive", witness.active));
      visualPane.dataset.state = String(model.state);
      lookup("visual-content").replaceChildren(
        div("svg-wrap", [drawSVG(layout, result, visual, scene, width)]),
        div("witness-strip", [html("h3", {}, ["Witnesses"]), div("witness-pills", witnesses.length ? witnesses : [html("p", {}, ["No declared witnesses."])])]),
      );
    }

    function recordFields(tag, id, record) {
      const metadata = [["ID", code(id)]];
      if (tag === "entity") {
        metadata.push(["Value", value(record.value)], ["Incidence", value(record.incidence)], ["Full repaired attributes", value(record.attrs)]);
      }
      if (tag === "witness") metadata.push(["Active", value(record.active)], ["Value", value(record.value)], ["Incidence", value(record.incidence)]);
      if (tag === "action") {
        metadata.push(["State change", code(record.source + " → " + record.target)],
          ["Witness IDs", value(record.witnesses)], ["SVG anchor", value(record.anchor)]);
      }
      return metadata;
    }

    function linearRecord(node) {
      const {tag, key, fields:record} = node;
      const focus = tag[0] + ":" + key;
      const label = tag === "witness" ? record.kind + (record.active ? " · active" : " · inactive")
        : tag === "action" ? "Apply edit" : record.kind;
      return html("li", {class:"semantic-record"}, [
        recordHeading(focus, record.label, label, record.active), fields(recordFields(tag, key, record)),
      ]);
    }

    function linearContent(view) {
      const labels = {entities:"Entities", witnesses:"Witnesses", actions:"Enabled actions"};
      linearPane.dataset.state = String(model.state);
      const tree = html("ul", {class:"semantic-tree", "aria-label":"Structured semantic tree"},
        view.linear.children.map(group => html("li", {class:"tree-group"}, [
          html("h3", {}, [labels[group.tag]]),
          group.children.length ? html("ul", {}, group.children.map(linearRecord)) : html("p", {class:"quiet"}, ["None in this state."]),
        ])));
      lookup("linear-content").replaceChildren(tree);
    }

    function readerAccess(layout, fullScene) {
      const access = layout.access;
      const rows = access.nodes.map(({id, children}) => [code(id), value(children),
        code(Object.entries(access.entity_sites).find(([,site]) => site === id)?.[0] ?? "∅")]);
      const current = access.nodes.find(({id}) => id === model.site);
      const moves = [
        ["parent", "Parent"], ["first_child", "First child"],
        ["previous_sibling", "Previous sibling"], ["next_sibling", "Next sibling"],
        ...current.children.map((id, index) => ["child:" + index, "Child " + index + " · " + id + " · " + (index + 1)]),
      ];
      const available = moves.map(([key, label]) => {
        const button = html("button", {type:"button", "data-site-key":key}, [label]);
        button.disabled = !navigateSite(access, model.site, key).accepted;
        return button;
      });
      const local = layout.sequential.filter(({site}) => site === model.site);
      const siteEntity = Object.entries(access.entity_sites).find(([,site]) => site === model.site)?.[0];
      lookup("site-position").replaceChildren(fields([
        ["Site", code(model.site)], ["Navigation cost so far", String(model.travel)],
        ["Available scalar probes", local.length ? table(["Call", "Attribute", "Value on read", "Read cost"],
          local.map(probe => [code(probe.id), code(probe.attr),
            details("Reveal value", [value(fullScene[siteEntity][probe.attr])]), "1"])) : "None at this site."],
      ]));
      lookup("site-buttons").replaceChildren(...available, html("button", {type:"button", "data-site-reset":""}, ["Return to root"]));
      lookup("site-tree").replaceChildren(table(["Site", "Ordered children", "Entity"], rows));
    }

    function policyTree(tree) {
      if (tree.impossible) return html("p", {}, ["No separating strategy."]);
      if (Object.hasOwn(tree, "answer")) return html("p", {}, ["Answer ", value(tree.answer), " · cost ", exactCost(tree.cost)]);
      return html("section", {class:"policy-node"}, [
        html("p", {}, ["Probe ", code(tree.probe), " · worst-case cost ", exactCost(tree.cost)]),
        html("ul", {}, tree.branches.map(({value:outcome,tree:next}) =>
          html("li", {}, [value(outcome), policyTree(next)]))),
      ]);
    }

    function taskAndCosts(world, result) {
      const {spec, certificate} = world;
      const {pareto} = certificate;
      lookup("task-answer").textContent = txt(certificate.answers[model.state][model.task]);
      lookup("task-costs").replaceChildren(...Object.entries(readers).map(([id, label]) => div("metric", [
        html("span", {}, [label]), html("strong", {}, [exactCost(result.costs[id][model.task])]),
      ])));
      lookup("cost-table").replaceChildren(table(["Layout", "Visual", "Sequential", "Coarse", "Pareto"],
        certificate.layouts.map((layout, index) => [spec.layouts[index].label, ...layout.vector.map(exactCost), pareto.front.includes(layout.id) ? "On front" : "Dominated"])));
      lookup("cost-findings").replaceChildren(fields([
        ["Minimizers", html("ul", {}, Object.entries(readers).map(([id, label]) => html("li", {}, [label, " · ", compact(pareto.minimizers[id])])))],
        ["Simultaneous", compact(pareto.simultaneous)],
        ["Visual/sequential inversions", compact(pareto.inversions.map(([a,b]) => a + " <vis, >seq " + b))],
      ]));
      lookup("policy-content").replaceChildren(...Object.entries(readers).map(([id, label]) =>
        details(label + " · cost " + exactCost(result.costs[id][model.task]), [policyTree(result.policies[id][model.task])])));
    }

    function jump(index) {
      return html("button", {type:"button", class:"state-link", "data-state-jump":String(index)}, ["State " + index]);
    }

    function warrant(layout, result, view) {
      const layer = model.repaired ? "repaired" : "raw";
      const audit = result.audits[model.projection + "/" + layer];
      const seq = result.audits["seq/" + layer];
      const probes = observation(layout, view.scene, "vis");
      const board = lookup("warrant-status");
      board.textContent = audit.adequate ? "Task warrant holds" : "Task warrant fails";
      board.dataset.adequate = String(audit.adequate);
      lookup("warrant-content").replaceChildren(fields([
        ["Selected repair", value(result.repair)], ["Minimum repairs", value(result.minimal_repairs)],
        ["Signature partition", value(audit.partition)], ["Sequential full", seq.adequate ? "Task warrant holds" : "Task warrant fails"],
      ]), details("Native probe outputs in state " + model.state, [table(["Probe", "Operation", "Output"],
        layout.visual.map((probe, index) => [code(probe.id), code(probe.op), value(probes[index])]))]));
      const collisions = audit.collisions.map(({left,right,tasks}) => [jump(left), jump(right), value(tasks), value(audit.observations[left])]);
      lookup("warrant-collisions").replaceChildren(collisions.length ? table(["Left", "Right", "Differing tasks", "Common signature"], collisions)
        : html("p", {class:"quiet"}, ["No task-separating collisions."]));
      const claims = audit.claims.map(({id,sound,counterexample}) => {
        const claim = layout.claims.find(item => item.id === id);
        return [code(id), code(claim.probe), code(claim.task), value(claim.answer),
          sound ? "Sound" : jump(counterexample)];
      });
      lookup("warrant-claims").replaceChildren(claims.length ? table(["Claim", "True probe", "Task", "Expected answer", "Result or counterexample"], claims)
        : html("p", {class:"quiet"}, ["No declared visual implications."]));
      lookup("all-audits").replaceChildren(table(["Observation", "Warrant", "Task collisions", "False implications"],
        Object.entries(result.audits).map(([name, row]) => [code(name), row.adequate ? "Holds" : "Fails",
          String(row.collisions.length), String(row.claims.filter(claim => !claim.sound).length)])));
    }

    function bridgeAndSummary(world, result) {
      const {certificate} = world;
      const {summary} = certificate;
      lookup("bridge-content").replaceChildren(fields([
        ["GetPut", String(result.lens.getput)], ["PutGet", String(result.lens.putget)],
        ["PutPut", String(result.lens.putput)], ["Explicit inverse", String(result.lens.inverse)],
        ["Legal edits commute", String(result.lens.actions_commute)], ["Verified subject laws", value(certificate.laws)],
      ]));
      lookup("summary-value").replaceChildren(value(summary.observations[model.state]));
      const statePairs = summary.state_collisions.map(({left,right}) => [jump(left), jump(right), value(summary.observations[left])]);
      lookup("summary-state").replaceChildren(fields([
        ["Injective on states", String(summary.state_injective)],
        ["Equal-summary state pairs", statePairs.length ? details(String(statePairs.length) + " pairs", [
          table(["Left", "Right", "Equal summaries"], statePairs),
        ]) : "0"],
      ]));
      const collisions = summary.collisions.map(({left,right,tasks,witnesses}) => [
        jump(left), jump(right), value(summary.observations[left]), value(tasks), value(witnesses),
      ]);
      lookup("summary-collisions").replaceChildren(collisions.length ? table(
        ["Left", "Right", "Equal summaries", "Differing tasks", "Differing witnesses"], collisions) :
        html("p", {class:"quiet"}, ["No semantic view collision under the declared summary."]));
    }

    function status() {
      const last = model.last;
      announce.textContent = last === null ? ""
        : last.reason === "tie" ? "Equal nearest distances. State " + model.state + " retained."
        : last.reason === "illegal" ? "Action unavailable. State " + model.state + " retained."
        : last.action === noop.id ? "State " + model.state + " retained."
        : "Applied " + last.action + " → state " + model.state + ".";
      const where = lookup("pointer-distances");
      where.replaceChildren();
      if (last?.distances) {
        where.append(details("Exact squared distances", [table(["Handle", "Distance"], last.distances.map(row => [code(row.action), code(row.distance)]))]));
      }
    }

    function render() {
      const {world, layout, result, base} = selection(worlds, model);
      const {spec, certificate} = world;
      const view = query(world, {kind:"view", ...base, projection:model.projection, repaired:model.repaired});
      setOptions(controls.world, worlds.map(({spec:item}, index) => [index,item.title]), model.world);
      setOptions(controls.layout, spec.layouts.map(({label}, index) => [index,label]), model.layout);
      setOptions(controls.state, certificate.states.map((assignment, index) => [
        index, "State " + index + " · " + Object.entries(assignment).map(([key, val]) => key + "=" + txt(val)).join(" · "),
      ]), model.state);
      setOptions(controls.task, spec.tasks.map(({label}, index) => [index,label]), model.task);
      setOptions(controls.projection, Object.entries(projections), model.projection);
      controls.repaired.checked = model.repaired;
      lookup("world-description").textContent = spec.description;
      lookup("view-context").textContent = txt(view.linear.context.values);
      visualContent(layout, result, view, spec.actions.length);
      linearContent(view);
      semanticFocus();
      readerAccess(layout, result.scenes[model.repaired ? "repaired" : "raw"][model.state]);
      taskAndCosts(world, result);
      warrant(layout, result, view);
      bridgeAndSummary(world, result);
      status();
    }

    for (const [type, control] of Object.entries(controls)) {
      control.addEventListener("change", () => {
        const selected = type === "repaired" ? control.checked : type === "projection" ? control.value : Number(control.value);
        dispatch({type, value:selected});
      });
    }

    root.addEventListener("focusin", event => {
      const item = event.target.closest("[data-focus]");
      if (item && model.focus !== item.dataset.focus) dispatch({type:"focus", focus:item.dataset.focus});
    });

    root.addEventListener("keydown", event => {
      const item = event.target.closest("[data-focus]");
      if (!item) return;
      const pane = item.closest("[data-pane]");
      const canEdit = item.dataset.focus.startsWith("a:") && ["Enter", " "].includes(event.key);
      const canFocus = focusKeys.has(event.key);
      if (!canEdit && !canFocus) return;
      event.preventDefault();
      dispatch({type:"focus", focus:item.dataset.focus});
      dispatch({type:"key", key:event.key}, pane);
    });

    root.addEventListener("click", event => {
      const item = event.target.closest("button");
      if (!item) return;
      if (Object.hasOwn(item.dataset, "focus")) {
        const pane = item.closest("[data-pane]");
        const focus = item.dataset.focus;
        dispatch({type:"focus", focus});
        if (focus.startsWith("a:")) dispatch({type:"action", action:focus.slice(2)}, pane);
      }
      if (Object.hasOwn(item.dataset, "stateJump")) dispatch({type:"state", value:Number(item.dataset.stateJump)});
      if (Object.hasOwn(item.dataset, "siteKey") || Object.hasOwn(item.dataset, "siteReset")) {
        const key = item.dataset.siteKey;
        dispatch(key === undefined ? {type:"reset_site"} : {type:"navigate_site", key});
        const available = Array.from(lookup("site-buttons").querySelectorAll("button")).filter(button => !button.disabled);
        const focus = available.find(button => button.dataset.siteKey === key) ?? available[0];
        focus?.focus();
      }
    });

    visualPane.addEventListener("pointerdown", event => {
      const arena = event.target.closest("#q88-scene");
      if (!arena || event.button !== 0) return;
      gesture = {
        id:event.pointerId, x:event.clientX, y:event.clientY,
        focus:event.target.closest("[data-focus]")?.dataset.focus ?? null,
      };
      if (event.isTrusted) arena.setPointerCapture(event.pointerId);
    });

    visualPane.addEventListener("pointercancel", () => { gesture = null; });

    visualPane.addEventListener("pointerup", event => {
      const arena = event.target.closest("#q88-scene");
      if (!arena || !gesture || gesture.id !== event.pointerId) return;
      const start = gesture;
      gesture = null;
      const transform = arena.getScreenCTM();
      if (!transform) return;
      const point = arena.createSVGPoint();
      point.x = event.clientX;
      point.y = event.clientY;
      const local = point.matrixTransform(transform.inverse());
      const x = Math.round(local.x), y = Math.round(local.y);
      const distance = Math.hypot(event.clientX - start.x, event.clientY - start.y);
      if (y >= STRIP_TOP || distance >= 6) dispatch({type:"pointer", x, y}, visualPane);
      else if (start.focus !== null) {
        dispatch({type:"focus", focus:start.focus});
        restoreFocus(visualPane);
      }
    });

    render();
    return {getState:() => model};
  }

  api.mount = mount;
  if (typeof document !== "undefined") {
    const root = document.querySelector("#q88");
    const data = document.querySelector("#q88-data");
    if (root && data) window.q88Explorer = mount(root, parseExact(data.textContent));
  }
})();
