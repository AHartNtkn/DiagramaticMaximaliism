/* Complete mark-based contextual reader. No native source evaluator is imported. */
(function (host) {
  "use strict";
  const canonical = value => Array.isArray(value) ? value.map(canonical) :
    value && typeof value === "object" ? Object.fromEntries(Object.keys(value).sort().map(k => [k, canonical(value[k])])) : value;
  const key = value => JSON.stringify(canonical(value));
  const equal = (a, b) => key(a) === key(b);
  const fail = message => { throw new Error(message); };
  const requireThat = (condition, message) => { if (!condition) fail(message); };
  const own = (record, property) => Object.prototype.hasOwnProperty.call(record, property);
  const add = (work, name, amount = 1) => { work[name] = (work[name] || 0) + amount; };
  const clone = value => JSON.parse(JSON.stringify(value));
  const orderedScope = scope => [...scope].sort();

  function allNonemptySubsets(values) {
    let sets = [[]];
    for (const value of values) sets = sets.concat(sets.map(xs => xs.concat([value])));
    return sets.slice(1);
  }

  function decodeIncidence(table, work) {
    requireThat(Array.isArray(table.rows) && Array.isArray(table.columns), "Missing displayed keys");
    requireThat(table.marks.length === table.rows.length, "Wrong displayed row count");
    const result = new Map();
    table.rows.forEach((row, i) => {
      const bits = table.marks[i];
      requireThat(bits.length === table.columns.length, "Wrong displayed column count");
      const marked = [];
      bits.forEach((bit, j) => {
        requireThat(bit === 0 || bit === 1, "A membership site is not binary");
        add(work, "binary_sites_read");
        if (bit === 1) marked.push(j);
      });
      requireThat(marked.length === 1, "A displayed map row is not single-valued and total");
      const address = key(row);
      requireThat(!result.has(address), "A displayed map repeats an input tuple");
      result.set(address, table.columns[marked[0]]);
      add(work, "decoded_map_rows");
      add(work, "native_value_key_reads", row.length + 1);
    });
    return result;
  }

  function createReader(model) {
    requireThat(model.schema === "q128-04.context-model/1", "Unknown compiled model schema");
    const sorts = new Map(model.sorts.map(s => [s.id, [...s.values]]));
    const inputs = new Map(model.inputs.map(p => [p.id, p]));
    const nodes = new Map(model.nodes.map(n => [n.id, n]));
    const constructionWork = {};
    const operations = new Map(model.primitive_tables.map(table => [
      table.id, {table, decoded: decodeIncidence(table, constructionWork)}
    ]));
    const banks = new Map();
    for (const bank of model.polynomial_banks) {
      const domain = sorts.get(bank.input_sort);
      const byId = new Map(), bySignature = new Map();
      for (const f of bank.functions) {
        const decoded = decodeIncidence(f, constructionWork);
        const values = domain.map(v => {
          requireThat(decoded.has(key([v])), "A function misses a native replacement value");
          return decoded.get(key([v]));
        });
        const entry = {id: f.id, inputSort: bank.input_sort, outputSort: f.output_sort, values, diagram: f};
        requireThat(!byId.has(f.id), "Repeated function identifier");
        byId.set(f.id, entry);
        const signature = key([f.output_sort, values]);
        requireThat(!bySignature.has(signature), "Repeated typed function in bank");
        bySignature.set(signature, entry);
      }
      banks.set(bank.input_sort, {domain, byId, bySignature});
    }
    const topology = [], active = new Set(), complete = new Set();
    function visit(id) {
      if (complete.has(id)) return;
      requireThat(nodes.has(id) && !active.has(id), "Unknown or cyclic calculation reference");
      active.add(id);
      nodes.get(id).arguments.forEach(r => { if (own(r, "node")) visit(r.node); });
      active.delete(id); complete.add(id); topology.push(id);
    }
    model.nodes.forEach(n => visit(n.id));
    const atlasCache = new Map();

    function nativeTyping() {
      return {
        inputs: model.inputs.map(p => ({id: p.id, sort: p.sort, editable: p.editable})).sort((a, b) => a.id.localeCompare(b.id)),
        sorts: model.sorts.map(s => ({id: s.id, values: [...s.values].sort()})).sort((a, b) => a.id.localeCompare(b.id)),
        output_sort: model.output_sort
      };
    }

    function validateState(state) {
      requireThat(state.model_id === model.model_id, "State belongs to a different model");
      requireThat(Number.isInteger(state.version) && state.version >= 0, "Bad assignment version");
      requireThat(equal(Object.keys(state.assignment).sort(), [...inputs.keys()].sort()), "Wrong native input identities");
      for (const input of model.inputs) {
        requireThat(sorts.get(input.sort).includes(state.assignment[input.id]), "Native input value outside its sort");
      }
    }

    function fingerprint(state) {
      validateState(state);
      return key(model.inputs.map(p => [p.id, state.assignment[p.id]]));
    }

    function inputState() {
      const state = clone(model.initial_state);
      validateState(state);
      return state;
    }

    function readOperation(id, args, work) {
      const operation = operations.get(id);
      requireThat(operation, "Unknown compiled native operation");
      requireThat(args.length === operation.table.arguments.length, "Wrong argument arity");
      const address = key(args);
      requireThat(operation.decoded.has(address), "Missing native operation row");
      add(work, "map_row_lookups");
      add(work, "native_argument_value_reads", args.length);
      return operation.decoded.get(address);
    }

    function evaluate(state) {
      validateState(state);
      const values = new Map(), work = {};
      function refValue(ref) {
        if (own(ref, "input")) { add(work, "native_input_value_reads"); return state.assignment[ref.input]; }
        if (own(ref, "constant")) { add(work, "native_constant_reads"); return ref.constant.value; }
        requireThat(values.has(ref.node), "Unresolved native calculation node");
        return values.get(ref.node);
      }
      for (const id of topology) {
        const node = nodes.get(id);
        values.set(id, readOperation(node.operation, node.arguments.map(refValue), work));
      }
      return {whole: refValue(model.output), nodes: Object.fromEntries(values), work};
    }

    function eligibleScopes(state, selected = null) {
      validateState(state);
      if (selected !== null) requireThat(inputs.has(selected) && inputs.get(selected).editable, "Selected native record is not editable");
      const cohorts = new Map();
      for (const p of model.inputs) if (p.editable) {
        const k = key([p.sort, state.assignment[p.id]]);
        if (!cohorts.has(k)) cohorts.set(k, []);
        cohorts.get(k).push(p.id);
      }
      const scopes = [];
      for (const cohort of cohorts.values()) {
        const choices = model.use.scope_permission === "single_only" ?
          cohort.map(p => [p]) : allNonemptySubsets(cohort);
        for (const scope of choices) if (selected === null || scope.includes(selected)) scopes.push(orderedScope(scope));
      }
      return scopes.sort((a, b) => a.length - b.length || key(a).localeCompare(key(b)));
    }

    function deriveProfile(state, scope) {
      validateState(state);
      scope = orderedScope(scope);
      requireThat(scope.length && new Set(scope).size === scope.length, "Invalid native scope");
      requireThat(eligibleScopes(state).some(k => equal(k, scope)), "Scope is not currently eligible");
      const sort = inputs.get(scope[0]).sort, bank = banks.get(sort), work = {};
      requireThat(bank, "No polynomial bank for this editable input sort");
      const domain = bank.domain, member = new Set(scope), values = new Map(), derivation = [];
      function identify(outputSort, table) {
        add(work, "function_signature_lookups");
        const f = bank.bySignature.get(key([outputSort, table]));
        requireThat(f, "Pointwise result is outside the checked polynomial bank");
        return f;
      }
      function constant(s, value) {
        add(work, "native_constant_reads");
        return identify(s, domain.map(() => value));
      }
      const leafFunctions = new Map();
      for (const p of model.inputs) {
        add(work, "native_record_identity_reads");
        const f = member.has(p.id) ? identify(sort, domain) : constant(p.sort, state.assignment[p.id]);
        leafFunctions.set(p.id, f);
        derivation.push({kind: "input", input: p.id, function_id: f.id});
      }
      function refFunction(ref) {
        if (own(ref, "input")) return leafFunctions.get(ref.input);
        if (own(ref, "constant")) return constant(ref.constant.sort, ref.constant.value);
        requireThat(values.has(ref.node), "Unresolved function-composition node");
        return values.get(ref.node);
      }
      for (const id of topology) {
        const node = nodes.get(id), op = operations.get(node.operation), args = node.arguments.map(refFunction);
        const table = domain.map((v, index) => readOperation(node.operation, args.map(f => f.values[index]), work));
        const f = identify(op.table.result, table);
        values.set(id, f);
        derivation.push({kind: "node", node: id, operation: node.operation, arguments: args.map(f => f.id), function_id: f.id});
      }
      const output = refFunction(model.output);
      return {
        scope, sort, current_value: state.assignment[scope[0]],
        function_id: output.id, values: [...output.values], output_sort: output.outputSort,
        diagram: output.diagram, derivation, work
      };
    }

    function atlas(state) {
      const fp = fingerprint(state), cacheKey = key([state.version, fp]);
      if (atlasCache.has(cacheKey)) return {atlas: atlasCache.get(cacheKey), reused: true, work: {atlas_cache_lookups: 1}};
      const profiles = eligibleScopes(state).map(k => deriveProfile(state, k));
      const groups = new Map(), work = {};
      for (const profile of profiles) {
        const k = key([profile.sort, profile.function_id]);
        if (!groups.has(k)) groups.set(k, []);
        groups.get(k).push(profile.scope);
        for (const [name, count] of Object.entries(profile.work)) add(work, name, count);
      }
      const value = {model_id: model.model_id, version: state.version, fingerprint: fp, profiles,
        groups: [...groups.entries()].map(([signature, scopes]) => ({signature: JSON.parse(signature), scopes}))};
      atlasCache.set(cacheKey, value);
      return {atlas: value, reused: false, work};
    }

    function query(state, specification) {
      const p = specification.selected;
      requireThat(inputs.has(p) && inputs.get(p).editable, "Selected native record is not editable");
      const kind = specification.kind || "achievement";
      const scopeMode = specification.scope_mode || "one";
      requireThat(["achievement", "substitution"].includes(kind), "Unknown operation intention");
      requireThat(["one", "chosen", "discover"].includes(scopeMode), "Unknown scope commitment");
      const built = atlas(state), candidates = built.atlas.profiles.filter(f => f.scope.includes(p));
      let profiles = candidates;
      if (scopeMode === "one") profiles = candidates.filter(f => f.scope.length === 1);
      if (scopeMode === "chosen") {
        const chosen = orderedScope(specification.scope || []);
        profiles = candidates.filter(f => equal(f.scope, chosen));
        requireThat(profiles.length === 1, "Chosen scope is not eligible for the selected input");
      }
      const wholeSort = profiles.length ? profiles[0].output_sort : null;
      const domain = sorts.get(inputs.get(p).sort);
      const currentWhole = profiles[0].values[domain.indexOf(state.assignment[p])];
      if (kind === "substitution") requireThat(domain.includes(specification.value), "Replacement outside native sort");
      const targets = kind === "achievement" ? [...new Set(specification.targets || [])] : [];
      if (kind === "achievement") requireThat(targets.every(t => sorts.get(wholeSort).includes(t)), "Target outside whole-output sort");
      const requireChange = !!specification.require_change, realizations = [], work = {
        atlas_cache_lookups: 1, response_row_lookups: 1, native_input_value_reads: 1
      };
      for (const profile of profiles) {
        add(work, "native_record_identity_reads", profile.scope.length);
        domain.forEach((value, index) => {
          if (kind === "substitution" && value !== specification.value) return;
          add(work, "replacement_value_reads");
          if (requireChange) { add(work, "native_value_comparisons"); if (value === profile.current_value) return; }
          const whole = profile.values[index];
          add(work, "response_row_lookups");
          if (kind === "achievement") {
            let hit = false;
            for (const target of targets) { add(work, "native_value_comparisons"); if (whole === target) { hit = true; break; } }
            if (!hit) return;
          }
          const assignment = Object.fromEntries(model.inputs.map(input => [
            input.id, profile.scope.includes(input.id) ? value : state.assignment[input.id]
          ]));
          add(work, "realization_records_written");
          add(work, "native_realization_value_writes", model.inputs.length);
          add(work, "scope_reference_writes", profile.scope.length);
          realizations.push({scope: [...profile.scope], value, whole, assignment,
            function_id: profile.function_id, derivation: profile.derivation});
        });
      }
      const scopes = [...new Map(realizations.map(r => [key(r.scope), r.scope])).values()];
      const minimal = scopes.filter(k => !scopes.some(j => j.length < k.length && j.every(p => k.includes(p))));
      const record = {
        model_id: model.model_id, algebra_id: model.algebra_id, version: state.version,
        fingerprint: fingerprint(state), selected: p, input_sort: inputs.get(p).sort,
        current_value: state.assignment[p], kind, scope_mode: scopeMode,
        scope: scopeMode === "chosen" ? orderedScope(specification.scope) : null,
        targets, value: kind === "substitution" ? specification.value : null,
        require_change: requireChange, eligible_scopes: profiles.map(f => f.scope),
        actual_scope_derivations: profiles.map(f => ({scope: f.scope, function_id: f.function_id, derivation: f.derivation})),
        available_realizations: realizations.map(r => ({scope: r.scope, value: r.value, whole: r.whole, function_id: r.function_id})),
        native_typing: nativeTyping(),
        retained_assignment: clone(state.assignment), current_whole: currentWhole
      };
      add(work, "retained_assignment_value_writes", model.inputs.length);
      work.retained_commitment_utf16_units = JSON.stringify(record).length;
      work.materialized_realizations_utf16_units = JSON.stringify(realizations).length;
      return {record, realizations, minimal_successful_scopes: minimal, profiles, work,
        context_work: built.work, context_reused: built.reused};
    }

    function commit(state, result, index = null) {
      const record = result.record;
      requireThat(record.model_id === model.model_id && record.version === state.version &&
        record.fingerprint === fingerprint(state), "Stale or foreign operation commitment");
      if (index === null && result.realizations.length !== 1) return {status: "choice_required", choices: result.realizations};
      const chosen = result.realizations[index === null ? 0 : index];
      requireThat(chosen, "No such native realization");
      requireThat(chosen.scope.includes(record.selected), "Chosen scope drops the selected native record");
      if (record.scope_mode === "one") requireThat(equal(chosen.scope, [record.selected]), "A point edit became a collective edit");
      if (record.scope_mode === "chosen") requireThat(equal(chosen.scope, record.scope), "A chosen collective binding changed");
      if (record.kind === "substitution") requireThat(chosen.value === record.value, "Substitution value differs from retained intention");
      if (record.kind === "achievement") requireThat(record.targets.includes(chosen.whole), "Native return misses the retained desired effect");
      if (record.require_change) requireThat(chosen.value !== record.current_value, "A genuine-change commitment became a no-op");
      const profile = deriveProfile(state, chosen.scope);
      requireThat(record.eligible_scopes.some(k => equal(k, chosen.scope)), "Choice is outside the retained scope commitment");
      const domain = sorts.get(profile.sort), valueIndex = domain.indexOf(chosen.value);
      requireThat(valueIndex >= 0 && profile.values[valueIndex] === chosen.whole, "Chosen effect lacks an actual-circuit lift");
      const assignment = Object.fromEntries(model.inputs.map(p => [p.id, chosen.scope.includes(p.id) ? chosen.value : state.assignment[p.id]]));
      requireThat(equal(assignment, chosen.assignment), "Native return differs from the specified patch");
      const next = {model_id: model.model_id, version: state.version + 1, assignment};
      const check = evaluate(next);
      requireThat(check.whole === chosen.whole, "Compiled native return disagrees with response incidence");
      return {status: "committed", state: next, whole: check.whole, choice: clone(chosen),
        record: {...clone(record), chosen: clone(chosen)},
        work: {return_actions: 1, native_record_identity_reads: chosen.scope.length,
          native_value_writes: chosen.scope.length, retained_assignment_value_writes: model.inputs.length,
          cloned_commitment_utf16_units: JSON.stringify(record).length,
          cloned_choice_utf16_units: 2 * JSON.stringify(chosen).length, ...check.work},
        validation_work: profile.work};
    }

    function rebase(state, oldRecord, options = {}) {
      validateState(state);
      const preserve = options.preserve || "command", scopePolicy = options.scope_policy || "retain";
      requireThat(["command", "effect"].includes(preserve), "Unknown continuation intention");
      requireThat(["retain", "rediscover"].includes(scopePolicy), "Unknown continuation scope policy");
      requireThat(!(preserve === "command" && scopePolicy === "rediscover"),
        "Preserving a command requires retaining its exact scope; choose effect preservation to rediscover a scope");
      if (oldRecord.model_id !== model.model_id) {
        requireThat(options.allow_law_change === true, "Law change requires explicit qualification");
        requireThat(equal(oldRecord.native_typing, nativeTyping()),
          "Changed law lacks the required native identity/type alignment");
      }
      let priorChoice = oldRecord.chosen || null;
      if (options.prior_choice !== undefined) {
        requireThat(Number.isInteger(options.prior_choice) && options.prior_choice >= 0 &&
          oldRecord.available_realizations && options.prior_choice < oldRecord.available_realizations.length,
          "No such prior native realization");
        priorChoice = oldRecord.available_realizations[options.prior_choice];
      }
      const actualScope = priorChoice ? priorChoice.scope :
        oldRecord.scope_mode === "one" ? [oldRecord.selected] : oldRecord.scope;
      const actualValue = priorChoice ? priorChoice.value : oldRecord.value;
      if (scopePolicy === "retain" && actualScope === null) return {
        status: "choice_required", reason: "Choose a prior native realization before retaining its exact scope across this continuation",
        choices: clone(oldRecord.available_realizations || []), option: "prior_choice"
      };
      const spec = {
        selected: oldRecord.selected,
        scope_mode: scopePolicy === "rediscover" ? "discover" : actualScope ? "chosen" : oldRecord.scope_mode,
        scope: actualScope, require_change: oldRecord.require_change
      };
      if (preserve === "command") {
        requireThat(actualValue !== null && actualValue !== undefined, "Unchosen achievement has no exact substitution command");
        spec.kind = "substitution"; spec.value = actualValue;
      } else {
        spec.kind = "achievement";
        if (oldRecord.kind === "achievement") spec.targets = oldRecord.targets;
        else {
          const origins = priorChoice ? [priorChoice] : (oldRecord.available_realizations || []).filter(r =>
            actualScope === null || equal(r.scope, actualScope));
          const effects = [...new Set(origins.map(r => r.whole))];
          if (effects.length !== 1) return {
            status: "choice_required", reason: "Choose which prior substitution effect this continuation must preserve",
            choices: clone(origins), option: "prior_choice"
          };
          spec.targets = effects;
        }
      }
      try {
        const result = query(state, spec);
        return {status: "rebased", qualification: {preserve, scope_policy: scopePolicy,
          model_changed: oldRecord.model_id !== model.model_id, assignment_changed: oldRecord.fingerprint !== fingerprint(state)}, result};
      } catch (error) {
        return {status: "not_eligible", reason: error.message, preserved_scope: actualScope};
      }
    }

    return {model, inputState, fingerprint, evaluate, eligibleScopes, deriveProfile, atlas, query, commit, rebase,
      constructionWork, bankFunction: (sort, id) => banks.get(sort).byId.get(id)};
  }

  const api = {createReader, decodeIncidence, allNonemptySubsets, key, equal};
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else host.ContextReader = api;
})(typeof globalThis !== "undefined" ? globalThis : this);
