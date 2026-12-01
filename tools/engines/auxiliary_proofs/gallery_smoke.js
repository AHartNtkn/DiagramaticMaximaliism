#!/usr/bin/env node
'use strict';

/**
 * Reproduce the gallery's non-browser runtime checks.
 *
 * Usage: node gallery_smoke.js [results/bundle.json]
 *
 * Python regenerates every result from its formal claim and builds the HTML in
 * memory. This script executes that HTML's actual JavaScript in a Node VM with
 * a small DOM implementation, drives the installed event handlers, and checks
 * exported proof records with a copied standalone checker under python3 -I.
 * No generated files are changed. Temporary download files are removed.
 *
 * This validates rendering behavior and exported certificates. It deliberately
 * makes no claim to test browser CSS layout, font metrics, or SVG rasterization.
 */

const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const vm = require('node:vm');
const crypto = require('node:crypto');
const { spawnSync } = require('node:child_process');

const ROOT = __dirname;
const PYTHON = process.env.Q62_PYTHON || 'python3';

function requireThat(condition, message) {
  if (!condition) throw new Error(message);
}

function runPython(arguments_, options = {}) {
  const result = spawnSync(PYTHON, arguments_, {
    cwd: ROOT,
    encoding: 'utf8',
    maxBuffer: 64 * 1024 * 1024,
    timeout: 120000,
    ...options,
  });
  if (result.error) throw result.error;
  return result;
}

function decodeEntities(value) {
  return String(value).replace(/&(?:amp|lt|gt|quot|#39);/g, entity => ({
    '&amp;': '&', '&lt;': '<', '&gt;': '>', '&quot;': '"', '&#39;': "'",
  }[entity]));
}

/** Only the DOM operations actually used by the complete gallery are needed. */
function makeDOM(dataText) {
  const elements = new Map();
  const downloads = [];
  const blobURLs = new Map();
  const timers = [];
  let blobSerial = 0;

  class Element {
    constructor(tag = 'div', attributes = {}) {
      this.tagName = tag.toUpperCase();
      this.attributes = attributes;
      this.dataset = {};
      this.style = {};
      this.textContent = '';
      this.value = attributes.value ?? '';
      this.min = attributes.min ?? '';
      this.max = attributes.max ?? '';
      this.step = attributes.step ?? '';
      this.hidden = Object.hasOwn(attributes, 'hidden');
      this.disabled = Object.hasOwn(attributes, 'disabled');
      this.className = attributes.class ?? '';
      this._html = '';
      this._children = null;
      for (const [name, value] of Object.entries(attributes)) {
        if (name.startsWith('data-')) {
          const key = name.slice(5).replace(/-([a-z])/g, (_, letter) => letter.toUpperCase());
          this.dataset[key] = value;
        }
      }
      this.classList = {
        toggle: (token, force) => {
          const classes = new Set(this.className.split(/\s+/).filter(Boolean));
          const add = force === undefined ? !classes.has(token) : Boolean(force);
          if (add) classes.add(token); else classes.delete(token);
          this.className = [...classes].join(' ');
          return add;
        },
      };
    }

    set innerHTML(value) {
      this._html = String(value);
      this._children = null;
    }

    get innerHTML() {
      return this._html;
    }

    getAttribute(name) {
      return this.attributes[name] ?? null;
    }

    querySelectorAll(selector) {
      if (this._children === null) {
        this._children = [];
        const tags = /<([A-Za-z][\w:-]*)\b([^<>]*)>/g;
        for (const match of this._html.matchAll(tags)) {
          const attributes = {};
          const attributePattern = /([A-Za-z_:][\w:.-]*)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+)))?/g;
          for (const a of match[2].matchAll(attributePattern)) {
            attributes[a[1]] = decodeEntities(a[2] ?? a[3] ?? a[4] ?? '');
          }
          this._children.push(new Element(match[1], attributes));
        }
      }
      const dataSelector = /^\[([^\]]+)\]$/.exec(selector);
      if (dataSelector) return this._children.filter(child => Object.hasOwn(child.attributes, dataSelector[1]));
      requireThat(/^[A-Za-z][\w:-]*$/.test(selector), 'Unsupported DOM selector in smoke harness: ' + selector);
      return this._children.filter(child => child.tagName.toLowerCase() === selector.toLowerCase());
    }

    click() {
      if (this.disabled) return;
      if (this.tagName === 'A' && this.download) {
        requireThat(blobURLs.has(this.href), 'Download did not use a captured Blob URL.');
        downloads.push({ filename: this.download, content: blobURLs.get(this.href).text });
      }
      if (typeof this.onclick === 'function') this.onclick({ target: this });
    }

    input(value) {
      this.value = String(value);
      requireThat(typeof this.oninput === 'function', 'A rendered slider has no input handler.');
      this.oninput({ target: this });
    }

    change(value) {
      this.value = String(value);
      requireThat(typeof this.onchange === 'function', 'A rendered selector has no change handler.');
      this.onchange({ target: this });
    }
  }

  const element = id => {
    if (!elements.has(id)) elements.set(id, new Element());
    return elements.get(id);
  };
  element('bundle').textContent = dataText;

  return {
    element, downloads,
    flushTimers: () => { while (timers.length) timers.shift()(); },
    globals: {
      document: { getElementById: element, createElement: tag => new Element(tag) },
      Blob: class CaptureBlob {
        constructor(parts, options) { this.text = parts.map(String).join(''); this.type = options?.type; }
      },
      URL: {
        createObjectURL: blob => { const url = 'blob:q62-smoke/' + (++blobSerial); blobURLs.set(url, blob); return url; },
        revokeObjectURL: url => blobURLs.delete(url),
      },
      setTimeout: callback => { timers.push(callback); return timers.length; },
      clearTimeout: () => {},
      console,
    },
  };
}

function buildFreshHTML(bundlePath) {
  const source = [
    'import json, sys',
    'from pathlib import Path',
    'import engine, gallery',
    'bundle = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))',
    'for item in bundle["items"]:',
    '    item["result"] = engine.solve(item["claim"])',
    'print(gallery.build(bundle), end="")',
  ].join('\n');
  const result = runPython(['-c', source, bundlePath]);
  requireThat(result.status === 0, 'Fresh engine/gallery build failed:\n' + result.stderr.slice(-6000));
  return result.stdout;
}

function replayDownloads(downloadItems) {
  const directory = fs.mkdtempSync(path.join(os.tmpdir(), 'q62-gallery-downloads-'));
  try {
    fs.copyFileSync(path.join(ROOT, 'checker.py'), path.join(directory, 'checker.py'));
    fs.writeFileSync(path.join(directory, 'downloads.json'), JSON.stringify({ items: downloadItems }));
    fs.writeFileSync(path.join(directory, 'claims.json'), JSON.stringify({
      items: downloadItems.map(item => ({ id: item.id, claim: item.claim })),
    }));
    const result = runPython(['-I', 'checker.py', 'downloads.json', '--training', 'claims.json'], { cwd: directory });
    requireThat(result.status === 0 || result.status === 2,
      'The isolated checker rejected a downloaded record:\n' + result.stdout.slice(-6000) + result.stderr.slice(-1000));
    const receipt = JSON.parse(result.stdout);
    requireThat(receipt.accepted === true && receipt.items.length === downloadItems.length,
      'The isolated download replay did not accept every record.');
    return {
      accepted: true,
      records: receipt.items.length,
      mathematical_certificates: receipt.certified,
      uncertified_search_failures: receipt.uncertified,
      isolation: 'python3 -I; copied checker; no generator files',
    };
  } finally {
    fs.rmSync(directory, { recursive: true, force: true });
  }
}

function main() {
  if (process.argv.includes('--help')) {
    console.log('Usage: node gallery_smoke.js [results/bundle.json]\nRegenerates results, drives the embedded renderer, and checks downloaded certificates.');
    return;
  }
  requireThat(process.argv.length <= 3, 'Usage: node gallery_smoke.js [results/bundle.json]');
  const bundlePath = process.argv[2] ? path.resolve(process.argv[2]) : path.join(ROOT, 'results', 'bundle.json');
  const html = buildFreshHTML(bundlePath);
  const dataMatch = /<script id="bundle" type="application\/json">([\s\S]*?)<\/script>/.exec(html);
  const scriptMatch = /<script>([\s\S]*?)<\/script>/.exec(html);
  requireThat(dataMatch && scriptMatch, 'The generated HTML does not expose its data and executable script.');
  const freshBundle = JSON.parse(dataMatch[1]);
  const dom = makeDOM(dataMatch[1]);
  const context = vm.createContext(dom.globals);
  vm.runInContext(scriptMatch[1], context, { filename: 'gallery.generated.js', timeout: 10000 });
  const execute = expression => vm.runInContext(expression, context, { timeout: 10000 });
  const metrics = {
    accepted: false,
    items: freshBundle.items.length,
    fresh_engine_results: freshBundle.items.length,
    trace_stages: 0,
    navigation_events: 0,
    slider_endpoint_instances: 0,
    simultaneous_boundary_instances: 0,
    tile_selection_events: 0,
    tiling_variant_events: 0,
    filter_events: 0,
    coordinate_strips: 0,
    downloads: 0,
    browser_layout_checked: false,
    runtime: 'Node VM executing the generated gallery script with a lightweight DOM',
    html_sha256: crypto.createHash('sha256').update(html).digest('hex'),
  };
  const downloaded = [];

  function checkFigure(label) {
    const figure = dom.element('figure').innerHTML;
    requireThat(figure.startsWith('<svg ') && figure.endsWith('</svg>'), label + ': missing complete SVG.');
    requireThat(!/\b(?:x|y|x1|y1|x2|y2|cx|cy|r|width|height|d)="[^"]*(?:NaN|Infinity|undefined)/.test(figure),
      label + ': nonfinite SVG coordinate.');
    requireThat(!/could not evaluate this parameter|no installed geometric renderer/.test(figure),
      label + ': renderer fell back after an error or missing implementation.');
    return figure;
  }

  function choose(index) {
    execute('choose(' + index + ')');
    return checkFigure(freshBundle.items[index].id + ': initial render');
  }

  for (let index = 0; index < freshBundle.items.length; index++) {
    const item = freshBundle.items[index];
    const certificate = item.result.certificate || {};
    const trace = item.result.trace || [];
    choose(index);

    for (let stage = 0; stage <= trace.length; stage++) {
      const button = dom.element('step-track').querySelectorAll('button')[stage];
      requireThat(button, item.id + ': missing trace-stage button ' + stage);
      button.click();
      requireThat(execute('state.step') === stage, item.id + ': trace button did not select its stage.');
      checkFigure(item.id + ': stage ' + stage);
      metrics.trace_stages++;
    }

    dom.element('replay').click();
    requireThat(execute('state.step') === 0, item.id + ': replay did not return to the formal input.');
    metrics.navigation_events++;
    for (let stage = 1; stage <= trace.length; stage++) {
      dom.element('next').click();
      requireThat(execute('state.step') === stage, item.id + ': next-step navigation failed.');
      checkFigure(item.id + ': next-step event ' + stage);
      metrics.navigation_events++;
    }
    if (trace.length) {
      dom.element('previous').click();
      requireThat(execute('state.step') === trace.length - 1, item.id + ': previous-step navigation failed.');
      dom.element('next').click();
      metrics.navigation_events += 2;
    }

    if (certificate.kind === 'linear' && certificate.mode === 'primal') {
      const strips = certificate.geometry.coordinate_sums;
      requireThat(Array.isArray(strips) && strips.length === item.claim.A.length,
        item.id + ': fresh primal certificate omits source coordinates.');
      const figure = checkFigure(item.id + ': full-coordinate proof');
      for (let row = 1; row <= strips.length; row++) {
        requireThat(figure.includes('>eq ' + row + '</text>'), item.id + ': source coordinate ' + row + ' is not displayed.');
      }
      metrics.coordinate_strips += strips.length;
    }

    const pieces = dom.element('figure').querySelectorAll('[data-piece]');
    if (pieces.length) {
      const piece = pieces[pieces.length - 1];
      piece.click();
      requireThat(execute('state.selectedPiece') === piece.dataset.piece, item.id + ': tile selection handler failed.');
      checkFigure(item.id + ': tile selection');
      metrics.tile_selection_events++;
    }
    if (certificate.type === 'profile_recurrence') {
      const before = dom.element('figure').innerHTML;
      dom.element('variant').click();
      requireThat(execute('state.variant') === 1, item.id + ': tiling variant did not advance.');
      requireThat(checkFigure(item.id + ': tiling variant') !== before, item.id + ': a second tiling was not rendered.');
      metrics.tiling_variant_events++;
    }

    const descriptors = dom.element('parameters').querySelectorAll('input').map(input => ({
      name: input.dataset.variable, minimum: Number(input.min), maximum: Number(input.max),
    }));
    for (const descriptor of descriptors) {
      const values = [descriptor.minimum, descriptor.maximum];
      if (descriptor.minimum < 0 && descriptor.maximum > 0) values.splice(1, 0, 0);
      for (const value of values) {
        choose(index);
        const input = dom.element('parameters').querySelectorAll('input').find(input => input.dataset.variable === descriptor.name);
        input.input(value);
        requireThat(execute('state.values[' + JSON.stringify(descriptor.name) + ']') === value,
          item.id + ': slider did not update ' + descriptor.name);
        checkFigure(item.id + ': ' + descriptor.name + '=' + value);
        metrics.slider_endpoint_instances++;
      }
    }
    if (descriptors.length) {
      for (const boundary of ['minimum', 'maximum']) {
        choose(index);
        for (const descriptor of descriptors) {
          const input = dom.element('parameters').querySelectorAll('input').find(input => input.dataset.variable === descriptor.name);
          input.input(descriptor[boundary]);
        }
        checkFigure(item.id + ': all ' + boundary);
        metrics.simultaneous_boundary_instances++;
      }
    }

    choose(index);
    const previousDownloads = dom.downloads.length;
    dom.element('download').click();
    requireThat(dom.downloads.length === previousDownloads + 1, item.id + ': certificate download did not fire.');
    const capture = dom.downloads[dom.downloads.length - 1];
    const record = JSON.parse(capture.content);
    requireThat(JSON.stringify(record) === JSON.stringify(item.result), item.id + ': downloaded result changed its envelope or data.');
    requireThat(record.schema === 'q62.certificate.v1' && record.claim, item.id + ': download is not a checker-compatible record.');
    downloaded.push({ id: item.id, claim: item.claim, result: record });
    dom.flushTimers();
    metrics.downloads++;
  }

  if (freshBundle.items.length) {
    const families = dom.element('families').querySelectorAll('button');
    const selected = families.find(button => button.dataset.family !== 'all');
    if (selected) {
      selected.click();
      const expected = freshBundle.items.filter(item => item.family === selected.dataset.family).length;
      requireThat(dom.element('claim-list').querySelectorAll('[data-index]').length === expected, 'Family filter shows the wrong claims.');
      metrics.filter_events++;
      families.find(button => button.dataset.family === 'all').click();
      metrics.filter_events++;
    }
    dom.element('status-filter').change('counterexample');
    requireThat(dom.element('claim-list').querySelectorAll('[data-index]').length ===
      freshBundle.items.filter(item => item.result.status === 'counterexample').length, 'Outcome filter shows the wrong claims.');
    metrics.filter_events++;
    dom.element('status-filter').change('all');
    metrics.filter_events++;
    const title = freshBundle.items[0].title || freshBundle.items[0].id;
    dom.element('search').input(title);
    requireThat(dom.element('claim-list').querySelectorAll('[data-index]').length > 0, 'Search hides its matching input title.');
    metrics.filter_events++;
    dom.element('search').input('');
    metrics.filter_events++;
  }

  metrics.download_checker = replayDownloads(downloaded);
  metrics.accepted = true;
  console.log(JSON.stringify(metrics, null, 2));
}

try {
  main();
} catch (error) {
  console.log(JSON.stringify({ accepted: false, error: error.stack || String(error) }, null, 2));
  process.exitCode = 1;
}
