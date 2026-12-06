# Finite native engine and reader guide

## Delivered behavior

Open `figure.html` in a browser. The file is standalone and uses no network requests or external scripts. It initially retains every tuple satisfying the native legality formula, with no assertion entered and no completion selected.

The delivered original source derives 18 distinct lawful ordered pairs, 2 automorphisms fixing the root, 10 tuple orbits, and 1,024 distinct native first-order truth sets. These are executable results in `native-compiled.json`, `engine-check-results.json`, and `figure-check-results.json`.

The original native relation diagram, exhaustive positive relation facts, legality formula, and exact source JSON are readable in the figure. Every legal tuple has its own mark and native value list. Orbit membership is a relation between tuple records; it never merges those records. Display positions, record identifiers, and orbit identifiers introduce no additional native constants or predicates.

## Reader controls

1. **New native first-order assertion:** enter readable formula syntax or a JSON formula AST. No particular future assertion is supplied at delivery.
2. **Preview assertion:** evaluate the formula on every lawful tuple, report its current consequences, and draw the exact proposed intersection. Preview changes neither the retained assertion list nor the current compatible family. The truth table reports candidate truth even on tuples already excluded by earlier assertions.
3. **Commit assertion:** retain the previewed formula record, replace the current compatible family by the exact intersection, and advance the revision by one. A semantically redundant assertion is still a retained record. An incompatible assertion context can also be committed: the visible family becomes empty and the figure reports ordinary vacuous universal consequence. Empty context is never displayed as a native realization.
4. **Cancel preview:** discard the proposal while preserving every committed assertion and the actual compatible family. Editing formula input cancels the outstanding preview.
5. **Tuple marks:** inspect exact native values, legality, and each retained assertion's truth at that tuple. Inspection never chooses a completion or changes the context.
6. **Generated orbit cards:** inspect a full-diagram native first-order definition or preview it. Checkboxes select an arbitrary union of generated orbits, and **Preview selected orbit union** enters its native disjunction. The empty selection generates `false`; no union is automatically asserted.
7. **Export native witness:** download JSON with the native source, derivation, initial family, every preview/commit/cancel/refusal, exact formula records, actual before/after families, revisions, truth vectors, incompatibility witnesses, and the pending/final context. The complete JSON is also shown in the figure.
8. **Replay this investigation:** replay every event from the source and verify the final context without changing the investigation.
9. **Verify native readback:** reconstruct the source from the drawn domain records and native fact marks, enumerate native lawful tuples and all bijections preserving the relations/constants, and verify orbit membership.

Preview is also the query operation: its consequence report answers whether the candidate or its negation is forced, without committing it. The figure has no undo or context-reset control. Reopening/reloading the standalone file starts a separate investigation at the original complete lawful family; the current investigation can be exported first.

## Formula language

Relation and constant names must be ASCII identifiers matching `[A-Za-z_][A-Za-z0-9_]*`, excluding the reserved formula keywords. Domain record IDs and display labels may be arbitrary nonempty strings. A domain record is a formula constant only if a genuine name for it appears in `constants`.

The parser accepts:

| Construction | Readable syntax |
|---|---|
| Relation application | `R(x, y)`; nullary relations use `Z()` |
| Equality and inequality | `x = p`, `x != y` |
| Truth and falsity | `true`, `false` |
| Negation | `not F` |
| Conjunction/disjunction | `F and G`, `F or G` |
| Implication | `F implies G`, also `F -> G` |
| Quantification | `exists z. F`, `forall z. F` |
| Several quantified variables | `exists z,w. F` |
| Parenthesized scope | `(F)` |

The displayed metavariables `F` and `G` in this syntax table stand for formulas, not parser identifiers. Unicode `¬`, `∧`, `∨`, `→`, `≠`, `∃`, and `∀` are also accepted. Precedence is negation/quantification, conjunction, disjunction, implication. Implication associates to the right. A quantifier's body extends through the remaining formula at its parenthesis level. Use parentheses to end its scope. Bound variables may shadow other variables; binding a genuine constant name is rejected. Free variables must belong to the declared tuple-variable list.

The exact JSON AST constructors are:

| Kind | Fields |
|---|---|
| Variable term | `{"var":"x"}` |
| Native constant term | `{"const":"p"}` |
| Truth/falsity | `{"op":"true"}` or `{"op":"false"}` |
| Relation | `{"op":"rel","name":"R","args":[{"var":"x"},{"const":"p"}]}` |
| Equality/inequality | `{"op":"eq","left":{"var":"x"},"right":{"const":"p"}}`; use `neq` for inequality |
| Negation | `{"op":"not","arg":{"op":"false"}}` |
| Conjunction/disjunction | `{"op":"and","args":[{"op":"true"},{"op":"false"}]}`; use `or` for disjunction |
| Implication | `{"op":"implies","left":{"op":"true"},"right":{"op":"false"}}` |
| Quantification | `{"op":"forall","var":"z","body":{"op":"eq","left":{"var":"z"},"right":{"var":"z"}}}`; use `exists` for existential quantification |

Empty conjunction is true and empty disjunction is false. Quantifiers range over the entire native domain, including values absent from the current compatible family. Equality compares exact native domain records. Unknown constants, unknown relations, wrong relation arities, unbound variables, malformed AST keys, and unrecognized tokens are explicit errors. Formula input is never evaluated as JavaScript or Python.

## Native input schema and generation

`finite_native.py` requires Python 3.10 or newer and the standard library. Keep it beside `native-runtime.js` and `native-figure-template.html` when generating a figure. The delivered figure itself needs neither Python nor those support files.

This is a complete valid example of the generic source schema, independent of the delivered subject:

```json
{
  "name": "Two records with a directed relation",
  "description": "Investigate ordered unequal pairs under native assertions.",
  "domain": ["a", "b"],
  "relations": {
    "R": {"arity": 2, "tuples": [["a", "b"]]}
  },
  "constants": {"p": "a"},
  "tuple_variables": ["x", "y"],
  "legality": "x != y",
  "display_labels": {"a": "A", "b": "B"}
}
```

Required fields are `domain`, `relations`, `constants`, `tuple_variables`, and `legality`. Optional fields are `name`, `description`, and `display_labels`. No question list, primitive move list, transition relation, cost, future intention, or selected endpoint is accepted. Relation arities may be any nonnegative integer; an empty domain and an empty tuple-variable list are supported. Every relation tuple uses existing domain IDs and must have its declared arity. Repeated IDs, repeated positive facts, invalid names, and undeclared source fields are rejected.

Generate the original figure:

```sh
python3 finite_native.py build briefs/native-source.json --html figure.html --compiled native-compiled.json
python3 finite_native.py verify native-compiled.json
```

Adapt an independently changed native law or structure with the same unchanged program, using its exact JSON source:

```sh
python3 finite_native.py build briefs/changed-source.json --html changed-figure.html --compiled changed-compiled.json
python3 finite_native.py verify changed-compiled.json
```

`changed-source.json` in this command is the path for a subsequently supplied source, not a predefined case handled by the engine. No engine edit, question menu, or subject-specific predicate definition is needed.

The `evaluate` command accepts a newly supplied readable formula and reports its exact initial preview. The `replay` command accepts an exported witness and independently rebuilds the native derivation before replaying every event:

```sh
python3 finite_native.py evaluate briefs/native-source.json true
python3 finite_native.py replay implementation-browser-witness.json --verify-orbits
```

`true` above is a grammar/CLI demonstration, not a prescribed reader target. `--skip-unions` on `verify` skips exhaustive enumeration of generated unions; each orbit definition is still evaluated on every legal tuple. Source validation, all legal tuples, and all native automorphisms are exact and have no built-in numerical cutoff. Running time can grow factorially with domain size, exponentially with the orbit count, and with the size and quantifier structure of entered formulas. This is an exact finite-domain construction, not a uniform efficiency claim.

## Derivation and complete forced families

The program evaluates native legality on the finite Cartesian power. It enumerates all native automorphisms fixing the genuine constants, with safe incidence-count pruning. Every surviving permutation is checked against every native relation. It then computes automorphism orbits on the actual legal tuple records.

For each orbit, a native formula existentially enumerates all domain records, asserts pairwise inequalities and exhaustive coverage, fixes genuine constants, states every positive and negative native relation fact, and ties the free tuple variables to the representative's entries. Each conjunct is placed immediately under its last required existential binder. This arrangement prunes impossible partial enumerations while retaining the complete relational diagram; the evaluator performs ordinary first-order semantics.

Each generated test is a disjunction of orbit definitions. With orbit count `k`, masks from `0` through `2^k - 1` index all distinct native truth sets. The full generated family is exposed as a lazy iterator (`all_native_tests` in Python and `allNativeTests` in JavaScript) so no fixed truncation is imposed. `union_formula`/`unionFormula` returns the exact native AST for any allowed mask. The UI exposes the basis and arbitrary unions.

For the current compatible family, let `live_mask` select precisely its surviving orbits. The complete generated forced families are encoded exactly by:

- Forced true: `(mask & live_mask) == live_mask`.
- Forced false: `(mask & live_mask) == 0`.

These are finite-set mask tests on the generated index family, not extra native predicate symbols. The denoted native predicate is always the generated first-order disjunction. If `live_mask` is zero, both conditions hold for every mask. The export includes these conditions, exact counts, and every basis status; iterating all masks enumerates every forced predicate without ambiguity.

The current compatible family determines future native consequences. It does not determine the user's assertion-record history. Therefore every entered/committed formula retains its actual input, parsed AST, normalized readable text, and its separate position in the event and assertion lists, including repeated assertions with the same denotation.

## DOM harness and programmatic API

`dom-harness.js` copies the reusable DOM test double from round 3 without changing any original round-3 file. It executes the actual standalone HTML script and its bound DOM event handlers. It makes no browser layout or pixel-rendering claim.

```js
const {loadFigure} = require('./dom-harness.js');
const runtime = loadFigure(require('path').join(__dirname, 'figure.html'));
const initial = runtime.api.getState();
runtime.document.getElementById('formulaInput').value = 'true';
runtime.document.getElementById('formulaInput').dispatch('input');
runtime.document.getElementById('previewFormula').click();
runtime.document.getElementById('commitAssertion').click();
const witness = runtime.api.exportWitness();
console.log(JSON.stringify({initial, witness, replay: runtime.api.replayWitness(witness)}));
```

The public browser API is `window.Q188` and `window.Q188Native`, with identical references. It provides `parseFormula`, `formulaText`, `evaluateFormula(input, values, trace)`, `unionFormula(mask)`, `allNativeTests()`, `getState()`, `previewFormula(input, expectedRevision)`, `commitPreview(expectedRevision)`, `cancelPreview()`, `inspectTuple(id)`, `exportWitness()`, `replayWitness(witness)`, `nativeReadback()`, `readNativeFromDiagram()`, and `verifyNativeDerivation()`. An expected revision must be null or a nonnegative safe integer; booleans, strings, and other types are rejected.

The witness is also replayable through Python, which rederives the legal tuples, automorphisms, and orbit formulas from the original source before replaying every event. Thus the browser and Python implementations cross-check the exact source binding, formulas, truth vectors, compatible families, vacuity, and revisions.

## Correction of the initial policy and audit fixes

`native-test-protocol-frozen.md` is preserved unchanged. Its initial rule that an empty intersection must be refused was an additional feasibility policy. The released native brief instead requires results for every finite retained assertion context, including an empty compatible family with ordinary vacuous consequence. The implemented assertion action therefore commits the exact intersection even when it is empty, retains the formula record, and exposes an exhaustive finite incompatibility witness. The figure distinguishes this incompatible information state from every lawful native tuple.

The implementation was completed after the public native brief/source were released. The protocol existed before that release; the implementation and original generated figure are frozen before the independent reader chooses an intention and before the changed-law brief is disclosed. No claim is made that the implementation itself was frozen before seeing the original source.

Independent auditing found that embedding JSON as a JavaScript object literal mishandled the legal native relation name `__proto__`. The generator now embeds an escaped JSON string and uses `JSON.parse`; dynamic native maps use dictionary-safe construction, and token-symbol lookup uses own-key checks. Generic fixtures exercise `__proto__`, `constructor`, and `toString`, as well as empty domains, nullary and ternary relations, and variable shadowing. A second audit finding exposed Python's equality between booleans and integers in witness comparisons. Replay now compares canonical JSON, so changing a recorded truth value from `true` to `1` is rejected, and Python/JavaScript both validate revision-argument types.

This result addresses native question generation and exact assertion semantics for the specified finite relational domain and purpose. It does not establish unrestricted Q188 closure or derive assertion semantics for other mathematical purposes.
