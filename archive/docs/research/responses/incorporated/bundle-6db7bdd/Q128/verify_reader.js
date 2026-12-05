/* Verify the independent JavaScript mark-reader against native expectations. */
"use strict";
const fs = require("fs"), path = require("path"), crypto = require("crypto");
const {createReader, key, equal} = require("./reader.js");
const root = __dirname;
const must = (ok, message) => { if (!ok) throw Error(message); };
const read = name => JSON.parse(fs.readFileSync(path.join(root, name), "utf8"));
const hash = name => crypto.createHash("sha256").update(fs.readFileSync(path.join(root, name))).digest("hex");
const sorted = rows => rows.map(key).sort();
const normalized = rows => sorted(rows.map(r => ({scope: [...r.scope].sort(), value: r.value, whole: r.whole, assignment: r.assignment})));
const rejected = fn => { try { fn(); } catch (error) { return true; } return false; };
const counts = {models: 0, states: 0, response_profiles: 0, queries: 0, native_commits: 0, stale_rejections: 0, choice_checks: 0};
const suites = [read("reader-cases.json")];
if (fs.existsSync(path.join(root, "late-reader-cases.json"))) suites.push(read("late-reader-cases.json"));
for (const suite of suites) for (const group of suite.models) {
  must(hash(group.model_path) === group.model_sha256, "Model changed after the independent query expectations were sealed");
  const model = read(group.model_path), reader = createReader(model);
  must(model.model_id === group.model_id, "Native model identity changed");
  counts.models++;
  for (const entry of group.states) {
    const atlas = reader.atlas(entry.state).atlas;
    must(equal(sorted(atlas.profiles.map(p => ({scope:p.scope,values:p.values}))), sorted(entry.profiles)), "Actual context differs from native substitutions");
    counts.states++; counts.response_profiles += atlas.profiles.length;
  }
  for (const test of group.cases) {
    const state = group.states[test.state_index].state;
    const actual = reader.query(state, test.specification);
    must(equal(normalized(actual.realizations), normalized(test.expected.realizations)), "Exact native realization set differs");
    must(equal(sorted(actual.minimal_successful_scopes), sorted(test.expected.minimal_successful_scopes)), "Minimal successful native scopes differ");
    counts.queries++;
    if (actual.realizations.length !== 1) {
      must(reader.commit(state, actual).status === "choice_required", "Ambiguous or empty result was committed implicitly");
      counts.choice_checks++;
    }
    actual.realizations.forEach((choice, index) => {
      const next = reader.commit(state, actual, index);
      must(next.status === "committed" && next.whole === choice.whole && equal(next.state.assignment, choice.assignment), "Native return did not apply exact scope patch");
      must(next.state.version === state.version + 1, "Native state version did not advance");
      must(rejected(() => reader.commit(next.state, actual, index)), "Stale commitment accepted");
      counts.native_commits++; counts.stale_rejections++;
    });
  }
}

const word = createReader(read("models/word.json")), ws = word.inputState();
const collective = word.query(ws,{selected:"position0",kind:"substitution",scope_mode:"chosen",scope:["position0","position2"],value:"B",require_change:true});
const changed = word.commit(ws,collective,0);
const resume = word.query(changed.state,{selected:"position0",kind:"substitution",scope_mode:"chosen",scope:changed.choice.scope,value:"A",require_change:true});
must(resume.realizations[0].whole === "ABAB", "Old role was replaced after the word became BBBB");
const newRole = word.query(changed.state,{selected:"position0",kind:"substitution",scope_mode:"chosen",scope:["position0","position1","position2","position3"],value:"A",require_change:true});
must(newRole.realizations[0].whole === "AAAA", "New primitive role control failed");
const editedScope = {model_id:ws.model_id,version:1,assignment:{position0:"B",position1:"B",position2:"A",position3:"B"}};
must(word.rebase(editedScope,changed.record,{preserve:"command"}).status === "not_eligible", "Heterogeneous retained scope was silently replaced");
const forged = JSON.parse(JSON.stringify(collective));
forged.realizations[0].assignment.position1 = "A";
must(rejected(() => word.commit(ws,forged,0)), "Tampered native patch was accepted");
const mask = createReader(read("models/mask.json")), law = createReader(read("models/mask-law.json"));
const masked = mask.query(mask.inputState(),{selected:"x",kind:"substitution",scope_mode:"one",value:"1",require_change:true});
const selected = mask.commit(mask.inputState(),masked,0);
const command = law.rebase(law.inputState(),selected.record,{preserve:"command",allow_law_change:true});
const effect = law.rebase(law.inputState(),selected.record,{preserve:"effect",allow_law_change:true});
must(command.result.realizations.length === 1 && command.result.realizations[0].whole === "1", "Changed law did not preserve exact command");
must(effect.result.realizations.length === 0, "Changed law silently replaced desired effect");
must(rejected(() => law.commit(law.inputState(),masked,0)), "Old law commitment accepted without rebase");
must(rejected(() => law.rebase(law.inputState(),selected.record,{preserve:"command",scope_policy:"rediscover",allow_law_change:true})), "Scope rediscovery changed a supposedly preserved command");
const unresolved = word.query(ws,{selected:"position0",kind:"substitution",scope_mode:"discover",value:"B",require_change:true});
must(word.rebase(changed.state,unresolved.record,{preserve:"command"}).status === "choice_required", "Unresolved old scopes were silently replaced by newly eligible scopes");
const prior = word.rebase(ws,unresolved.record,{preserve:"command",prior_choice:0});
must(prior.status === "rebased" && prior.result.realizations.every(r=>equal(r.scope,unresolved.record.available_realizations[0].scope)), "Explicit old scope choice was not preserved");
const pendingEffect = law.rebase(law.inputState(),masked.record,{preserve:"effect",allow_law_change:true});
must(pendingEffect.status === "rebased" && pendingEffect.result.realizations.length === 0, "A fixed unexecuted substitution lost its known old effect");
const summary = {status:"passed",...counts,continuation_controls:11,
  reader_sha256:hash("reader.js"),basis:"Independent native expectations; compiled incidence marks; exact scope, intention, assignment and output checks. No human usability claim."};
fs.writeFileSync(path.join(root,"reader-verification.json"),JSON.stringify(summary,null,2)+"\n");
process.stdout.write(JSON.stringify(summary,null,2)+"\n");
