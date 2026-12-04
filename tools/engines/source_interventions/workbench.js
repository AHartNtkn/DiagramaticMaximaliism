"use strict";

const clone = x => JSON.parse(JSON.stringify(x));
const cost = () => ({
    scalar_reads: 0,
    scalar_writes: 0,
    adds: 0,
    muls: 0,
    card_reads: 0,
    card_writes: 0,
    address_steps: 0,
    source_reads: 0,
    output_items: 0
});
class Engine {
    constructor(artifact, copy = true) {
        this.a = copy ? clone(artifact) : artifact;
        if (this.a.schema !== "interventions.cards/1" || !["bool", "f3"].includes(this.a.algebra)) throw Error("Invalid compiled artifact");
        this.audit = {
            steps: [],
            details: [],
            pivots: []
        };
        this.nodeIndex = null;
        this.indexInfo = null;
    }
    get w() {
        return this.a.width
    }
    get n() {
        return this.a.labels.length
    }
    intervalAddress(lo, hi) {
        return hi === lo + 1 ? 2 * lo + 1 : 2 * Math.floor((lo + hi) / 2)
    }
    prepareIndex() {
        if (this.nodeIndex) return this.indexInfo;
        this.nodeIndex = Array(2 * this.n + 1).fill(null);
        let count = 0;
        const visit = t => {
            if (!t) return;
            const address = this.intervalAddress(t.lo, t.hi);
            if (this.nodeIndex[address]) throw Error("Noncanonical interval index collision");
            this.nodeIndex[address] = t;
            count++;
            if (t.left) {
                visit(t.left);
                visit(t.right);
            }
        };
        visit(this.a.tree);
        this.indexInfo = {
            reference_slots: this.nodeIndex.length,
            live_references: count,
            construction_address_steps: count,
            construction_reference_writes: this.nodeIndex.length + count
        };
        return this.indexInfo;
    }
    nodeAt(lo, hi) {
        if (!this.nodeIndex) throw Error("Interval index has not been constructed");
        const node = this.nodeIndex[this.intervalAddress(lo, hi)];
        if (!node || node.lo !== lo || node.hi !== hi) throw Error("Unknown canonical interval");
        return node;
    }
    add(x, y) {
        return this.a.algebra === "bool" ? Number(Boolean(x || y)) : (x + y) % 3
    }
    mul(x, y) {
        return this.a.algebra === "bool" ? Number(Boolean(x && y)) : (x * y) % 3
    }
    vertex(v) {
        if (!Number.isInteger(v) || v < 0 || v >= this.n) throw Error("Invalid vertex index");
        return v
    }
    mm(a, b, c) {
        const out = Array.from({
            length: this.w
        }, () => Array(this.w).fill(0));
        c.scalar_writes += this.w * this.w;
        for (let i = 0; i < this.w; i++)
            for (let j = 0; j < this.w; j++) {
                let t = 0;
                for (let k = 0; k < this.w; k++) {
                    c.scalar_reads += 2;
                    c.muls++;
                    c.adds++;
                    t = this.add(t, this.mul(a[i][k], b[k][j]));
                }
                out[i][j] = t;
                c.scalar_writes++;
            }
        return out
    }
    row(v, m, c, predecessors = false) {
        const out = Array(this.w).fill(0),
            pred = predecessors ? Array(this.w).fill(null) : [];
        c.scalar_writes += this.w + (predecessors ? this.w : 0);
        for (let j = 0; j < this.w; j++) {
            let t = 0,
                k = null;
            for (let i = 0; i < this.w; i++) {
                c.scalar_reads += 2;
                c.muls++;
                c.adds++;
                const term = this.mul(v[i], m[i][j]);
                t = this.add(t, term);
                if (predecessors && k === null && term) k = i;
            }
            out[j] = t;
            c.scalar_writes++;
            if (predecessors) {
                pred[j] = k;
                c.scalar_writes++;
            }
        }
        return [out, pred]
    }
    column(m, v, c) {
        const out = Array(this.w).fill(0);
        c.scalar_writes += this.w;
        for (let i = 0; i < this.w; i++) {
            let t = 0;
            for (let j = 0; j < this.w; j++) {
                c.scalar_reads += 2;
                c.muls++;
                c.adds++;
                t = this.add(t, this.mul(m[i][j], v[j]));
            }
            out[i] = t;
            c.scalar_writes++;
        }
        return out
    }
    leaf(j, c) {
        const m = Array.from({
            length: this.w
        }, () => Array(this.w).fill(0));
        c.scalar_writes += this.w * this.w;
        for (let p = 1; p < this.w; p++) {
            m[p][p - 1] = 1;
            c.scalar_writes++;
        }
        for (let p = 0; p < this.w; p++) {
            c.scalar_reads += 2;
            c.muls++;
            m[p][this.w - 1] = this.mul(this.a.gates[j], this.a.incoming[j][p]);
            c.scalar_writes++;
        }
        return m
    }
    boolUpdate(node, j, c, changed) {
        c.address_steps++;
        if (node.hi === node.lo + 1) node.matrix = this.leaf(j, c);
        else {
            this.boolUpdate(j < node.left.hi ? node.left : node.right, j, c, changed);
            c.card_reads += 2;
            node.matrix = this.mm(node.left.matrix, node.right.matrix, c);
        }
        c.card_writes++;
        changed.push([node.lo, node.hi]);
    }
    outerAdd(m, u, v, c) {
        for (let i = 0; i < this.w; i++)
            for (let j = 0; j < this.w; j++) {
                c.scalar_reads += 3;
                c.muls++;
                c.adds++;
                m[i][j] = (m[i][j] + u[i] * v[j]) % 3;
                c.scalar_writes++;
            }
    }
    fieldUpdate(node, j, u, v, c, changed) {
        c.address_steps++;
        if (node.hi > node.lo + 1) {
            if (j < node.left.hi) {
                [u, v] = this.fieldUpdate(node.left, j, u, v, c, changed);
                c.card_reads++;
                [v] = this.row(v, node.right.matrix, c);
            } else {
                [u, v] = this.fieldUpdate(node.right, j, u, v, c, changed);
                c.card_reads++;
                u = this.column(node.left.matrix, u, c);
            }
        }
        this.outerAdd(node.matrix, u, v, c);
        this.audit.details.push({
            interval: [node.lo, node.hi],
            delta_column: u.slice(),
            delta_row: v.slice()
        });
        c.card_writes++;
        changed.push([node.lo, node.hi]);
        return [u, v];
    }
    set_gate(vertex, value) {
        const j = this.vertex(vertex);
        if (!Number.isInteger(value) || ![0, 1].includes(value)) throw Error("Gate value must be 0 or 1");
        if (!this.a.editable[j]) throw Error("This gate is fixed by the intervention contract");
        this.audit = {
            steps: [],
            details: [],
            pivots: []
        };
        const c = cost();
        c.scalar_reads = 2;
        c.address_steps = 1;
        const old = this.a.gates[j],
            changed = [];
        if (old !== value) {
            this.a.gates[j] = value;
            c.scalar_writes++;
            if (j > 0) {
                if (this.a.algebra === "bool") this.boolUpdate(this.a.tree, j, c, changed);
                else {
                    const d = (value - old + 3) % 3;
                    c.adds++;
                    const u = this.a.incoming[j].map(x => (d * x) % 3),
                        v = Array(this.w).fill(0);
                    v[this.w - 1] = 1;
                    c.scalar_reads += this.w;
                    c.muls += this.w;
                    c.scalar_writes += 2 * this.w + 1;
                    this.fieldUpdate(this.a.tree, j, u, v, c, changed);
                }
            }
        }
        return {
            op: "set",
            vertex: j,
            value,
            old,
            changed: old !== value,
            changed_intervals: changed,
            cost: c
        };
    }
    cover(node, lo, hi, out, c) {
        c.address_steps++;
        if (hi <= node.lo || node.hi <= lo) return;
        if (lo <= node.lo && node.hi <= hi) {
            out.push(node);
            return;
        }
        this.cover(node.left, lo, hi, out, c);
        this.cover(node.right, lo, hi, out, c);
    }
    expand(node, i, j, edges, c) {
        c.card_reads++;
        c.scalar_reads++;
        if (node.matrix[i][j] !== 1) throw Error("Invalid positive Boolean card");
        if (node.hi === node.lo + 1) {
            const t = node.lo;
            if (i > 0 && j === i - 1) {
                this.audit.pivots.push({
                    interval: [t, t + 1],
                    kind: "register-shift",
                    vertex: t - this.w + i,
                    from_register: i,
                    to_register: j
                });
                return;
            }
            if (j !== this.w - 1) throw Error("Invalid leaf transition");
            const s = t - this.w + i;
            c.scalar_reads += 2;
            if (s < 0 || !this.a.incoming[t][i] || !this.a.gates[t]) throw Error("Leaf does not certify an enabled native edge");
            edges.push([s, t]);
            this.audit.pivots.push({
                interval: [t, t + 1],
                kind: "native-edge",
                from: s,
                to: t
            });
            return;
        }
        c.card_reads += 2;
        for (let k = 0; k < this.w; k++) {
            c.scalar_reads += 2;
            c.muls++;
            if (node.left.matrix[i][k] && node.right.matrix[k][j]) {
                this.audit.pivots.push({
                    interval: [node.lo, node.hi],
                    kind: "product-pivot",
                    row: i,
                    pivot: k,
                    column: j
                });
                this.expand(node.left, i, k, edges, c);
                this.expand(node.right, k, j, edges, c);
                return;
            }
        }
        throw Error("Positive card has no pivot");
    }
    recurrence(a, b, c) {
        if (a > b) return {
            kind: "topological-order",
            from: a,
            to: b
        };
        const values = [this.a.gates[a]];
        c.scalar_reads++;
        c.scalar_writes++;
        this.audit.details.push({
            vertex: a,
            seed: true,
            value: values[0],
            gate: this.a.gates[a],
            terms: []
        });
        for (let j = a + 1; j <= b; j++) {
            let t = 0;
            const terms = [];
            for (let p = 0; p < this.w; p++) {
                const i = j - this.w + p;
                if (a <= i && i < j) {
                    c.scalar_reads += 2;
                    c.muls++;
                    c.adds++;
                    const coefficient = this.a.incoming[j][p],
                        value = values[i - a],
                        product = this.mul(coefficient, value);
                    t = this.add(t, product);
                    terms.push({
                        from: i,
                        coefficient,
                        value,
                        product
                    });
                }
            }
            c.scalar_reads++;
            c.muls++;
            c.scalar_writes++;
            const value = this.mul(this.a.gates[j], t);
            values.push(value);
            this.audit.details.push({
                vertex: j,
                gate: this.a.gates[j],
                terms,
                sum: t,
                value
            });
        }
        c.output_items += values.length;
        return {
            kind: "native-recurrence",
            from: a,
            to: b,
            values
        };
    }
    query(a, b, evidence = false) {
        a = this.vertex(a);
        b = this.vertex(b);
        if (typeof evidence !== "boolean") throw Error("Evidence flag must be Boolean");
        this.audit = {
            steps: [],
            details: [],
            pivots: []
        };
        const c = cost();
        c.address_steps = 2;
        c.output_items = 1;
        const cards = [],
            preds = [];
        let answer;
        if (a > b) answer = 0;
        else if (a === b) {
            answer = this.a.gates[a];
            c.scalar_reads++;
        } else {
            this.cover(this.a.tree, a + 1, b + 1, cards, c);
            let v = Array(this.w).fill(0);
            v[this.w - 1] = this.a.gates[a];
            c.scalar_reads++;
            c.scalar_writes += this.w + 1;
            for (const card of cards) {
                c.card_reads++;
                const before = v.slice();
                let pred;
                [v, pred] = this.row(v, card.matrix, c, evidence && this.a.algebra === "bool");
                this.audit.steps.push({
                    interval: [card.lo, card.hi],
                    before,
                    after: v.slice()
                });
                if (evidence && this.a.algebra === "bool") preds.push(pred);
            }
            answer = v[this.w - 1];
            c.scalar_reads++;
        }
        const record = {
            op: "query",
            from: a,
            to: b,
            evidence,
            answer,
            range_cards: cards.map(x => [x.lo, x.hi])
        };
        const query_cost = {
            ...c
        };
        if (evidence) {
            if (this.a.algebra === "bool" && answer) {
                const path = [a];
                if (a < b) {
                    const selected = [];
                    let j = this.w - 1;
                    for (let z = cards.length - 1; z >= 0; z--) {
                        const i = preds[z][j];
                        c.scalar_reads++;
                        if (i === null) throw Error("Missing Boolean predecessor");
                        selected.push([cards[z], i, j]);
                        j = i;
                    }
                    if (j !== this.w - 1) throw Error("Unseeded starting register");
                    const edges = [];
                    for (let z = selected.length - 1; z >= 0; z--) this.expand(...selected[z], edges, c);
                    for (const [i, j] of edges) {
                        if (path[path.length - 1] !== i) throw Error("Discontinuous native route");
                        path.push(j);
                    }
                    if (path[path.length - 1] !== b) throw Error("Incorrect route endpoint");
                }
                c.output_items += path.length;
                record.path = path;
            } else record.trace = this.recurrence(a, b, c);
        }
        record.query_cost = query_cost;
        record.evidence_cost = Object.fromEntries(Object.entries(c).map(([k, v]) => [k, v - query_cost[k]]));
        record.cost = c;
        return record;
    }
}

function reference(artifact, a, b) {
    if (a > b) return 0;
    const e = new Engine(artifact, false),
        v = Array(e.n).fill(0);
    v[a] = artifact.gates[a];
    for (let j = a + 1; j <= b; j++) {
        let t = 0;
        for (let p = 0; p < e.w; p++) {
            const i = j - e.w + p;
            if (i >= a) t = e.add(t, e.mul(artifact.incoming[j][p], v[i]));
        }
        v[j] = e.mul(artifact.gates[j], t);
    }
    return v[b];
}

function verify(artifact) {
    const e = new Engine(artifact, false);
    if (!Number.isInteger(e.w) || e.w < 1 || !e.n) throw Error("Invalid dimensions");
    const limit = artifact.algebra === "bool" ? 2 : 3;
    for (let j = 0; j < e.n; j++) {
        if (![0, 1].includes(artifact.gates[j]) || typeof artifact.editable[j] !== "boolean") throw Error("Invalid gate data");
        if (artifact.incoming[j].length !== e.w) throw Error("Invalid coefficient row");
        for (let p = 0; p < e.w; p++) {
            const v = artifact.incoming[j][p];
            if (!Number.isInteger(v) || v < 0 || v >= limit || (j - e.w + p < 0 && v !== 0)) throw Error("Invalid coefficient");
        }
    }
    let nodes = 0;
    const c = cost();

    function walk(t, lo, hi) {
        if (!t || t.lo !== lo || t.hi !== hi) throw Error("Invalid interval tree");
        nodes++;
        c.address_steps++;
        let expected;
        if (hi === lo + 1) {
            if (t.left !== null || t.right !== null) throw Error("Leaf has children");
            expected = e.leaf(lo, c);
        } else {
            const mid = Math.floor((lo + hi) / 2);
            c.card_reads += 2;
            expected = e.mm(walk(t.left, lo, mid), walk(t.right, mid, hi), c);
        }
        c.scalar_reads += 2 * e.w * e.w;
        if (JSON.stringify(t.matrix) !== JSON.stringify(expected)) throw Error("Incorrect interval matrix [" + lo + "," + hi + ")");
        return expected;
    }
    if (e.n > 1) walk(artifact.tree, 1, e.n);
    else if (artifact.tree !== null) throw Error("Unexpected tree");
    return {
        ok: true,
        nodes,
        vertices: e.n,
        width: e.w,
        cost: c
    };
}
globalThis.Interventions = {
    Engine,
    reference,
    verify
};

if (typeof document !== "undefined") {
    const $ = id => document.getElementById(id),
        esc = x => String(x).replace(/[&<>\"]/g, c => ({
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;"
        } [c]));
    const bytes = x => new TextEncoder().encode(x).length;
    const sourceCards = JSON.parse(document.getElementById("source-cards").textContent);
    const retained = new Engine(sourceCards, false);
    let last = null,
        lastPaint = {
            matrix_marks: 0,
            gate_marks: 0,
            output_bytes: 0
        },
        touched = [],
        used = [];
    const engine = () => retained,
        key = (l, h) => l + "-" + h,
        interval = (l, h) => "[" + l + "," + h + ")",
        reg = i => i < 0 ? "0@" + i : String(i);

    function nodes(t, out = []) {
        if (t) {
            out.push(t);
            if (t.left) {
                nodes(t.left, out);
                nodes(t.right, out);
            }
        }
        return out;
    }

    function showCosts(c, q = null, ev = null) {
        const names = {
            scalar_reads: "Scalar reads",
            scalar_writes: "Scalar writes",
            adds: "Adds / ORs",
            muls: "Multiplies / ANDs",
            card_reads: "Card reads",
            card_writes: "Card writes",
            address_steps: "Address steps",
            source_reads: "Original-source reads",
            output_items: "Result / evidence items"
        };
        $("costs").innerHTML = Object.entries(names).map(([k, v]) => '<div class="cost"><strong>' + c[k] + '</strong><span>' + v + '</span>' + (q ? '<div class="small muted">query ' + q[k] + ' + evidence ' + ev[k] + '</div>' : '') + '</div>').join("");
    }

    function nativeFigure(e) {
        const dx = 100,
            x = i => 55 + i * dx,
            y = 160,
            sw = Math.max(700, 110 + (e.n - 1) * dx);
        let s = '<svg viewBox="0 0 ' + sw + ' 250" role="img" aria-label="Retained directed coefficients"><defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="#9cabb3"/></marker></defs>';
        for (let j = 0; j < e.n; j++)
            for (let p = 0; p < e.w; p++) {
                const i = j - e.w + p,
                    c = e.a.incoming[j][p];
                if (i < 0 || !c) continue;
                const apex = y - 28 - (j - i) * 30;
                s += '<path class="edge" marker-end="url(#arrow)" d="M ' + (x(i) + 12) + ' ' + (y - 9) + ' Q ' + ((x(i) + x(j)) / 2) + ' ' + apex + ' ' + (x(j) - 14) + ' ' + (y - 10) + '"/>';
                if (e.a.algebra === "f3") s += '<text class="edge-label" x="' + ((x(i) + x(j)) / 2) + '" y="' + ((y + apex) / 2 - 7) + '">' + c + '</text>';
            }
        for (let i = 0; i < e.n; i++) s += '<g id="vertex-' + i + '" class="vertex ' + (e.a.gates[i] ? "" : "disabled") + '"><circle cx="' + x(i) + '" cy="' + y + '" r="18"/><text class="number" x="' + x(i) + '" y="' + (y + 5) + '">' + i + '</text><path class="strike" d="M ' + (x(i) - 13) + ' ' + (y + 13) + ' L ' + (x(i) + 13) + ' ' + (y - 13) + '"/><text x="' + x(i) + '" y="' + (y + 44) + '">' + esc(e.a.labels[i]) + '</text><text id="gate-svg-' + i + '" x="' + x(i) + '" y="' + (y + 64) + '">m=' + e.a.gates[i] + '</text></g>';
        return s + '</svg>';
    }

    function matrixCard(t, e) {
        let s = '<article id="card-' + key(t.lo, t.hi) + '" class="card"><div class="card-head"><strong>' + interval(t.lo, t.hi) + '</strong><span class="small muted">' + (t.left ? "product" : "leaf T" + t.lo) + '</span></div><table class="matrix"><thead><tr><th>from ↓ / to →</th>';
        for (let j = 0; j < e.w; j++) s += '<th>' + reg(t.hi - e.w + j) + '</th>';
        s += '</tr></thead><tbody>';
        for (let i = 0; i < e.w; i++) {
            s += '<tr><th>' + reg(t.lo - e.w + i) + '</th>';
            for (let j = 0; j < e.w; j++) s += '<td id="cell-' + key(t.lo, t.hi) + '-' + i + '-' + j + '" class="' + (t.matrix[i][j] === 0 ? "zero" : "") + '">' + t.matrix[i][j] + '</td>';
            s += '</tr>';
        }
        s += '</tbody></table><div class="refs">';
        if (t.left) s += 'Read <a href="#card-' + key(t.left.lo, t.left.hi) + '">' + interval(t.left.lo, t.left.hi) + '</a> × <a href="#card-' + key(t.right.lo, t.right.hi) + '">' + interval(t.right.lo, t.right.hi) + '</a>';
        else s += 'Last column: mask m' + t.lo + ' × incoming coefficients.';
        return s + '</div></article>';
    }

    function clearMarks() {
        for (const k of touched) $("card-" + k)?.classList.remove("touched");
        for (const k of used) $("card-" + k)?.classList.remove("used");
        touched = [];
        used = [];
    }

    function patch(r) {
        const e = engine();
        clearMarks();
        let writes = 0;
        for (const [lo, hi] of r.changed_intervals) {
            const t = e.nodeAt(lo, hi),
                k = key(lo, hi);
            for (let i = 0; i < e.w; i++)
                for (let j = 0; j < e.w; j++) {
                    const td = $("cell-" + k + "-" + i + "-" + j);
                    td.textContent = t.matrix[i][j];
                    td.classList.toggle("zero", t.matrix[i][j] === 0);
                    writes++;
                }
            $("card-" + k).classList.add("touched");
            touched.push(k);
        }
        $("vertex-" + r.vertex).classList.toggle("disabled", !r.value);
        $("gate-svg-" + r.vertex).textContent = "m=" + r.value;
        $("gate-label-" + r.vertex).classList.toggle("off", !r.value);
        $("gate-" + r.vertex).checked = Boolean(r.value);
        return {
            matrix_marks: writes,
            gate_marks: r.changed ? 1 : 0,
            interval_index_reads: r.changed_intervals.length
        };
    }

    function rowSteps(r) {
        const e = engine();
        if (r.op === "set") {
            if (!r.changed) return "The gate already has that value. No matrix card changes.";
            if (r.vertex === 0) return "Gate 0 changes the seed of queries starting at vertex 0. No transfer leaf is assigned to vertex 0.";
            let s = "Set m" + r.vertex + " = " + r.value + ".\nRewrite " + r.changed_intervals.map(x => interval(...x)).join(" → ") + ".";
            if (e.a.algebra === "f3")
                for (const d of e.audit.details) s += "\n" + interval(...d.interval) + ": add column " + JSON.stringify(d.delta_column) + " × row " + JSON.stringify(d.delta_row);
            else s += "\nAt each parent, recompute every matrix entry by OR of the w AND terms.";
            return s;
        }
        if (r.from > r.to) return "The target precedes the source in the native topological order. Answer 0.";
        if (r.from === r.to) return "Reflexive endpoint query: read m" + r.from + " = " + r.answer + ".";
        return e.audit.steps.map(x => JSON.stringify(x.before) + " × P" + interval(...x.interval) + " = " + JSON.stringify(x.after)).join("\n") + "\nRead the last coordinate: " + r.answer + ".";
    }

    function evidenceText(r) {
        const e = engine();
        if (r.op !== "query" || !r.evidence) return "No evidence requested for this operation.";
        if (r.path) {
            let s = "Native path:\n" + r.path.map(i => i + ":" + e.a.labels[i]).join(" → ") + "\n\nCheck each vertex mask is 1 and each consecutive ordered pair is a retained native edge.\n\nTransfer derivation (register shifts are omitted from the native path):";
            for (const p of e.audit.pivots) {
                if (p.kind === "product-pivot") s += "\nP" + interval(...p.interval) + "[" + p.row + "," + p.column + "]: choose pivot " + p.pivot;
                else if (p.kind === "register-shift") s += "\nT" + p.interval[0] + ": shift register " + p.from_register + " to " + p.to_register + ", same native vertex " + p.vertex;
                else s += "\nT" + p.interval[0] + ": native edge " + p.from + " → " + p.to;
            }
            return s;
        }
        if (r.trace.kind === "topological-order") return "The declared order permits only edges i→j with i<j. There is no route from " + r.from + " to " + r.to + ".";
        const plus = e.a.algebra === "bool" ? " OR " : " + ",
            times = e.a.algebra === "bool" ? " AND " : " · ";
        return e.audit.details.map(d => d.seed ? "f(" + d.vertex + ") = m" + d.vertex + " = " + d.value + " (seed)" : "f(" + d.vertex + ") = " + d.gate + times + "(" + (d.terms.map(t => t.coefficient + times + t.value + " [from " + t.from + "]").join(plus) || "0") + ") = " + d.value + (e.a.algebra === "f3" ? " mod 3" : "")).join("\n") + (e.a.algebra === "f3" ? "\n\nThis checks the coefficient, including cancellation. Dependency-path existence is not a field-value certificate." : "\n\nThe final value is 0; every incoming contribution was accounted for.");
    }

    function displayRecord(r, paint = {
        matrix_marks: 0,
        gate_marks: 0
    }) {
        last = r;
        const rs = JSON.stringify(r, null, 2),
            steps = rowSteps(r),
            ev = evidenceText(r);
        $("record").textContent = rs;
        $("reading-steps").textContent = steps;
        $("evidence-text").textContent = ev;
        showCosts(r.cost, r.query_cost || null, r.evidence_cost || null);
        lastPaint = {
            ...paint,
            output_bytes: bytes(rs) + bytes(steps) + bytes(ev)
        };
        $("render-cost").textContent = "Separate display work: " + paint.matrix_marks + " matrix-cell marks written; " + paint.gate_marks + " gate mark changed; " + (paint.interval_index_reads || 0) + " direct interval-index reads; " + lastPaint.output_bytes + " UTF-8 bytes of last-record/calculation/evidence text. Constant-size controls and cost labels are also repainted.";
        $("export-status").textContent = "Only this operation is retained. Exporting the full current state performs separate serialization.";
    }

    function toggle(j, v) {
        try {
            const r = engine().set_gate(j, v);
            displayRecord(r, patch(r));
            $("answer").textContent = "State changed.";
            $("check-status").textContent = "The gate assignment changed; a full retained-card check can be requested separately.";
            $("status").textContent = "Run the selected query against the new gate assignment.";
        } catch (err) {
            $("status").textContent = err.message;
        }
    }

    function query() {
        try {
            const e = engine(),
                r = e.query(Number($("from").value), Number($("to").value), $("with-evidence").checked);
            for (const k of used) $("card-" + k)?.classList.remove("used");
            used = r.range_cards.map(x => key(...x));
            for (const k of used) $("card-" + k).classList.add("used");
            displayRecord(r);
            $("answer").textContent = e.a.algebra === "bool" ? (r.answer ? "Reachable" : "Not reachable") : "Coefficient = " + r.answer + " in F₃";
            $("status").textContent = "Endpoint " + r.from + ":" + e.a.labels[r.from] + " → " + r.to + ":" + e.a.labels[r.to] + ". " + (r.evidence ? "Evidence shown below." : "Decision / coefficient only; evidence was not requested.");
        } catch (err) {
            $("status").textContent = err.message;
        }
    }

    function mount() {
        last = null;
        lastPaint = {
            matrix_marks: 0,
            gate_marks: 0,
            output_bytes: 0
        };
        touched = [];
        used = [];
        $("check-status").textContent = "A full invariant check is optional and separate from an edit or query.";
        const e = engine();
        e.prepareIndex();
        $("input-description").textContent = e.n + " named vertices · band width " + e.w + " · " + (e.a.algebra === "bool" ? "Boolean OR/AND arithmetic" : "modulo-three addition/multiplication; 2 = −1");
        $("native-figure").innerHTML = nativeFigure(e);
        $("gates").innerHTML = e.a.labels.map((name, j) => '<label id="gate-label-' + j + '" class="gate ' + (!e.a.gates[j] ? "off " : "") + (!e.a.editable[j] ? "locked" : "") + '"><input id="gate-' + j + '" type="checkbox" ' + (e.a.gates[j] ? "checked " : "") + (!e.a.editable[j] ? "disabled " : "") + '>' + j + ': ' + esc(name) + (!e.a.editable[j] ? " · fixed" : "") + '</label>').join("");
        e.a.labels.forEach((_, j) => $("gate-" + j).addEventListener("change", ev => toggle(j, Number(ev.target.checked))));
        $("coefficients").innerHTML = '<thead><tr><th>Target j</th><th>Ordered source slots j−w,…,j−1</th><th>Coefficients</th></tr></thead><tbody>' + e.a.labels.map((name, j) => '<tr><td>' + j + ': ' + esc(name) + '</td><td>' + Array.from({
            length: e.w
        }, (_, p) => reg(j - e.w + p)).join(", ") + '</td><td class="mono">' + e.a.incoming[j].join(", ") + '</td></tr>').join("") + '</tbody>';
        const options = e.a.labels.map((name, j) => '<option value="' + j + '">' + j + ': ' + esc(name) + '</option>').join("");
        $("from").innerHTML = options;
        $("to").innerHTML = options;
        $("from").value = 0;
        $("to").value = e.n - 1;
        $("cards").innerHTML = nodes(e.a.tree).map(t => matrixCard(t, e)).join("");
        showCosts(cost());
        $("answer").textContent = "Choose a query.";
        $("status").textContent = "The endpoint selectors and editable masks remain available after construction.";
        $("record").textContent = "No operation yet.";
        $("reading-steps").textContent = "No calculation yet.";
        $("evidence-text").textContent = "Enable evidence to request a native certificate.";
        $("render-cost").textContent = "Initial matrix and coefficient layout is a full display construction, separate from later operations.";
        const count = nodes(e.a.tree).length,
            artifactBytes = bytes(JSON.stringify(e.a));
        $("storage").textContent = "Retained artifact: " + artifactBytes.toLocaleString() + " bytes; " + (e.n * e.w) + " retained incoming coefficients, " + e.n + " gates, " + e.n + " editability flags, " + count + " cached matrices with " + (count * e.w * e.w) + " entries, plus labels and interval indices. The selected view also retains " + e.indexInfo.reference_slots + " direct-address reference slots (" + e.indexInfo.live_references + " live node references); constructing that index once uses " + e.indexInfo.construction_address_steps + " node visits and " + e.indexInfo.construction_reference_writes + " reference writes. Each slot is an address-sized word; interval lookup is constant-time. The visible cards repeat those " + (count * e.w * e.w) + " scalar entries in DOM text. Last-operation storage is bounded by the size of one displayed calculation/evidence, not the number of edits.";
    }
    $("check-cards").addEventListener("click", () => {
        try {
            const r = verify(engine().a);
            $("check-status").textContent = "Full retained-state check passed: " + r.nodes + " interval cards; " + r.cost.scalar_reads + " scalar reads, " + r.cost.adds + " additions/ORs, " + r.cost.muls + " multiplications/ANDs; 0 original-source reads. This O(N w³) verification is separate from editing.";
        } catch (err) {
            $("check-status").textContent = "Check failed: " + err.message;
        }
    });
    $("query").addEventListener("click", query);
    $("export").addEventListener("click", () => {
        const body = JSON.stringify({
                schema: "interventions.snapshot/1",
                artifact: engine().a,
                last_operation: last,
                display_work: lastPaint
            }, null, 2) + "\n",
            blob = new Blob([body], {
                type: "application/json"
            }),
            url = URL.createObjectURL(blob),
            a = document.createElement("a");
        a.href = url;
        a.download = "interventions-" + engine().a.algebra + "-snapshot.json";
        a.click();
        URL.revokeObjectURL(url);
        $("export-status").textContent = "Serialized " + bytes(body).toLocaleString() + " bytes for this export. This O(artifact + last-operation size) action is separate from edit/query counts; it reads no original source.";
    });
    mount();
}
