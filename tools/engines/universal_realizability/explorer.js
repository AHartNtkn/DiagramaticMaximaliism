/* Q83 finite-fragment explorer. No network, libraries, or doctrine-name dispatch. */
"use strict";

(() => {
    const SVG_NS = "http://www.w3.org/2000/svg";
    const own = (record, key) => Object.prototype.hasOwnProperty.call(record, key);
    const dictionary = () => Object.create(null);
    const need = (condition, message) => { if (!condition) throw new Error(message); };
    const integer = value => {
        need(typeof value === "number" && Number.isSafeInteger(value), "a safe integer index or cardinality is required");
        return value;
    };
    const outputInteger = value => value <= BigInt(Number.MAX_SAFE_INTEGER) && value >= BigInt(Number.MIN_SAFE_INTEGER) ? Number(value) : value;

    // JSON.parse would round large integer tokens before a reviver could repair
    // them. This parser retains those tokens as BigInt and rejects decimal input.
    function parseJSON(text) {
        need(typeof text === "string", "JSON input must be text");
        let position = 0;
        const whitespace = () => { while (position < text.length && " \t\r\n".includes(text[position])) position += 1; };
        function string() {
            const start = position++;
            while (position < text.length) {
                const character = text[position++];
                if (character === "\\") position += 1;
                else if (character === '"') return JSON.parse(text.slice(start, position));
            }
            throw new Error("unterminated JSON string");
        }
        function value() {
            whitespace();
            if (text[position] === '"') return string();
            if (text[position] === "[") {
                position += 1;
                const result = [];
                whitespace();
                if (text[position] === "]") { position += 1; return result; }
                while (true) {
                    result.push(value());
                    whitespace();
                    if (text[position] === "]") { position += 1; return result; }
                    need(text[position++] === ",", "expected JSON array delimiter");
                }
            }
            if (text[position] === "{") {
                position += 1;
                const result = dictionary();
                whitespace();
                if (text[position] === "}") { position += 1; return result; }
                while (true) {
                    whitespace();
                    need(text[position] === '"', "expected JSON property name");
                    const key = string();
                    need(!own(result, key), "duplicate JSON property: " + key);
                    whitespace();
                    need(text[position++] === ":", "expected JSON property separator");
                    result[key] = value();
                    whitespace();
                    if (text[position] === "}") { position += 1; return result; }
                    need(text[position++] === ",", "expected JSON record delimiter");
                }
            }
            for (const [literal, result] of [["true", true], ["false", false], ["null", null]]) {
                if (text.startsWith(literal, position)) { position += literal.length; return result; }
            }
            const match = /^-?(?:0|[1-9][0-9]*)/.exec(text.slice(position));
            need(match !== null, "expected exact JSON value at position " + position);
            position += match[0].length;
            return outputInteger(BigInt(match[0]));
        }
        const result = value();
        whitespace();
        need(position === text.length, "unexpected JSON suffix or nonintegral numeric token");
        return result;
    }

    function gcd(a, b) {
        a = a < 0n ? -a : a;
        b = b < 0n ? -b : b;
        while (b) [a, b] = [b, a % b];
        return a;
    }

    class Rational {
        constructor(numerator, denominator = 1n) {
            need(denominator !== 0n, "zero rational denominator");
            if (denominator < 0n) { numerator = -numerator; denominator = -denominator; }
            const divisor = gcd(numerator, denominator);
            this.n = numerator / divisor;
            this.d = denominator / divisor;
        }
        add(other) { return new Rational(this.n * other.d + other.n * this.d, this.d * other.d); }
        sub(other) { return new Rational(this.n * other.d - other.n * this.d, this.d * other.d); }
        mul(other) { return new Rational(this.n * other.n, this.d * other.d); }
        div(other) { return new Rational(this.n * other.d, this.d * other.n); }
        abs() { return new Rational(this.n < 0n ? -this.n : this.n, this.d); }
        compare(other) { const difference = this.n * other.d - other.n * this.d; return difference < 0n ? -1 : difference > 0n ? 1 : 0; }
        floor() { return this.n >= 0n ? this.n / this.d : -((-this.n + this.d - 1n) / this.d); }
        toString() { return this.d === 1n ? String(this.n) : `${this.n}/${this.d}`; }
    }

    function rational(value) {
        if (value instanceof Rational) return value;
        if (typeof value === "bigint") return new Rational(value);
        if (typeof value === "number") { integer(value); return new Rational(BigInt(value)); }
        need(typeof value === "string" && /^[+-]?[0-9]+(?:\/[+-]?[0-9]+)?$/.test(value), "expected integer or rational string");
        const parts = value.split("/");
        return new Rational(BigInt(parts[0]), parts.length === 2 ? BigInt(parts[1]) : 1n);
    }
    const zero = rational(0);
    const one = rational(1);
    const minimum = values => values.reduce((best, value) => best === null || value.compare(best) < 0 ? value : best, null);
    const maximum = values => values.reduce((best, value) => best === null || value.compare(best) > 0 ? value : best, null);
    const format = value => value === null ? null : value.toString();
    const subset = (left, right) => left.every(value => right.includes(value));
    const scalarKey = value => typeof value === "string" ? "string:" + value : "integer:" + rational(value).toString();
    const jsonText = value => JSON.stringify(value, (_, item) => typeof item === "bigint" ? item.toString() : item);

    function checkExactNumbers(value) {
        if (typeof value === "number") integer(value);
        else if (Array.isArray(value)) value.forEach(checkExactNumbers);
        else if (value !== null && typeof value === "object") Object.values(value).forEach(checkExactNumbers);
    }

    function recordIds(records) {
        need(Array.isArray(records), "expected list of records");
        const names = records.map(record => record.id);
        need(names.every(name => typeof name === "string" && name.length > 0), "nonempty record IDs required");
        need(new Set(names).size === names.length, "duplicate record IDs");
        return names;
    }

    function* assignments(sizes, prefix = []) {
        if (prefix.length === sizes.length) { yield prefix.slice(); return; }
        for (let value = 0; value < sizes[prefix.length]; value += 1) {
            prefix.push(value);
            yield* assignments(sizes, prefix);
            prefix.pop();
        }
    }

    function validateMedium(medium) {
        need(medium.sorts && typeof medium.sorts === "object" && !Array.isArray(medium.sorts) && Object.keys(medium.sorts).length > 0, "nonempty sort dictionary required");
        for (const [name, size] of Object.entries(medium.sorts)) need(name.length > 0 && integer(size) > 0, "positive sort size required");
        need(medium.operations && typeof medium.operations === "object" && !Array.isArray(medium.operations), "operation dictionary required");
        for (const operation of Object.values(medium.operations)) {
            need(Array.isArray(operation.inputs) && operation.inputs.every(sort => own(medium.sorts, sort)), "unknown input sort");
            need(own(medium.sorts, operation.output), "unknown output sort");
            const size = operation.inputs.reduce((count, sort) => count * medium.sorts[sort], 1);
            need(Array.isArray(operation.table) && operation.table.length === size, "operation table size mismatch");
            need(operation.table.every(value => integer(value) >= 0 && value < medium.sorts[operation.output]), "operation table value out of range");
        }
    }

    function operationValue(medium, name, arguments_) {
        const operation = medium.operations[name];
        need(operation && arguments_.length === operation.inputs.length, "operation arity mismatch");
        let index = 0;
        arguments_.forEach((argument, i) => { index = index * medium.sorts[operation.inputs[i]] + argument; });
        return operation.table[index];
    }

    class UnsupportedOperation extends Error {}
    function termSort(term, variables, medium) {
        need(Array.isArray(term) && term.length > 0, "term must be a nonempty list");
        if (term[0] === "var") {
            need(term.length === 2 && integer(term[1]) >= 0 && term[1] < variables.length, "invalid variable index");
            return variables[term[1]];
        }
        need(term[0] === "op" && term.length >= 2 && typeof term[1] === "string", "unknown term constructor");
        if (!own(medium.operations, term[1])) throw new UnsupportedOperation(term[1]);
        const operation = medium.operations[term[1]];
        need(term.length - 2 === operation.inputs.length, "term arity mismatch");
        term.slice(2).forEach((argument, i) => need(termSort(argument, variables, medium) === operation.inputs[i], "term sort mismatch"));
        return operation.output;
    }

    function termValue(term, environment, medium) {
        return term[0] === "var" ? environment[term[1]] : operationValue(medium, term[1], term.slice(2).map(argument => termValue(argument, environment, medium)));
    }

    function lawSummary(law, medium) {
        need(Array.isArray(law.variables) && law.variables.every(sort => typeof sort === "string"), "law variable sorts required");
        if (!law.variables.every(sort => own(medium.sorts, sort))) return {supported: false, holds: false, counterexample: null};
        try { need(termSort(law.left, law.variables, medium) === termSort(law.right, law.variables, medium), "equation sort mismatch"); }
        catch (error) {
            if (error instanceof UnsupportedOperation) return {supported: false, holds: false, counterexample: null};
            throw error;
        }
        for (const environment of assignments(law.variables.map(sort => medium.sorts[sort]))) {
            if (termValue(law.left, environment, medium) !== termValue(law.right, environment, medium)) return {supported: true, holds: false, counterexample: environment};
        }
        return {supported: true, holds: true, counterexample: null};
    }

    function termOperations(term) {
        return term[0] === "var" ? [] : Array.from(new Set([term[1], ...term.slice(2).flatMap(termOperations)]));
    }

    function morphismSummary(morphism, media, laws, truth) {
        const source = media[morphism.source], target = media[morphism.target];
        need(source && target, "unknown morphism endpoint");
        need(morphism.maps && Object.keys(morphism.maps).length === Object.keys(source.sorts).length && Object.keys(source.sorts).every(sort => own(morphism.maps, sort)), "morphism sort-map inventory mismatch");
        for (const [sort, map] of Object.entries(morphism.maps)) {
            need(own(target.sorts, sort) && Array.isArray(map) && map.length === source.sorts[sort], "morphism map size mismatch");
            need(map.every(value => integer(value) >= 0 && value < target.sorts[sort]), "morphism value out of range");
        }
        const names = morphism.operations === undefined ? Object.keys(source.operations) : morphism.operations;
        need(Array.isArray(names) && new Set(names).size === names.length, "morphism operation list invalid");
        for (const name of names) {
            const a = source.operations[name], b = target.operations[name];
            need(a && b && a.output === b.output && jsonText(a.inputs) === jsonText(b.inputs), "morphism operation signature mismatch");
            for (const environment of assignments(a.inputs.map(sort => source.sorts[sort]))) {
                const left = morphism.maps[a.output][operationValue(source, name, environment)];
                const right = operationValue(target, name, environment.map((value, i) => morphism.maps[a.inputs[i]][value]));
                need(left === right, "declared map is not an algebra homomorphism");
            }
        }
        const injective = Object.values(morphism.maps).every(map => new Set(map).size === map.length);
        const surjective = Object.entries(morphism.maps).every(([sort, map]) => new Set(map).size === target.sorts[sort]);
        const eligible = laws.filter(law => law.variables.every(sort => own(morphism.maps, sort)) && subset([...termOperations(law.left), ...termOperations(law.right)], names)).map(law => law.id);
        for (const law of eligible) {
            need(!(surjective && truth[source.id][law].holds && !truth[target.id][law].holds), "surjective law transfer failed");
            need(!(injective && truth[target.id][law].holds && !truth[source.id][law].holds), "injective law reflection failed");
        }
        return {injective, surjective, eligible_laws: eligible, operation_names: names.slice()};
    }

    function lensSummary(lens) {
        const views = integer(lens.views), get = lens.get, put = lens.put;
        need(views > 0 && Array.isArray(get) && get.length > 0, "invalid lens cardinalities");
        const size = get.length;
        need(get.every(value => integer(value) >= 0 && value < views), "Get value out of range");
        need(Array.isArray(put) && put.length === size && put.every(row => Array.isArray(row) && row.length === views && row.every(value => integer(value) >= 0 && value < size)), "Put table invalid");
        const getPut = get.every((view, state) => put[state][view] === state);
        let putGet = true, putPut = true;
        for (let state = 0; state < size; state += 1) {
            for (let view = 0; view < views; view += 1) {
                putGet = putGet && get[put[state][view]] === view;
                for (let next = 0; next < views; next += 1) putPut = putPut && put[put[state][view]][next] === put[state][next];
            }
        }
        return {get_put: getPut, put_get: putGet, put_put: putPut, lawful: getPut && putGet && putPut, get_injective: new Set(get).size === size};
    }

    function matrix(input, columns) {
        need(Array.isArray(input) && input.every(Array.isArray), "matrix rows required");
        if (columns === undefined) columns = input.length ? input[0].length : 0;
        need(integer(columns) >= 0 && input.every(row => row.length === columns), "matrix shape mismatch");
        return input.map(row => row.map(rational));
    }

    function distance(left, right) {
        return maximum(left.map((value, i) => value.sub(right[i]).abs())) || zero;
    }

    function ceilRoot(value, dimension) {
        let lower = 1n, upper = value;
        while (lower < upper) {
            const middle = (lower + upper) / 2n;
            if (middle ** BigInt(dimension) >= value) upper = middle;
            else lower = middle + 1n;
        }
        return lower;
    }

    function metricSummary(metric) {
        const points = matrix(metric.points), labels = metric.labels, charts = metric.charts;
        need(points.length > 0 && points[0].length > 0, "nonempty positive-dimensional point array required");
        const dimension = points[0].length, count = points.length;
        need(Array.isArray(labels) && Array.isArray(charts) && labels.length === count && charts.length === count, "metric metadata length mismatch");
        need([...labels, ...charts].every(value => typeof value === "string" || typeof value === "bigint" || typeof value === "number" && Number.isSafeInteger(value)), "invalid metric label or chart ID");
        const labelKeys = labels.map(scalarKey), chartKeys = charts.map(scalarKey);
        const local = [], cross = [], targets = [], all = [], conflicts = [];
        for (let i = 0; i < count; i += 1) for (let j = i + 1; j < count; j += 1) {
            const separation = distance(points[i], points[j]);
            all.push(separation);
            if (labelKeys[i] !== labelKeys[j]) {
                targets.push(separation);
                (chartKeys[i] === chartKeys[j] ? local : cross).push(separation);
                if (separation.n === 0n) conflicts.push([i, j]);
            }
        }
        const delta = minimum(targets), diameter = maximum(all) || zero;
        const radius = delta === null ? null : delta.div(rational(2));
        const mu = delta === null ? null : diameter.n === 0n ? zero : radius.div(diameter);
        const targetCount = new Set(labelKeys).size;
        const capacity = delta === null || delta.n === 0n ? null : (diameter.div(delta).floor() + 1n) ** BigInt(dimension);
        const sharpBound = targetCount < 2 ? null : new Rational(1n, 2n * (ceilRoot(BigInt(targetCount), dimension) - 1n));
        const packing = (capacity === null || BigInt(targetCount) <= capacity) && (mu === null || sharpBound === null || mu.compare(sharpBound) <= 0);
        need(packing, "exact coordinate packing inequality failed");
        return {
            dimension, point_count: count, target_count: targetCount, diameter: diameter.toString(),
            delta: format(delta), radius_supremum: format(radius), mu: format(mu),
            local_delta: format(minimum(local)), cross_delta: format(minimum(cross)),
            quotient_conflicts: conflicts, d2_discriminates: conflicts.length === 0,
            packing_capacity: capacity === null ? null : outputInteger(capacity),
            sharp_mu_bound: format(sharpBound), packing_bound_verified: packing,
        };
    }

    const knownPrimes = new Map();
    function prime(value) {
        const parsed = rational(value);
        need(parsed.d === 1n, "integer modulus required");
        const p = parsed.n;
        if (knownPrimes.has(p)) return knownPrimes.get(p);
        let answer = p >= 2n;
        if (answer && p % 2n === 0n) answer = p === 2n;
        else if (answer) for (let divisor = 3n; divisor * divisor <= p; divisor += 2n) if (p % divisor === 0n) { answer = false; break; }
        knownPrimes.set(p, answer);
        return answer;
    }

    function cochainSummary(cochain) {
        need(cochain.direction === "cochain" || cochain.direction === "chain", "chain/cochain direction annotation required");
        need(integer(cochain.degree) >= 0 && ["rational", "integer", "modular"].includes(cochain.kind), "invalid cochain degree or coefficient domain");
        need(Array.isArray(cochain.value), "cochain value must be a vector");
        const value = cochain.value.map(rational), size = value.length;
        const previous = matrix(cochain.previous, cochain.n_previous), next = matrix(cochain.next, size);
        need(previous.length === size, "previous differential row count mismatch");
        if (cochain.kind !== "rational") need([...value, ...previous.flat(), ...next.flat()].every(entry => entry.d === 1n), "integral coefficients required");
        let modulus = null;
        if (cochain.kind === "modular") {
            const declared = cochain.modulus;
            need(typeof declared === "bigint" || typeof declared === "number" && Number.isSafeInteger(declared), "modulus must be an integer Number or BigInt");
            modulus = BigInt(declared);
            need(modulus >= 2n && prime(modulus), "prime coefficient field required");
        }
        const reduce = entry => modulus === null ? entry : new Rational(((entry.n % modulus) + modulus) % modulus);
        const dot = (left, right) => left.reduce((sum, entry, i) => sum.add(entry.mul(right[i])), zero);
        for (const row of next) for (let column = 0; column < cochain.n_previous; column += 1) {
            need(reduce(dot(row, previous.map(entry => entry[column]))).n === 0n, "successive differentials do not compose to zero");
        }
        const defect = next.map(row => reduce(dot(row, value)));
        const closed = defect.every(entry => entry.n === 0n);
        return {direction: cochain.direction, degree: cochain.degree, closed, defect: defect.map(entry => entry.toString()), class_defined: closed, boundary_system: closed ? "cochain:" + cochain.id : null};
    }

    function frontier(rows, selected = []) {
        const choices = rows.filter(row => subset(selected, row.absorption));
        function dominates(left, right) {
            need(left.cost.length === right.cost.length, "cost vectors must have equal arity");
            if ((left.mu === null) !== (right.mu === null)) return false;
            if (!subset(right.absorption, left.absorption)) return false;
            let strict = left.absorption.length > right.absorption.length;
            for (let i = 0; i < left.cost.length; i += 1) {
                const order = rational(left.cost[i]).compare(rational(right.cost[i]));
                if (order > 0) return false;
                strict = strict || order < 0;
            }
            if (left.mu !== null) {
                const order = rational(left.mu).compare(rational(right.mu));
                if (order < 0) return false;
                strict = strict || order > 0;
            }
            if (left.lens_fidelity < right.lens_fidelity) return false;
            return strict || left.lens_fidelity > right.lens_fidelity;
        }
        return choices.filter(row => !choices.some(other => other.id !== row.id && dominates(other, row))).map(row => row.id);
    }

    function summarize(document) {
        checkExactNumbers(document);
        need(document.schema === "q83.substrate/1", "unsupported substrate schema");
        const lawIds = recordIds(document.laws), mediumIds = recordIds(document.media);
        need(mediumIds.length > 0, "at least one medium is required");
        const media = dictionary(), truth = dictionary(), absorption = dictionary(), tiers = dictionary();
        for (const medium of document.media) {
            validateMedium(medium);
            media[medium.id] = medium;
            truth[medium.id] = dictionary();
            tiers[medium.id] = dictionary();
            for (const law of document.laws) truth[medium.id][law.id] = lawSummary(law, medium);
            absorption[medium.id] = lawIds.filter(id => truth[medium.id][id].holds);
            for (const law of lawIds) tiers[medium.id][law] = truth[medium.id][law].holds ? "A" : "U";
        }
        need(Array.isArray(document.queries), "query list required");
        const galois = document.queries.map(query => {
            need(Array.isArray(query) && new Set(query).size === query.length && subset(query, lawIds), "invalid law query");
            const models = mediumIds.filter(id => subset(query, absorption[id]));
            return {input: query.slice(), models, closure: lawIds.filter(law => models.every(id => absorption[id].includes(law))), empty_model_class: models.length === 0};
        });
        const morphisms = dictionary(), cochains = dictionary(), metrics = dictionary(), lenses = dictionary();
        recordIds(document.morphisms || []);
        for (const morphism of document.morphisms || []) morphisms[morphism.id] = morphismSummary(morphism, media, document.laws, truth);
        recordIds(document.cochains || []);
        for (const cochain of document.cochains || []) cochains[cochain.id] = cochainSummary(cochain);
        const rows = [];
        for (const medium of document.media) {
            const metric = own(medium, "metric") ? metricSummary(medium.metric) : null;
            const lens = own(medium, "lens") ? lensSummary(medium.lens) : null;
            metrics[medium.id] = metric;
            lenses[medium.id] = lens;
            const extra = medium.extra_cost || [];
            need(Array.isArray(extra) && extra.every(value => rational(value).n >= 0n), "nonnegative extra-cost vector required");
            rows.push({id: medium.id, absorption: absorption[medium.id].slice(), cost: [...(metric ? [metric.dimension, metric.point_count] : [0, 0]), ...extra].map(value => rational(value).toString()), mu: metric ? metric.mu : null, lens_fidelity: lens && lens.lawful ? 1 : 0});
        }
        need(rows.every(row => row.cost.length === rows[0].cost.length), "cost vectors must have equal arity");
        const pareto = {all: frontier(rows), queries: document.queries.map(query => frontier(rows, query)), scope: "supplied finite media only", rows};
        return {schema: document.schema, law_truth: truth, absorption, tiers, galois, morphisms, cochains, metrics, lenses, pareto};
    }

    // Numeric conversion is restricted to SVG placement. All comparisons and
    // displayed arithmetic values above remain rational/BigInt calculations.
    function plotRatio(value, lower, upper) {
        if (lower.compare(upper) === 0) return 0.5;
        const ratio = value.sub(lower).div(upper.sub(lower));
        return Number(ratio.n * 1000000n / ratio.d) / 1000000;
    }

    function mount(bundle, document) {
        need(bundle.schema === "q83.explorer/1" && Array.isArray(bundle.entries) && bundle.entries.length > 0, "nonempty explorer bundle required");
        const entries = bundle.entries;
        const summaries = entries.map(entry => summarize(entry.document));
        let root = document.getElementById("q83-root");
        if (!root) { root = document.createElement("main"); root.id = "q83-root"; document.body.appendChild(root); }
        root.replaceChildren();

        function element(tag, text = null, attributes = {}) {
            const node = document.createElement(tag);
            if (text !== null) node.textContent = text;
            for (const [key, value] of Object.entries(attributes)) node.setAttribute(key, value);
            return node;
        }
        function svgElement(tag, attributes = {}, text = null) {
            const node = document.createElementNS(SVG_NS, tag);
            for (const [key, value] of Object.entries(attributes)) node.setAttribute(key, value);
            if (text !== null) node.textContent = text;
            return node;
        }
        function paragraph(parent, text, className = "") { parent.appendChild(element("p", text, {class: className})); }
        function table(parent, headers, values) {
            const result = element("table"), head = element("thead"), body = element("tbody"), header = element("tr");
            headers.forEach(value => header.appendChild(element("th", value)));
            head.appendChild(header);
            for (const values_ of values) {
                const row = element("tr");
                values_.forEach(value => row.appendChild(element("td", value === null ? "unavailable" : String(value))));
                body.appendChild(row);
            }
            result.append(head, body);
            const wrapper = element("div", null, {class: "table-scroll"});
            wrapper.appendChild(result);
            parent.appendChild(wrapper);
        }
        function panel(title, id, parent = root) {
            const section = element("section", null, {class: "panel"});
            section.appendChild(element("h2", title));
            const content = element("div", null, {id});
            section.appendChild(content);
            parent.appendChild(section);
            return content;
        }
        function control(label, id, parent) {
            const wrapper = element("label", null, {class: "control"});
            wrapper.appendChild(element("span", label));
            const select = element("select", null, {id});
            wrapper.appendChild(select);
            parent.appendChild(wrapper);
            return select;
        }
        function options(select, items, value, emptyText) {
            select.replaceChildren();
            select.disabled = items.length === 0;
            for (const [key, text] of items.length ? items : [["", emptyText]]) select.appendChild(element("option", text, {value: key}));
            select.value = String(value);
        }
        const yes = value => value ? "yes" : "no";
        const setText = values => values.length ? "{" + values.join(", ") + "}" : "∅";
        const header = element("header", null, {class: "hero"});
        header.appendChild(element("div", "Q83 / FINITE EVIDENCE", {class: "eyebrow"}));
        header.appendChild(element("h1", "Exact fragment explorer"));
        paragraph(header, "Finite laws, exact margins, and declared transformations.", "subtitle");
        paragraph(header, "A/U only · finite candidate frontier · verified fragment. The page recomputes finite algebra, Galois, metric, lens, cochain, and Pareto results with exact BigInt rationals. It does not establish universal doctrine coverage.", "scope");
        root.appendChild(header);
        const controls = element("div", null, {class: "controls"});
        root.appendChild(controls);
        const doctrineSelect = control("Doctrine fixture", "q83-doctrine", controls);
        const querySelect = control("Law query", "q83-query", controls);
        const mediumSelect = control("Medium", "q83-medium", controls);
        const atlasSelect = control("Permutation atlas", "q83-atlas", controls);
        const overview = panel("Selected fixture", "q83-overview");
        const primaryGrid = element("div", null, {class: "grid"}); root.appendChild(primaryGrid);
        const mediumDetails = panel("Absorption & exact invariants", "q83-medium-details", primaryGrid);
        const galoisDetails = panel("Galois query", "q83-galois", primaryGrid);
        const transformationPanel = element("section", null, {class: "panel"});
        transformationPanel.appendChild(element("h2", "Declared algebra homomorphism"));
        const transformationControls = element("div", null, {class: "inline-controls"});
        const morphismSelect = control("From the selected medium", "q83-morphism", transformationControls);
        const applyMorphism = element("button", "Apply to target medium", {id: "q83-apply-morphism", type: "button"});
        transformationControls.appendChild(applyMorphism);
        const transformation = element("div", null, {id: "q83-transformation"});
        transformationPanel.append(transformationControls, transformation);
        root.appendChild(transformationPanel);
        const metricDetails = panel("Metric points & seams", "q83-metric-details");
        const paretoPanel = element("section", null, {class: "panel"});
        paretoPanel.appendChild(element("h2", "Absorption · Cost · Margin"));
        const costSelect = control("Displayed cost coordinate", "q83-cost-axis", paretoPanel);
        const paretoDetails = element("div", null, {id: "q83-pareto"});
        paretoPanel.appendChild(paretoDetails); root.appendChild(paretoPanel);
        const atlasDetails = panel("Permutation descent", "q83-atlas-details");
        const certificateDetails = panel("Cochains & arithmetic certificates", "q83-certificates");

        const state = {entryIndex: 0, queryIndex: 0, mediumId: "", atlasId: "", morphismId: "", costIndex: 0, lastTransition: null};
        const current = () => ({entry: entries[state.entryIndex], doc: entries[state.entryIndex].document, summary: summaries[state.entryIndex]});
        function reset(index) {
            state.entryIndex = index;
            const {doc} = current();
            state.queryIndex = doc.queries.length ? 0 : -1;
            state.mediumId = doc.media[0].id;
            state.atlasId = (doc.atlases || [])[0]?.id || "";
            state.morphismId = "";
            state.costIndex = 0;
            state.lastTransition = null;
        }
        function renderControls() {
            const {doc, summary} = current();
            options(doctrineSelect, entries.map((entry, index) => [index, entry.document.name]), state.entryIndex, "No fixtures");
            options(querySelect, doc.queries.map((query, index) => [index, setText(query)]), state.queryIndex, "No declared queries; all candidates");
            options(mediumSelect, doc.media.map(medium => [medium.id, medium.id]), state.mediumId, "No media");
            options(atlasSelect, (doc.atlases || []).map(atlas => [atlas.id, atlas.id]), state.atlasId, "No declared atlases");
            const outgoing = (doc.morphisms || []).filter(morphism => morphism.source === state.mediumId);
            if (!outgoing.some(morphism => morphism.id === state.morphismId)) state.morphismId = outgoing[0]?.id || "";
            options(morphismSelect, outgoing.map(morphism => [morphism.id, `${morphism.id}: ${morphism.source} → ${morphism.target}`]), state.morphismId, "No outgoing homomorphism");
            applyMorphism.disabled = outgoing.length === 0;
            const count = summary.pareto.rows[0].cost.length;
            options(costSelect, Array.from({length: count}, (_, index) => [index, index === 0 ? "C[0] — coordinate dimension" : index === 1 ? "C[1] — point count" : `C[${index}] — extra cost ${index - 1}`]), state.costIndex, "No cost vector");
        }
        function renderOverview() {
            const {entry, doc} = current();
            overview.replaceChildren();
            overview.appendChild(element("h3", doc.name));
            paragraph(overview, doc.description || "Declarative finite fixture.");
            paragraph(overview, `File: ${entry.file} · ${doc.media.length} media · ${doc.laws.length} laws · ${(doc.morphisms || []).length} declared homomorphisms.`, "muted");
            paragraph(overview, "Python-checked input SHA-256: " + entry.report.input_sha256, "hash");
        }
        function renderMedium() {
            const {doc, summary} = current();
            const medium = doc.media.find(item => item.id === state.mediumId), metric = summary.metrics[medium.id], lens = summary.lenses[medium.id];
            mediumDetails.replaceChildren();
            mediumDetails.appendChild(element("h3", medium.id));
            paragraph(mediumDetails, "Absorbed laws A = " + setText(summary.absorption[medium.id]) + ". U means unabsorbed or unsupported in this finite interpretation.");
            table(mediumDetails, ["Law", "Tier", "Support / counterexample"], doc.laws.map(law => {
                const truth = summary.law_truth[medium.id][law.id];
                return [law.id, summary.tiers[medium.id][law.id], !truth.supported ? "unsupported signature" : truth.holds ? "all finite assignments" : jsonText(truth.counterexample)];
            }));
            if (metric) table(mediumDetails, ["Exact metric quantity", "Value"], [
                ["dimension / point count / targets", `${metric.dimension} / ${metric.point_count} / ${metric.target_count}`],
                ["diameter R", metric.diameter], ["target separation δ", metric.delta], ["radius supremum ρ* = δ/2", metric.radius_supremum],
                ["normalized margin μ = ρ*/R", metric.mu], ["local δ / cross-chart δ", `${metric.local_delta ?? "unavailable"} / ${metric.cross_delta ?? "unavailable"}`],
                ["packing capacity at observed δ", metric.packing_capacity], ["sharp unconstrained μ bound", metric.sharp_mu_bound],
                ["D2 discrimination", yes(metric.d2_discriminates)], ["quotient conflicts", jsonText(metric.quotient_conflicts)],
            ]);
            else paragraph(mediumDetails, "No metric is declared; margin is unavailable.");
            if (lens) table(mediumDetails, ["Finite lens law", "Holds"], [["GetPut", yes(lens.get_put)], ["PutGet", yes(lens.put_get)], ["PutPut", yes(lens.put_put)], ["lawful", yes(lens.lawful)], ["Get injective", yes(lens.get_injective)]]);
            else paragraph(mediumDetails, "No finite lens is declared.", "muted");
        }
        function renderGalois() {
            const {summary} = current();
            galoisDetails.replaceChildren();
            if (state.queryIndex < 0) { paragraph(galoisDetails, "No declared law query. All candidates are eligible for the displayed frontier."); return; }
            const query = summary.galois[state.queryIndex];
            paragraph(galoisDetails, "Input laws: " + setText(query.input));
            paragraph(galoisDetails, "Models in the supplied finite media: " + setText(query.models));
            paragraph(galoisDetails, "Galois closure: " + setText(query.closure));
            if (query.empty_model_class) paragraph(galoisDetails, "The model class is empty. Its closure is every declared law by vacuous universal quantification.", "notice");
            paragraph(galoisDetails, "The closure quantifies over these supplied finite media; it is not a completeness claim for all possible models.", "muted");
        }
        function renderTransformation() {
            const {doc, summary} = current();
            transformation.replaceChildren();
            const transition = state.lastTransition;
            const morphism = (doc.morphisms || []).find(item => item.id === (transition ? transition.morphism : state.morphismId));
            if (!morphism) { paragraph(transformation, "No declared algebra homomorphism starts at this medium."); return; }
            const structural = summary.morphisms[morphism.id];
            paragraph(transformation, `${transition ? "Applied" : "Selected"} ${morphism.id}: ${morphism.source} → ${morphism.target}.`);
            paragraph(transformation, `Structurally injective: ${yes(structural.injective)}. Structurally surjective: ${yes(structural.surjective)}.`);
            paragraph(transformation, "Preserved operation symbols: " + setText(structural.operation_names) + ". Transfer/reflection eligible laws: " + setText(structural.eligible_laws) + ".");
            table(transformation, ["Law", "Source", "Target", "A/U change"], doc.laws.map(law => {
                const before = summary.tiers[morphism.source][law.id], after = summary.tiers[morphism.target][law.id];
                return [law.id, before, after, before === after ? "unchanged" : `${before} → ${after}`];
            }));
            paragraph(transformation, "The action selects the declared target medium. It does not invent operation tables or assert that an arbitrary rewrite preserves laws.", "muted");
        }
        function newPlot(parent, id, label, height = 310) {
            const svg = svgElement("svg", {id, viewBox: `0 0 640 ${height}`, role: "img", "aria-label": label, class: "plot"});
            svg.appendChild(svgElement("rect", {x: 0, y: 0, width: 640, height, rx: 12, fill: "#f6f8f4"}));
            parent.appendChild(svg);
            return svg;
        }
        function renderMetric() {
            const {doc, summary} = current();
            const medium = doc.media.find(item => item.id === state.mediumId), metric = summary.metrics[medium.id];
            metricDetails.replaceChildren();
            if (!metric) { paragraph(metricDetails, "No metric point set is declared."); metricDetails.appendChild(element("div", null, {id: "q83-metric-plot"})); return; }
            paragraph(metricDetails, `ℓ∞ distance in ${metric.dimension} declared coordinates. The plot shows ${metric.dimension === 1 ? "coordinate 1" : "coordinates 1 and 2"}; full coordinates determine every exact distance.`);
            const points = medium.metric.points.map(row => row.map(rational));
            const xs = points.map(row => row[0]), ys = points.map(row => row.length > 1 ? row[1] : zero);
            const xmin = minimum(xs), xmax = maximum(xs), ymin = minimum(ys), ymax = maximum(ys);
            const positions = points.map((_, i) => [54 + 530 * plotRatio(xs[i], xmin, xmax), 252 - 195 * plotRatio(ys[i], ymin, ymax)]);
            const svg = newPlot(metricDetails, "q83-metric-plot", "Projected declared metric points; dashed lines identify minimum cross-chart target separation");
            svg.appendChild(svgElement("line", {x1: 42, y1: 270, x2: 605, y2: 270, stroke: "#b7c3b9"}));
            svg.appendChild(svgElement("text", {x: 50, y: 292, fill: "#4c5e53", "font-size": 12}, `x₁ from ${xmin} to ${xmax}`));
            if (metric.cross_delta !== null) for (let i = 0; i < points.length; i += 1) for (let j = i + 1; j < points.length; j += 1) {
                if (scalarKey(medium.metric.labels[i]) !== scalarKey(medium.metric.labels[j]) && scalarKey(medium.metric.charts[i]) !== scalarKey(medium.metric.charts[j]) && distance(points[i], points[j]).compare(rational(metric.cross_delta)) === 0) {
                    svg.appendChild(svgElement("line", {x1: positions[i][0], y1: positions[i][1], x2: positions[j][0], y2: positions[j][1], stroke: "#b86635", "stroke-width": 2, "stroke-dasharray": "6 4"}));
                }
            }
            const colors = ["#166a5a", "#b56b37", "#5469a2", "#964c72", "#668c35", "#536d76"];
            const chartKeys = Array.from(new Set(medium.metric.charts.map(scalarKey)));
            points.forEach((point, i) => {
                const [x, y] = positions[i];
                const circle = svgElement("circle", {cx: x, cy: y, r: 7, fill: colors[chartKeys.indexOf(scalarKey(medium.metric.charts[i])) % colors.length], stroke: "white", "stroke-width": 2});
                circle.appendChild(svgElement("title", {}, `point ${i}: (${point.join(", ")}); label ${jsonText(medium.metric.labels[i])}; chart ${jsonText(medium.metric.charts[i])}`));
                svg.appendChild(circle);
                svg.appendChild(svgElement("text", {x: x + 11, y: y - 10, fill: "#263c30", "font-size": 12}, `p${i}`));
            });
            paragraph(metricDetails, "Colors distinguish declared charts. Dashed segments realize the minimum cross-chart target separation; projected segment length is not the ℓ∞ distance. Screen positions are approximate; the table is exact.", "muted");
            table(metricDetails, ["Point", "Coordinates", "Target label", "Chart"], medium.metric.points.map((point, i) => [i, point.map(value => rational(value).toString()).join(", "), jsonText(medium.metric.labels[i]), jsonText(medium.metric.charts[i])]));
        }
        function renderPareto() {
            const {doc, summary} = current();
            paretoDetails.replaceChildren();
            const query = state.queryIndex < 0 ? [] : doc.queries[state.queryIndex];
            const rows = summary.pareto.rows.filter(row => subset(query, row.absorption));
            const front = state.queryIndex < 0 ? summary.pareto.all : summary.pareto.queries[state.queryIndex];
            paragraph(paretoDetails, "Finite candidate frontier: " + setText(front) + `. ${rows.length} supplied candidates satisfy the selected law query.`);
            paragraph(paretoDetails, "Comparison uses absorption set inclusion, every cost coordinate, available margin, and lens fidelity. Candidates with unavailable and available margins are incomparable. The chart is a projection; absorption counts alone do not determine dominance.", "muted");
            const svg = newPlot(paretoDetails, "q83-pareto-plot", "Finite candidate frontier: absorption count, selected cost coordinate, and margin");
            svg.appendChild(svgElement("line", {x1: 58, y1: 255, x2: 598, y2: 255, stroke: "#839b8c"}));
            svg.appendChild(svgElement("line", {x1: 58, y1: 35, x2: 58, y2: 255, stroke: "#839b8c"}));
            svg.appendChild(svgElement("text", {x: 275, y: 291, fill: "#4c5e53", "font-size": 12}, "Absorbed laws |A| →"));
            svg.appendChild(svgElement("text", {x: 72, y: 24, fill: "#4c5e53", "font-size": 12}, `Cost C[${state.costIndex}] ↑`));
            if (rows.length) {
                const costs = rows.map(row => rational(row.cost[state.costIndex])), lower = minimum(costs), upper = maximum(costs);
                rows.forEach((row, i) => {
                    const x = 84 + 482 * plotRatio(rational(row.absorption.length), zero, rational(doc.laws.length));
                    const y = 236 - 175 * plotRatio(costs[i], lower, upper);
                    const radius = row.mu === null ? 6 : 6 + 13 * plotRatio(rational(row.mu), zero, rational("1/2"));
                    const circle = svgElement("circle", {cx: x, cy: y, r: radius, fill: front.includes(row.id) ? "#146a59" : "#a6b6ad", stroke: row.id === state.mediumId ? "#172d22" : "white", "stroke-width": row.id === state.mediumId ? 3 : 2, "data-medium": row.id, tabindex: "0", role: "button", "aria-label": "Select medium " + row.id});
                    if (row.mu === null) circle.setAttribute("stroke-dasharray", "3 2");
                    circle.appendChild(svgElement("title", {}, `${row.id}: A=${setText(row.absorption)}; C=[${row.cost.join(", ")}]; μ=${row.mu ?? "unavailable"}; lens fidelity=${row.lens_fidelity}; frontier=${yes(front.includes(row.id))}`));
                    const select = () => { state.mediumId = row.id; state.lastTransition = null; render(); };
                    circle.addEventListener("click", select);
                    circle.addEventListener("keydown", event => { if (event.key === "Enter" || event.key === " ") { if (event.preventDefault) event.preventDefault(); select(); } });
                    svg.appendChild(circle);
                    svg.appendChild(svgElement("text", {x: x + radius + 4, y: y - radius - 4, fill: "#263c30", "font-size": 11}, row.id));
                });
                svg.appendChild(svgElement("text", {x: 72, y: 275, fill: "#4c5e53", "font-size": 11}, `Displayed cost range: ${lower} to ${upper}`));
            }
            paragraph(paretoDetails, "Dark green marks frontier candidates. Circle radius increases with μ; a dashed border marks unavailable margin. Select a circle to inspect its medium. Sharp packing bounds concern unrestricted point placements, not law-constrained realizations.", "muted");
            table(paretoDetails, ["Medium", "Absorbed laws", "Full cost vector", "μ", "Lens fidelity", "Frontier"], rows.map(row => [row.id, setText(row.absorption), "[" + row.cost.join(", ") + "]", row.mu, row.lens_fidelity, yes(front.includes(row.id))]));
        }
        function renderAtlas() {
            const {entry, doc} = current();
            atlasDetails.replaceChildren();
            const atlas = (doc.atlases || []).find(item => item.id === state.atlasId);
            if (!atlas) { paragraph(atlasDetails, "No permutation atlas is declared."); return; }
            const report = entry.report.atlases[atlas.id];
            paragraph(atlasDetails, "Python-checked report; not recomputed in browser. The graph renders the declared vertices and transition permutations.", "checked-label");
            paragraph(atlasDetails, `${atlas.id}: ${report.status}. Effective: ${yes(report.effective)}. Trivial: ${yes(report.trivial)}.`);
            const svg = newPlot(atlasDetails, "q83-atlas-plot", "Declared permutation transition graph");
            const positions = Array.from({length: atlas.vertices}, (_, i) => atlas.vertices === 1 ? [320, 150] : [320 + 220 * Math.cos(2 * Math.PI * i / atlas.vertices - Math.PI / 2), 150 + 104 * Math.sin(2 * Math.PI * i / atlas.vertices - Math.PI / 2)]);
            atlas.edges.forEach(([a, b, permutation]) => {
                const [x1, y1] = positions[a], [x2, y2] = positions[b];
                svg.appendChild(svgElement("line", {x1, y1, x2, y2, stroke: "#7b9383", "stroke-width": 2}));
                const label = svgElement("text", {x: (x1 + x2) / 2 + 5, y: (y1 + y2) / 2 - 7, fill: "#3f5b48", "font-size": 11}, `${a}→${b} [${permutation.join(",")}]`);
                svg.appendChild(label);
            });
            positions.forEach(([x, y], i) => {
                svg.appendChild(svgElement("circle", {cx: x, cy: y, r: 15, fill: "#146a59"}));
                svg.appendChild(svgElement("text", {x, y: y + 4, fill: "white", "font-size": 12, "text-anchor": "middle"}, i));
            });
            table(atlasDetails, ["Checked field", "Value"], [["faces", jsonText(atlas.faces)], ["face defects", jsonText(report.face_defects)], ["potentials", jsonText(report.potentials)], ["holonomy", jsonText(report.holonomy)], ["connected blocks and fiber orbits", jsonText(report.blocks)]]);
            paragraph(atlasDetails, "Nontrivial holonomy can coexist with effective gluing. A failed face relation is an invalid cocycle, a different condition from nontriviality.", "muted");
        }
        function renderCertificates() {
            const {entry, doc, summary} = current();
            certificateDetails.replaceChildren();
            if ((doc.cochains || []).length) table(certificateDetails, ["Record", "Grading", "Degree", "Closed", "Defect", "Boundary system"], doc.cochains.map(cochain => {
                const result = summary.cochains[cochain.id];
                return [cochain.id, result.direction, result.degree, yes(result.closed), jsonText(result.defect), result.boundary_system];
            }));
            paragraph(certificateDetails, "Cochain closure above is recomputed exactly. Arithmetic solutions and separating witnesses below are Python-checked report data; not recomputed in browser.", "checked-label");
            const certificates = Object.entries(entry.report.certificates || {});
            if (!certificates.length) paragraph(certificateDetails, "No arithmetic certificates are required by this fixture.");
            else table(certificateDetails, ["System", "Status", "Witness", "Modulus"], certificates.map(([id, certificate]) => [id, certificate.status, `${certificate.status === "feasible" ? "x" : "y"} = ${jsonText(certificate.x || certificate.y)}`, certificate.modulus ?? "exact"]));
        }
        function render() {
            renderControls(); renderOverview(); renderMedium(); renderGalois(); renderTransformation(); renderMetric(); renderPareto(); renderAtlas(); renderCertificates();
        }
        doctrineSelect.addEventListener("change", () => { const index = Number(doctrineSelect.value); if (Number.isInteger(index) && index >= 0 && index < entries.length) { reset(index); render(); } });
        querySelect.addEventListener("change", () => { const index = Number(querySelect.value); if (index >= 0 && index < current().doc.queries.length || index === -1 && current().doc.queries.length === 0) { state.queryIndex = index; render(); } });
        mediumSelect.addEventListener("change", () => { if (current().doc.media.some(medium => medium.id === mediumSelect.value)) { state.mediumId = mediumSelect.value; state.lastTransition = null; render(); } });
        atlasSelect.addEventListener("change", () => { if ((current().doc.atlases || []).some(atlas => atlas.id === atlasSelect.value)) { state.atlasId = atlasSelect.value; render(); } });
        morphismSelect.addEventListener("change", () => { state.morphismId = morphismSelect.value; state.lastTransition = null; render(); });
        costSelect.addEventListener("change", () => { const index = Number(costSelect.value); if (Number.isInteger(index) && index >= 0 && index < current().summary.pareto.rows[0].cost.length) { state.costIndex = index; render(); } });
        applyMorphism.addEventListener("click", () => {
            const {doc, summary} = current();
            const morphism = (doc.morphisms || []).find(item => item.id === state.morphismId && item.source === state.mediumId);
            if (!morphism) return;
            state.lastTransition = {morphism: morphism.id, source: morphism.source, target: morphism.target, before: {...summary.tiers[morphism.source]}, after: {...summary.tiers[morphism.target]}};
            state.mediumId = morphism.target;
            render();
        });
        reset(0);
        render();
        return {getState: () => ({...state, lastTransition: state.lastTransition === null ? null : {...state.lastTransition, before: {...state.lastTransition.before}, after: {...state.lastTransition.after}}})};
    }

    globalThis.Q83Explorer = Object.freeze({summarize, mount, parseJSON});
})();
