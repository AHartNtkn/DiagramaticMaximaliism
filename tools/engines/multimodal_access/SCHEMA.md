# Q88 finite declaration and certificate schema (version 1)

This document fixes the interface before any blind subject is selected. JSON objects reject duplicate keys; input floats, nonfinite numbers, unknown operations, duplicate IDs, and dangling references are invalid. All arithmetic is exact. Identifiers are nonempty strings; state variables have finite nonempty lists of distinct integers (booleans are not integers here).

## 1. Subject declaration

The top-level fields are `schema: "q88-subject-1"`, `id`, `title`, `description`, `variables`, `constraint`, `entities`, `witnesses`, `actions`, `tasks`, `laws`, `layouts`, and `summary`. Each field is required.

- `variables`: ordered list `{name, domain}`. Enumerate their Cartesian product in this order, preserving domain order; retain precisely the assignments satisfying Boolean `constraint`. State indices are consecutive integers starting at zero. At least two states and one nonconstant task are required.
- `entities`: ordered list `{id,label,kind,value,incidence}`. Kinds are `point`, `edge`, or `token`; `value` is a semantic expression, and `incidence` is an ordered list of entity IDs (empty for points; two IDs for an edge).
- `witnesses`: ordered list `{id,label,kind,when,value,incidence}`. `when` is Boolean; `value` is an exact semantic expression; `incidence` is an ordered list of entity IDs. Inactive witnesses remain distinct records with `active:false`.
- `actions`: ordered list `{id,label,guard,updates,witnesses}`. `guard` is Boolean. `updates` maps existing variable names to integer expressions evaluated simultaneously in the source assignment. A true guard must produce a legal enumerated state. `witnesses` is an ordered list of associated existing witness IDs; association does not assert activity or validity as an action precondition. Each witness's separately evaluated active flag supplies its activity. Action IDs remain distinct even if their endpoints agree. The action ID `noop` is reserved for the presentation no-op. No implicit semantic edits are admitted.
- `tasks`: ordered list `{id,label,expr}`. The entire answer tuple, in this order, is the task map T.
- `laws`: ordered list `{id,expr}` of Boolean identities asserted for every legal assignment; false identities reject the declaration.
- `summary`: an ordered list of expressions. Its resulting tuple is the deliberately lossy alt-text observation. The auditor separately enumerates all distinct states with equal summaries and the subset with unequal normalized semantic entity/witness/action records or task answers.

### Expression language

An integer, Boolean, string, or null is a literal. Every array is an operation application. The complete grammar is:

```
Expr = Literal
     | ["var", Name]
     | ["rat", Integer, PositiveInteger]
     | ["if", Expr, Expr, Expr]
     | ["not", Expr]
     | [Op2, Expr, Expr]
     | [OpN, Expr, ...]

Op2 = "eq" | "ne" | "lt" | "le" | "sub" | "div" | "mod" | "xor"
OpN = "add" | "mul" | "min" | "max" | "and" | "or" | "list"
```

`and`/`or`/`not` require Booleans; `xor` requires two Booleans. `if` evaluates only its selected branch. Arithmetic operands are integers or exact rationals, never Booleans. `mod` requires two integers and a positive divisor. `div` requires a nonzero divisor. `min`/`max` have at least one argument. `eq` and `ne` compare exact typed values; an integer and an equal rational agree, but Boolean and integer do not. `list` builds a tuple/list value. Unknown operation names are rejected. Rational coordinates serialize canonically as strings `p/q` with coprime numerator and positive denominator, including `0/1`. Semantic integral rationals serialize as integers; nonintegral rationals serialize as `{"rational":"p/q"}` so a rational cannot collide with a literal string. There is no Python evaluation, file access, task-answer operation, or arbitrary program loading.

## 2. Layouts and observations

Each layout is `{id,label,attrs,visual,sequential,access,redundancy,claims,epsilon}`.

- `attrs` maps every entity ID to exactly five expressions: `x`, `y`, `hue`, `number`, and `shape`. Coordinates are rational. Hue is a string. Number is an integer or null. Shape is a nonnegative integer. There is no hidden scene attribute accessible to a primitive.
- `visual` is an ordered grounded-call catalogue. Each call has `id` and a native operation as below. Every call costs exactly 1.
- `sequential` is an ordered catalogue of scalar `attr` calls, each with `id` and `site`. A call reads the entity assigned to its site and costs 1. The reader may remember all previous outputs and perform arbitrary internal computation for free.
- `epsilon` is a positive rational expression without variables. Projection `grid` replaces x and y by floor(x/epsilon), floor(y/epsilon). Projection `hue` maps precisely `red` and `green` to `merged`, retaining other hue strings. `both` composes these independent projections. `full` is the identity. Numbers, shapes, entity IDs, and incidence are preserved. Coordinates after projection are still canonical rational strings.
- `redundancy` is an ordered list `{id,entity,expr}`. A selected entry replaces that entity's shape by the expression value, which must be a nonnegative integer in every state. At most one candidate may address a given entity. Exhaustive synthesis considers every subset and chooses the minimum-cardinality subset adequate for all tasks under full visual, full sequential, and both-projected visual observations, breaking ties by the tuple of candidate indices. It reports every adequate subset of minimum cardinality. If none exists the layout has no certified repair and compilation fails, rather than reporting false success.
- `claims`: ordered list `{id,probe,task,answer}`. `probe` refers to a Boolean visual call. The claim is the implication “probe output is true implies task answer equals answer”. Report its exact truth and the first counterexample in every projection/repair case. A conservative ambiguous observation is not called a false inference; only an explicitly failing implication is.

### Native operation catalogue

```
{id, op:"attr", entity, attr}                  -- attr is x,y,hue,number,shape
{id, op:"same_x", entities:[id,...]}
{id, op:"same_y", entities:[id,...]}
{id, op:"same_hue", entities:[id,...]}
{id, op:"collinear", entities:[id,...]}
{id, op:"le_x", left:id, right:id}
{id, op:"le_y", left:id, right:id}
{id, op:"in_rect", point:id, low:id, high:id}
```

Equality predicates require at least two entity selectors. Collinearity requires at least three; the determinant is evaluated for every triple (so repeated geometric positions are handled correctly). `in_rect` uses closed coordinate intervals and requires low coordinates <= high coordinates in the evaluated scene. All calls inspect only projected scene attributes, not tasks, semantic values, witnesses, state indices, or labels. A grounded selector is fixed before the unknown assignment is read. Sequential calls are scalar `attr` calls only. No bulk shape, numeric-vector, semantic-record, or answer-table read is present.

### Ordered accessibility tree and exact navigation

`access = {root, nodes, entity_sites}`. `nodes` is an ordered list `{id, children}` specifying one finite rooted tree with each nonroot ID having exactly one parent; every entity has one site and no site is assigned two entities. Padding/landmark nodes may have no entity. `entity_sites` maps entity IDs to node IDs. The root is the starting location for every task.

The available state-independent navigation steps are parent (cost 1), first child (cost 1), next sibling (cost 1), previous sibling (cost 1), and selecting the child of zero-based index j (cost j+1). Selecting a child therefore pays the declared branching scan cost. There is no unit-cost arbitrary jump. Graph distances are directed shortest-path costs. Moving through a site does not read its scalar value. A probe can be read only at its site. The graph is independent of the unknown assignment. The full editing tree also has witness and action sections; they grant no additional task-observation primitive or shortcut in this cost model.

## 3. Exact cost and warrant output

For each task, optimize worst-case adaptive cost over all legal unknown assignments. A task constant on the current belief costs zero. At belief B and current site u, an informative call j produces proper nonempty outcome subsets B_o and has value

`distance(u,site(j)) + 1 + max_o V(B_o,site(j))`.

Minimize over informative calls; no available separating call means infinity. For visual/coarse calls distances are zero and the position is irrelevant. Costs use the selected repair. The vector is the **sum of per-task optimal costs**, each independently restarted at the root, for full visual, full sequential, and both-projected visual readers. Null denotes infinity. Policy trees record a selected probe ID and sorted outcome/child pairs; leaves record their exact constant task answer. The checker verifies policy attainment as well as the independently computed optimum.

An observation signature is the tuple of all outputs in the relevant catalogue. Since all sites are reachable, the full sequential tuple is its effective observation. Adequacy means equal observation signatures imply equal answer tuples. The audit reports the signature partition and **all** pairs in one observation class with different task answers, with their differing task IDs. Cases are `full/raw`, `hue/raw`, `grid/raw`, `both/raw`, and the corresponding `/repaired` cases, plus `seq/raw` and `seq/repaired`.

The Pareto comparison ranges over the repaired declared layouts only. A layout is dominated iff another has no greater cost in any coordinate and strictly less in at least one. Report the exact front, coordinate-wise minimizer sets, their intersection, and strict visual/sequential inversion pairs.

## 4. Certified structured views and legal edits

For each layout and semantic state the compiler exports a full **structured editing view**, separate from the restricted observation signature. Visual view:

```
{context:{world,layout,state,values},
 entities:[{id,label,kind,incidence,value,attrs}],
 witnesses:[{id,label,kind,incidence,active,value}],
 actions:[{id,label,source,target,witnesses,anchor}],
 access:{root,nodes,entity_sites}}
```

Entities use repaired full attributes. Only actions whose guards hold appear. Each legal action gets the anchor `[80+120*j,420]`, where j is its index in the declaration (not its rank among currently enabled actions). These rational anchors are pairwise distinct. No-op is a separate anchor `[20,420]` and returns the current state. These are declared auxiliary action handles, not an assertion that all semantic endpoints have different positions.

Linear view:

```
{tag:"subject", context,
 children:[
  {tag:"entities",children:[{tag:"entity",key:id,fields:{...all other entity fields}}]},
  {tag:"witnesses",children:[{tag:"witness",key:id,fields:{...all other witness fields}}]},
  {tag:"actions",children:[{tag:"action",key:id,fields:{...all other action fields}}]}
 ], access}
```

Order is preserved. This is a structural reorganization with an explicit inverse, not free text. The checker reconstructs and compares every record, ordered incidence list, attribute, active flag, endpoint, anchor, and context value. It verifies that both enumerated view sets are injective, that all task answers agree after either decoding, and that every legal action commutes with translation. Focus IDs are `e:<entity-id>`, `w:<witness-id>`, and `a:<enabled-action-id>`; both panes carry the same focus ID. The UI may additionally navigate the declared accessibility landmarks, which are layout IDs rather than semantic entity IDs.

The bridge beta has `get(v)=beta(v)` and `put(v,l)=beta^-1(l)` on these canonical valid views. Exhaustive lens tables record the source state returned by every valid put. General lens laws alone do not prove bijectivity; this certificate checks the inverse and the witness/action data explicitly. Legal action equivalence identifies pointer positions that select the same action. Pointer events themselves are not bijective with keyboard event sequences.

D2 uses exact squared Euclidean distance to no-op and enabled action anchors. A unique minimizer selects that action; a tie is rejected and retains state. Browser pointer positions are first quantized to integer SVG coordinates, and the exact same integers are passed to the D2 evaluator. Out-of-range action IDs reject without changing state. Keyboard navigation and state selection never use numerical approximations to semantic values.

## 5. Certificate and command interfaces

`compiler.py SUBJECT.json --out CERTIFICATE.json` produces exactly these top-level fields: `schema:"q88-certificate-1"`, `scope`, `subject_hash`, `subject` (subject ID), `states` (assignments), `answers` (state-major task values), `laws` (verified law IDs), `layouts`, `pareto`, and `summary`. Canonical hashing uses UTF-8 JSON with sorted keys, separators comma/colon, and `ensure_ascii:false`. Every certificate states its scope explicitly:

```json
{"mathematical":"Exact finite declared states, native calls, projections, costs, candidate layouts, and guarded edits.","empirical_assumptions":[],"empirical_claims":[],"optimality_domain":"Declared repaired layouts; per-task worst-case costs summed with fresh starts.","bridge_domain":"Canonical full structured editing views, not projected viewport observations."}
```

Each layout result has `id`, `repair` (chosen candidate IDs), `minimal_repairs` (all adequate minimum-cardinality ID lists), `scenes:{raw:[...],repaired:[...]}` (state-major entity-ID-to-attribute dictionaries), `audits`, `costs`, `policies`, `vector`, `bridge`, and `lens`. `audits` maps the ten case names to `{adequate,observations,partition,collisions,claims}`. Observations are state-major rows; partition classes are ordered by their least state index; collision records are `{left,right,tasks}` in increasing state-pair order. Claims are `{id,sound,counterexample}` with the least counterexample index or null. Sequential audits have an empty claims list.

`costs` and `policies` map `vis`, `seq`, `coarse` to task-order lists. A leaf policy is `{answer,cost:0}`. A finite branch is `{probe,cost,branches:[{value,tree},...]}` with branches sorted by canonical JSON of value. An impossible policy is `{impossible:true,cost:null}`. Informative calls are tied by catalogue order. `vector` is `[sum(vis),sum(seq),sum(coarse)]`, with null absorbing any infinite summand. `bridge` is the state-order list `{visual,linear}`. `lens` has `get` (state-index list), `put` (source-major target-index matrix), `getput`, `putget`, `putput`, `inverse`, `actions_commute` (Boolean checked results), and `focus_ids` (state-major ID lists, entities then witnesses then enabled actions).

`pareto` is `{front,minimizers:{vis,seq,coarse},simultaneous,inversions}`; IDs retain layout order. Inversions are ordered pairs `[A,B]` with strictly smaller visual cost and strictly greater sequential cost. `summary` is `{observations,collisions,state_injective,state_collisions}`. `state_collisions` lists `{left,right}` for every distinct same-summary pair, in increasing pair order; `state_injective` is true exactly when that list is empty. The separate semantic/task `collisions` are `{left,right,tasks,witnesses}` and list all same-summary pairs with unequal normalized semantic entity records, witness records, enabled action records, or task answers. Exclude context indices, context values, and geometric attributes. Normalize each enabled action to exactly its ID, label, target semantic assignment, and witness IDs; exclude its source index and anchor. `tasks` lists differing task IDs; `witnesses` lists differing witness IDs. There may be a semantic collision with both lists empty because entity or legal-action data differ. State noninjectivity can hold even when this normalized semantic/task collision list is empty.

`python3 -I checker.py SUBJECT.json CERTIFICATE.json` rejects any discrepancy with a nonzero exit and reports checked counts on success. `python3 -I checker.py --query SUBJECT.json REQUEST.json` independently answers requests of kind `view`, `step`, `pointer`, `observe`, or `navigate`; requests name layout, state, projection/repair when relevant, and explicit action/key/focus/pointer arguments. This interface supplies the Node test oracle. Neither CLI imports a sibling module.

Query details: `view` returns `{visual,linear,answers,focus_ids,scene}`; scene uses `projection` (default full) and `repaired` (default true), while the structured views remain complete. `observe` additionally names `reader:"vis"|"seq"` and returns the output list. `step` returns `{state,accepted,action,reason}`; legal actions and `noop` succeed with reason `legal`, illegal actions retain state and return action null/reason `illegal`. `pointer` accepts integer or canonical rational `x,y` and returns the same fields plus `distances:[{action,distance}]` in no-op then enabled declaration order; a tie returns action null/reason `tie`. `navigate` with `site` accepts `parent`, `first_child`, `next_sibling`, `previous_sibling`, or `child:j`, returning `{site,cost,accepted}`; impossible steps retain site, cost zero, accepted false. `navigate` with `focus` instead accepts `ArrowDown`/`ArrowRight` (next focus ID), `ArrowUp`/`ArrowLeft` (previous), `Home`, or `End`, clamping at the ends, and returns `{focus}`. These UI focus steps are distinct from charged reader navigation. Requests are validated against the declared world, layout, and state.

`run_all.py` recompiles every `worlds/*.json`, checks deterministic certificates, runs Python tests and forgery rejections, runs Node tests, verifies offline resource restrictions, and verifies the freeze manifest. `--require-holdout` additionally requires the post-freeze receipt and World 4. Run it from any working directory; paths resolve relative to the script.

## 6. Scope and empirical separation

The algorithms are complete for this finite declared language and candidate family. They are not a total optimizer for arbitrary computable readers or infinite layout spaces. No theorem equates one formal call to a measured human perceptual duration. The structured editing view retains semantic data even when a simulated projected viewport is ambiguous. The full paired views determine at least as much semantic-state information as the projected viewport; strictly more when projected observations identify distinct legal states, and strictly more task information when they identify unequal task answers. Accessibility here means the specified keyboard and structural-information contract, not a claim of empirical usability or certification for a physical tactile device.
