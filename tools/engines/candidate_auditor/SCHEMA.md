# `q100.candidate/1`: exact finite candidate and certificate specification

## 1. Scope and trust boundary

This is a finite, rational, declarative language. It audits every state in its declared domain, not samples from an undeclared continuous domain. It accepts no Python, callbacks, opaque solver receipts, domain selector, floating point, or unproved semantic annotations as audit conclusions. An application author must separately establish that the application implements this declaration.

The law verdict is **relative to the declared native expressions and declared enforcement pipelines**. `A/L/E/U` below classifies finite postconditions. It does not synthesize all possible implementations of a mathematical theory, decide intrinsic geometry independent of interfaces, or extend finite verification to an infinite family. A `lookup`-free expression can still interpolate an answer table; this language certifies syntactic table freedom, not the history or conceptual naturalness of a formula. PROOFS explains why stronger unrestricted verdicts are impossible.

## 2. JSON, rationals, expressions

Reject duplicate JSON keys, JSON numeric fractions/exponents, NaN, Infinity, unknown fields, and unsupported schema versions. The only JSON integers permitted are nonnegative coordinate indices inside expressions. Every mathematical scalar is a reduced rational string: `"0"`, `"-3"`, `"5/7"`; positive denominator, no leading zeros, no `"-0"`, no `"2/2"`. Boolean literals are distinct from rationals.

Scalar expressions are:

| Syntax | Type and meaning |
| --- | --- |
| rational string, `true`, `false` | Rational or Boolean constant |
| `["x", i]` | Coordinate i of the current ambient state |
| `["v", i]` | Coordinate i of the current view value (view repair/edit only) |
| `["t", i]` | Coordinate i of the requested target (lift only) |
| `["+", a, b, ...]`, `["*", a, b, ...]` | At least two rational arguments |
| `["-", a]`, `["-", a, b]`, `["/", a, b]`, `["abs", a]` | Rational arithmetic; division by zero is an invalid declaration |
| `["min", a, b, ...]`, `["max", a, b, ...]` | At least two rational arguments |
| `["eq", a, b]` | Equality of two expressions of the same type |
| `["lt", a, b]`, `["le", a, b]` | Rational comparisons |
| `["and", a, b, ...]`, `["or", a, b, ...]`, `["not", a]` | Boolean operations; variadic forms need at least two arguments and evaluate left to right with short-circuiting |
| `["if", p, a, b]` | Boolean condition; branches have the same type; only selected branch evaluated |
| `["lookup", [k1,...], [[[c1,...], result], ...], default]` | Rational keys, unique constant-key rows, constant results/default of one common scalar type |

A vector is a nonempty JSON array of rational expressions. All scalar expression types and variable scopes are checked before enumeration. Coordinate arrays, labels, outputs and distances serialize as rational strings. Vector order is meaningful. No implicit conversion between Boolean and rational values is allowed.

## 3. Candidate fields

All fields below are required; unused lists are `[]` and absent optional maps are `null`. IDs are nonempty strings, unique within their respective lists. List order is retained for coordinates only; named declarations are processed by increasing ID. Candidate IDs have no semantic interpretation.

```text
schema       = "q100.candidate/1"
id           = nonempty string
contract     = nonempty string identifying the common abstract interpretation
space        = {axes, ambient, legal}
universe     = [{semantic: [rational,...], task: [rational,...]}, ...]
semantic     = vector(x)
task         = vector(x)
laws         = [{id, test: Boolean(x)}, ...]
local        = vector(x) or null
repair       = vector(x) or null
observation  = vector(x)
geometry     = vector(x)
base         = vector(x)
grid         = positive rational
viewport     = [rational lower, rational upper], lower < upper
modalities   = [{id, observation: vector(x)}, ...]
cues         = [{id, test: Boolean(x), meaning: Boolean(x)}, ...]
gestures     = [{id, guard: Boolean(x), next: vector(x)}, ...]
views        = [{id, project: vector(x), repair: vector(v) or null}, ...]
coupled      = [{id, view: view ID, guard: Boolean(v), request: vector(v),
                lift: vector(x,t), anchors: [rational expression(x), ...]}, ...]
symmetries   = [{id, next: vector(x)}, ...]
```

`space.axes` is a nonempty array of nonempty, strictly numerically increasing rational arrays. First enumerate their Cartesian product in lexicographic coordinate order, then retain tuples satisfying `ambient`; these form M and receive consecutive indices 0,1,... . C is the subset satisfying `legal`. Empty M or C is permitted and diagnosed, never accepted as evidence of a useful realization. The raw Cartesian product is also checked for expression typing/totality where the expression is used. `next`, `local`, `repair`, and `lift` have the same vector length as an ambient state. View repairs and requests have their view's length.

`universe` lists distinct semantic labels and their required task answers; repeated labels in this list are invalid declarations. The evaluator checks that each legal state's `semantic` belongs to this universe and its `task` agrees. Missing labels, unknown labels, wrong task answers, and multiple legal states with the same semantic label are reported. Exact coverage means precisely one legal state per declared semantic label with the required task value. Noninjectivity is reported separately from invalid decoding; layout multiplicity need not itself be a defect.

`geometry` supplies displayed rational coordinates. `observation` supplies the reader's actual output; geometry is not implicitly observable. This permits declared quantization or a reader with a restricted vocabulary. `modalities` supplies additional reader outputs. Each displayed coordinate must lie in `viewport` on C to satisfy the resource contract. The grid uses the same step in each displayed coordinate.

## 4. Enforcement and table audit

For each law f, evaluate f on every m in M. Native dependencies of this raw postcondition are the ambient-domain expression. A raw law is A exactly when M and C are nonempty, every legal state satisfies f, f holds on every m in M, and the ambient expression has no `lookup`.

A supplied map P is a valid enforcement pipeline when P(m) belongs to C for every m in M and P(c)=c for every c in C. For each law also require f on every P(m). A law not A is L when the declared local map is valid, enforces f, and both ambient and local expressions are lookup-free. A law not A or L is E when it holds on all M (including a table-dependent ambient restriction), or a valid declared local or repair pipeline enforces it. Otherwise it is U. In every tier require f on C, so a retraction cannot silently discard legal counterexamples. There are no undeclared protocols. A local map means a declared primitive expression in this version; no spatial support bound is inferred.

Report every path to `lookup` in runtime declarations: ambient, local, repair, observation, modality observations, geometry, base, gestures, views, coupled edits, and symmetries. The legal-state predicate, task/semantic audit oracles, and law/cue predicates are separately typed audit inputs, not native runtime operations. `table_free` means this runtime lookup-path list is empty. This global resource flag is distinct from a particular law's native dependency check. Expressions are evaluated only where operationally used; false guards and unselected conditional branches do not trigger division errors.

## 5. Gestures and observation regimes

Ordinary command `g:id` at c refuses if its guard is false. Otherwise its expression gives z. If z is not in C, the command reports `error`, leaves c unchanged, and creates an illegal-move diagnostic. If z is in C, it reports `ok` and moves to z. Refusal and error are visible status values; they never reveal z or hidden state indices.

Coupled command `e:id` first projects to v, tests its view guard, evaluates requested target t, lifts to raw z, then applies R. R is the declared repair, or identity on C only when no repair is supplied. A lift outside M or a repaired result outside C reports `error` without a state change. A legal result is observed even if PutGet or anchor preservation fails; such failures are audit findings, not extra reader observations.

An experiment's visible record is `(status, observation(final state))`. State indices in certificates are verifier evidence, not observations. The epistemic partitions classify complete experiment-response functions: operational recovery of every partition-constant fact presumes resettable/reproducible experiments or trusted access to the declaration. Pairwise distinguishing words do not by themselves establish a guaranteed policy during one destructive, reset-free run; PROOFS gives a counterexample.

- E0 equivalence: equal initial observation.
- E1 equivalence: equal initial observation AND equal **unlabelled sets** of observations reachable by successful ordinary commands, including the empty word. E1 explicitly discards word, ordering, multiplicity and timing. It is an observational summary, not a claim about every possible stateless controller.
- E2 equivalence: equal visible traces for every finite ordinary-command word.
- E3 equivalence: equal visible traces for every finite word over ordinary and coupled commands.

Report all four partitions, exact ordinary reachability, and a globally shortest lexicographically first distinguishing certificate for each adjacent strict boundary, or null if that boundary is equal on this candidate. Order candidates by `(word length, command word, increasing source pair)`; E0/E1 then uses orientation and endpoint index as tie breakers. Commands sort lexicographically with their `g:` or `e:` prefixes. E0/E1 certificate gives a reached output absent from the other state's entire reachable-output set. E1/E2 and E2/E3 certificates give two trace executions on the same word. A nonempty status discrepancy can distinguish states even when endpoint observations agree.

Boolean invariants are unions of weak connected components of the successful ordinary transition graph. Report those atoms. Observable Boolean invariants are unions of components after also joining equal-observation states. Report those atoms separately. Directed reachability is not used as an equivalence relation.

For each start, report the shortest nonempty ordinary word ending at a distinct state with the same `base`, when one exists. This is a **finite base-return witness**, not proof of continuous covering-space holonomy. Report one source-pair collision for every noninjective successful command. These are exact failures of one-step inversion, not a universal characterization of physical hysteresis.

For each cue, report every successful ordinary edge on which its Boolean value changes. These are finite edge cuts. A discrete state space has empty topological boundaries; the report does not call these edges continuous singularity strata.

## 6. Cues and warrant

`test` is a declared salience predicate; `meaning` is the proposed semantic claim. Check that meaning is constant on equal semantic labels and that `test => meaning` holds on C. Counterexamples to either are reported. These checks do not establish that the reader can observe `test`: independently report `observable` iff `ker(observation)` is a subset of `ker(test)`, with every failed state pair in `observation_bad_pairs`.

At each legal state consider subsets of the cue IDs true there. Such a subset certifies the state's task if every legal state satisfying those cues has the same task answer. Enumerate inclusion-minimal such subsets as `minimal_cue_certificates`. A true cue is Universal if true everywhere on C, otherwise Discriminative if it belongs to some inclusion-minimal certificate, otherwise Incidental. The report's `classification` is conditional on access to this declared predicate catalogue; it is independent of semantic warrant and does not supply additional outcomes to E0.

At state i, a true cue p is available through the actual raw observation exactly when p is true at every j with O(j)=O(i). Retain precisely the catalogue-minimal certificates whose cue IDs all satisfy this condition; these are `raw_minimal_cue_certificates`. Report `raw_classification`: Unavailable if this local availability condition fails, otherwise Universal, Discriminative (membership in a raw-minimal certificate), or Incidental. `cue_access_sound` requires every declared cue to factor globally through the raw observation. A numeric or grid modality may expose a predicate that the raw reader cannot; this never changes the raw-reader epistemic partitions silently.

For EVERY true cue at EVERY legal start, search successful ordinary reachability for a false endpoint. Output a shortest lexicographically first refutation when it exists; otherwise mark that start unrefuted. Failure to find a path in the exhausted finite graph proves non-exposure in this declaration. It does not prove semantic warrant.

## 7. Repair, views, lifts and stabilizers

Repair is checked for totality into C and identity on C. Each view projection extends over all M. Its declared repair r is checked on pi(M) for range in pi(C) and identity on pi(C). Compare pi(R(m)) and r(pi(m)) at every m. A missing repair yields `unavailable` unless identity is a genuine retraction on the whole relevant domain. Give all failures and the least ambient-index counterexample.

For each coupled edit, the expression `lift(x,t)` defines a proposed put for every legal x and every t in pi(C), not just its current requested target. Apply global repair as above. Exhaustively check PutGet, GetPut and PutPut. The reports retain failed results as null rather than treating them as legal transitions. For the actual enabled edit at x, admissible legal lifts are

`L(x,t) = {y in C : pi(y)=t and anchors(y)=anchors(x)}`.

Every symmetry expression must give a permutation of M preserving C. Invalid symmetry declarations are reported and excluded from the generated group. Generate the finite permutation group of valid generators. For each view, only group elements whose action descends along pi may participate in that view's lift theorem; failure of descent is a diagnostic, not silently assumed equivariance.

The descended elements form a subgroup D. Use this subgroup for the view theorem while retaining every non-descent diagnostic. The edit-pair stabilizer H consists of elements of D fixing x and t. Check the full transport equation `g L(x,t) = L(g x,g t)` for every g in D, and report each failed equation. Stabilizer closure alone is insufficient for arbitrary anchors.

In complete generality, an equivariant selector on the request orbit exists exactly when some y in L(x,t) is fixed by H AND `g y` belongs to `L(g x,g t)` for every g in D. Compute `fixed_lifts`, `orbit_admissible_fixed_lifts`, `selector_exists`, and `selector_obstruction` by this exact criterion. If t does not belong to pi(M), the action on t is undefined and `selector_exists` is null. When full transport holds, the additional orbit-admissibility condition follows automatically. No conclusion that all ambiguous lifts are impossible is permitted.

Independently check whether the actual declared repaired put is equivariant: compare `g put(x,t)` with `put(g x,g t)` for every legal x, every t in pi(C), and every descended g. A null result on either side fails. Report these equations in `equivariance_failures`. Existence of some equivariant selector does not prove that the selected implementation is equivariant. Synchronization soundness requires these equations, the lens laws, view commutation, legal ordinary moves, valid declared repair and symmetries, and the actual edit obligations (raw projection, task-view preservation, anchors, full admissible-lift transport, and selector existence).

## 8. Exact conditioning and modality adequacy

All distances in reported task/grid/drag quantities use L-infinity. Let d be the displayed coordinate count.

- `task_separation`: minimum distance between geometry vectors of states with different task answers; `task_radius` is half this number. With no task-distinct pair the value is `"inf"`. For empty C use null.
- `state_separation`: minimum displayed distance between distinct legal states. Coincident states give zero; one legal state gives `"inf"`, and empty C gives null.
- `grid_margin`: minimum distance of a displayed coordinate to a grid-cell boundary `(k+1/2)h`. Ties give zero. Round to nearest grid point, with exact midpoint ties toward positive infinity.
- `drag_clearance`: minimum ambient-coordinate distance from a legal state to a declared illegal state in M. This is a finite-domain clearance, NOT a continuous free-drag ball radius. If M=C and C is nonempty it is `"inf"`.
- `voronoi_margin`: for a total legal selected repair R, the minimum over m in M and z in C distinct from R(m) of
  `(||m-z||_2^2 - ||m-R(m)||_2^2) / (2 ||z-R(m)||_1)`.
  This is the exact signed L-infinity distance to a squared-Euclidean nearest-site bisector. Negative means a selected site is not nearest; zero means a tie. If no competing site exists it is `"inf"`; without total selected repair it is null.

The task radius is the sharp supremum of independent symmetric coordinate noise radii with no cross-task ambiguity: strict radii below it are safe; equality can tie. Grid margin likewise has strict safe-radius semantics. A zero grid margin does not itself imply a task collision; test snap-kernel preservation separately.

For raw observation, every named modality and the snapped geometry, report all task-distinct state pairs with equal outputs. Exact adequacy is absence of such pairs, i.e. ker(O) subset ker(T). Each quantity reports its minimizing witness or null in an empty minimization.

## 9. Comparison contract

Only compare candidates with equal `contract`, equal universe (order ignored), equal law/cue/modality/view/edit/gesture ID sets, equal viewport, and equal grid. An inconsistent semantic/task reading or empty legal domain makes a comparison unavailable. The contract ID is an explicit identification supplied by the author, not a theorem that identically named laws in unrelated submissions mean the same thing.

On the common semantic universe, a pair of labels is uniformly distinguished at Ei when every pair of their legal realizations lies in different Ei classes. Compare these pair sets by inclusion at EACH of the four regimes. Compare A, A+L, A+L+E by inclusion; runtime table freedom, sync soundness, exact coverage, cue-access soundness and viewport compliance by Boolean order; legal action capability pairs `(semantic,command)` by inclusion (every legal realization of that semantic label must accept successfully); task radius, grid margin, drag clearance and Voronoi margin by the extended rational order; displayed dimension in the reverse integer order; adequate-modality ID sets by inclusion; and unwarranted-cue and incidental-cue `(semantic,cue)` sets by reverse inclusion. Null numerical values compare only with null; they are not silently converted to zero. `unwarranted` also includes both semantic labels of a failure of cue-meaning factorization. `incidental` measures declared-catalogue burden; `cue_access_sound` separately flags any catalogue outcome unavailable to the raw reader. Neither defect set is inferred from how frequently a human notices a cue.

Dominance requires every coordinate to be no worse and at least one strictly better. Output `left_dominates`, `right_dominates`, `equivalent`, `incomparable`, or `unavailable`, with each coordinate comparison and explicit opposing coordinates for incomparability. This is a finite-menu result. It cannot establish that an unlisted candidate fails to dominate both, or that every defect admits a cost-free repair.

## 10. Files and CLI

Input is a candidate or `{"schema":"q100.bundle/1","candidates":[...],"comparisons":[[leftID,rightID],...]}`. Candidate IDs are unique. Unknown comparison IDs are invalid. `engine.py INPUT [OUTPUT]` writes one `q100.audit/1` JSON report. `checker.py INPUT REPORT` independently recomputes its semantic content and accepts only exact agreement, including input digest, all diagnostics and comparison claims. `checker.py --self-test` runs a tiny literal internal sanity check; it does not replace `test_suite.py`.

Canonical hashing uses UTF-8 JSON, sorted keys, no extra whitespace, `ensure_ascii=False`, and no final newline. SHA-256 binds the complete original parsed input. JSON input order does not change hashes only when the canonical form is identical; list order is retained in hashing. Reports themselves use sorted keys and a trailing newline. The checker rejects omitted or additional report fields and invalid scalar encodings.

The report has top-level fields `schema`, `input_sha256`, `audits` and `comparisons`. Each audit includes `states`, `coverage`, `laws`, `repair`, `epistemic`, `cues`, `coupling`, `conditioning`, `modalities`, and `quality`. Proofs specify the mathematics; the shipped complete example reports specify exact JSON record layouts. The verifier recomputes the complete result rather than accepting a producer-supplied list of only favorable claims.

## 11. Complete report field catalogue

Every candidate audit has exactly the following fields. State references are ambient indices, including when the legal indices are nonconsecutive. All arrays enumerating indices are numerically ordered unless they are an execution trace. Named declarations sort by ID. A rational minimum ties by the canonical JSON string of its witness; this convention is deterministic but need not select the smallest numeric state index. The special `first` commutation witness is the least ambient index.

| Field | Exact record shape |
| --- | --- |
| `id` | Candidate ID |
| `states` | `{ambient: [rational-vector], legal: [index]}` |
| `coverage` | `{empty, missing: [semantic-label], unknown: [index], wrong_task: [index], fibers: [{semantic,states}], sound, exact}`; all untyped flags here are Boolean |
| `laws` | `{partition:{A,L,E,U}, details:[{id,tier,raw_bad,local_valid,local_bad,repair_valid,repair_bad}], table_free, lookup_paths}`; tiers are ID arrays, bad lists are ambient indices |
| `repair` | `{available,total,retraction,targets:[index-or-null],bad:[index],nonfixed:[index]}` in ambient-index order |
| `epistemic` | See the following paragraph |
| `cues` | `[{id,invariant,true:[index],observable,observation_bad_pairs:[[index,index]],warrant_bad:[index],meaning_not_semantic:[[index,index]],classification:[{state,class}],raw_classification:[{state,class}],refutations:[path],unrefuted:[index]}]` |
| `coupling` | See the following paragraph |
| `conditioning` | `{dimension,task_separation,state_separation,task_radius,grid_margin,drag_clearance,voronoi_margin,viewport_bad:[index],snapped:[{state,value}]}`; each of the six numerical quantities has `{value,witness}` |
| `modalities` | `[{id,adequate,bad_pairs:[[index,index]]}]`, first raw `observation`, then `grid`, then named modalities by ID |
| `quality` | The exact comparison profile listed below |

`epistemic` has fields `partitions` (E0,E1,E2,E3 arrays of nonempty blocks), `reachability` (`{state,targets}` for each legal state), `invariant_atoms`, `observable_invariant_atoms`, `separators`, `base_returns`, `noninjective`, `walls`, `illegal_moves`, `distinguished`, `minimal_cue_certificates`, and `raw_minimal_cue_certificates`. A path is `{start,end,word,states}` with one more state than commands. A base return adds `output_changed`. A trace execution is `{states,records}`, with records `{status,observation}`. The E0/E1 separator is `{pair,side,other,observation,path}`; the other separators are `{pair,word,left:execution,right:execution}`. Absent separators are null. Noninjectivity records are `{command,pair,target}`. Walls are `{cue,state,command,target}`. Illegal moves are `{state,command,target:rational-vector}`. Distinguished semantic-pair arrays are keyed by Ei. Certificate arrays use `{state,certificates:[[cueID,...],...]}`; the empty certificate is `[]`, while no certificates is an empty outer array.

`coupling` has fields `views`, `edits`, `lens_failures`, `symmetry_errors`, `group`, `sync_sound`, `equivariance_failures`. View records are `{id,status,bad:[{state,left,right}],range_bad:[view-value],nonfixed:[view-value],first}`. `status` is pass/fail/unavailable; `first` is the first bad record or null. Edit records are `{id,state,target,raw,result,raw_projects,put_get,anchor_ok,legal_lifts,stabilizer,relation_equivariant,fixed_lifts,group_scope,orbit_failures,orbit_admissible_fixed_lifts,selector_exists,ambiguous,selector_obstruction}`. `group_scope` is `view_descending_subgroup`. Group permutations are arrays of ambient indices. Orbit failures are `{permutation,state,target,transported,required}`. Lens failures are `{edit,law,state,first,second,left,right}` with null unused target/results; laws are PutGet/GetPut/PutPut. Equivariance failures are `{edit,permutation,state,target,left,right}`. Symmetry errors are either `{id,reason:not_a_legal_permutation}` or `{view,permutation,reason:view_action_does_not_descend,state}`. All mentioned targets and projection values are rational vectors, except state-result indices `result`, `left`, `right` in lens/equivariance records.

Numerical witnesses are state pairs for separation and finite clearance, `{state,coordinate,snap}` for grid margin, and `{state,selected,competitor}` for signed Voronoi margin. Empty minima have null witness. `quality` has exactly `absorbed`, `local_supported`, `supported`, `table_free`, `sync_sound`, `exact_coverage`, `cue_access_sound`, `viewport_ok`, `capabilities`, `dimension`, `adequate_modalities`, `unwarranted`, `incidental`, `epistemic_E0`, `epistemic_E1`, `epistemic_E2`, `epistemic_E3`, `task_radius`, `grid_margin`, `drag_clearance`, `voronoi_margin`.

An available comparison has `{left,right,verdict,reasons:[],coordinates,left_advantages,right_advantages,incomparable_coordinates}`. Each coordinate record is `{name,left,right,order}`, with order better/worse/equal/incomparable relative to the left candidate. An unavailable comparison has only `{left,right,verdict:"unavailable",reasons,coordinates:[]}`. `reasons` lists failed contract checks, not a speculative explanation of an unlisted improvement.

## 12. Resource limits and faithful use

Finite exactness is an unbounded-resource algorithmic statement. The axes product can be large; minimal-certificate enumeration is exponential in the cue count, and a generated symmetry group can have factorial size. No polynomial-time or general interactive-latency guarantee is asserted. A process resource failure is not a mathematical success or failure certificate. Runtime/parser depth and memory limits may prevent a valid very large finite declaration from completing; use a smaller proved abstraction only when that abstraction is itself justified. The language does not infer such justification.
