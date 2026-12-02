# Q108 — Exact input, output, and executable semantics

## 1. Programs and scope

`engine.py` synthesizes every admissible map in the supplied finite geometric menu and produces mathematical certificates. `checker.py` independently enumerates all functions into the declared domains, checks quotient maximality by enumerating set partitions, and verifies every result and Bellman certificate. It imports neither the engine nor a shared semantic module.

Requires Python 3.10 or later; imports are exclusively from the standard library.

```sh
python engine.py probes/02-three-media.json --output result.json
python checker.py probes/02-three-media.json result.json
python test_suite.py
```

Python entry points are `engine.solve(spec) -> dict` and `checker.verify(spec, result) -> dict`. The checker returns a verification summary when every mathematical assertion passes and raises an exception on a failed assertion. Both command-line programs return a nonzero exit status on invalid input; the checker also returns nonzero on an incorrect result. Engine standard output is JSON when `--output` is omitted.

**Exact universe.** A family is a finite rational Cartesian grid, optionally restricted by a Boolean arithmetic formula, equipped with specified native formulas and reader primitives. All finite tables, expressions, and grids are input data. There is no subject-name dispatch, supplied candidate map, hidden search cutoff, floating-point computation, or weighted score aggregating Pareto objectives. The procedure is exhaustive for these inputs. It does not search all rational coordinates, all formulas, arbitrary real geometry, or unbounded numbers of linked views.

Subjects are nonempty. Nullary operations, nullary relations, nullary tasks, nullary primitives, zero-dimensional domains, empty filtered domains, and an empty family menu are allowed. All arities and dimensions are finite. Resource exhaustion is an execution failure, never a mathematical infeasibility verdict.

## 2. JSON values and indexing

A rational input is either a JSON integer, a signed integer string, or a string `p/q` with integer numerator and an unsigned positive integer denominator. Examples are `2`, `"-3"`, `"1/4"`, and `"-2/3"`. Booleans are not numbers. Decimal strings and JSON floating-point literals are rejected, including in otherwise unused input fields. Output rationals use canonical strings with a positive denominator: `"0/1"`, `"1/1"`, `"3/2"`. Infinite optimal cost is `null`; it is never a floating-point infinity.

Task answers are Boolean, integer, or string labels. Equality distinguishes their types: `true`, `1`, and `"1"` are three different answers. Any finite answer set can be labeled this way. Expression values are exact numbers, Booleans, or finite tuples of such values; tuple equality is recursive and type sensitive.

For `n` elements, table entries follow lexicographic order on `range(n)^arity`, with the last index changing fastest. A nullary table has one entry. Element names have no mathematical role; positions in the element list identify table indices.

For example, a binary operation on three elements has nine entries corresponding to

| Index | Arguments |
|---:|---|
| 0 | `(0,0)` |
| 1 | `(0,1)` |
| 2 | `(0,2)` |
| 3 | `(1,0)` |
| 4 | `(1,1)` |
| 5 | `(1,2)` |
| 6 | `(2,0)` |
| 7 | `(2,1)` |
| 8 | `(2,2)` |

A partition is a restricted-growth list of block indices in element order. For instance, `[0,1,0,2]` denotes blocks `{0,2}`, `{1}`, `{3}`. Labels identify blocks, not ranks or geometry.

## 3. Top-level input

| Field | Type | Requirement/default |
|---|---|---|
| `schema_version` | integer | Exactly `1` |
| `subject` | record | Required |
| `tasks` | list of task records | Required; nonempty |
| `families` | list of family records | Required; may be empty |
| `profiles` | list of reader records | Required; nonempty |
| `laws` | list of identity records | Default `[]` |
| `linked` | Boolean | Default `false` |

Names are nonempty strings. Names must be unique within each named list or signature map; names in different namespaces may coincide. Every reference must resolve in the appropriate namespace. Unrecognized extra fields have no semantic effect, but are still subject to the ban on floating-point input.

### 3.1 Subject

`subject` has:

| Field | Value |
|---|---|
| `elements` | Nonempty list of distinct opaque strings |
| `operations` | Map from operation name to `{arity, table}`; default `{}` |
| `relations` | Map from relation name to `{arity, table}`; default `{}` |

An operation table returns element indices. A relation table returns Boolean truth values. Relation preservation means both preservation and reflection: native and subject truth values must agree for every argument tuple.

### 3.2 Tasks

Each task has `name`, nonnegative integer `arity`, and a complete `table`. Optional `required_operations` and `required_relations` list subject symbols; both default to `[]`.

For a task `T:A^r -> Y`, a partition `theta` is task-sufficient when replacing any argument by an element of the same block preserves `T`. Thus the exact condition is `theta^r ⊆ ker(T)`. Required operations must descend to the quotient. Required relations must have constant truth values on each product of blocks.

The engine computes one coarsest congruence per task and, if multiple tasks are present, one for the full brief with the union of required signatures. Different task declarations may require different operational signatures.

### 3.3 Family grammars

Each family has:

| Field | Value |
|---|---|
| `name` | Family identifier |
| `axes` | List of nonempty lists of distinct rational numbers |
| `filter` | Optional unary Boolean expression |
| `operations` | Map from subject operation name to native expression; default `{}` |
| `relations` | Map from subject relation name to native Boolean expression; default `{}` |
| `cues` | List of relation names with native formulas; default `[]` |
| `primitives` | List of reader primitive records; default `[]` |

The domain `D` is the lexicographically enumerated Cartesian product of the axes, in the declared axis-value order, retaining precisely the points satisfying `filter`. `axes: []` generates the single empty tuple, of dimension zero. A filter may produce an empty domain. The reported dimension is the number of axes: ambient coordinate dimension, not an inferred minimal embedding dimension.

Native formulas receive point tuples, never source element indices or task tables. A native operation returns a point tuple of the declared dimension. Its formula may leave `D` on some inputs; a candidate is operationally valid only when the formula preserves its image exactly. Such partial ambient behavior cannot certify full-domain law absorption.

For a synthesized map `phi:A -> D`, each declared cue `R` must satisfy

`native_R(phi(a1), ..., phi(ak)) = subject_R(a1, ..., ak)`

on **every** source tuple. Maps violating a cue are not admitted. Every admitted candidate therefore has zero unwarranted cues in this explicit semantic vocabulary. The declaration does not claim that every possible distance, angle, numerical label, or other undeclared geometric coincidence is a visible semantic cue. A mathematically grounded cue can be irrelevant to a particular task without being unwarranted.

A candidate is admitted if it satisfies all cues and is task-sufficient and operationally valid for at least one requested task. It need not satisfy every task. Its verdicts are reported separately for every task and profile. It is faithful on its actual image to the quotient by its own kernel. It is injective on the original subject exactly when that kernel is the discrete partition.

**Synthesis is exhaustive.** The engine enumerates every admissible congruence refining a task's coarsest congruence and every injective placement of its quotient into `D`. The checker independently enumerates `D^A` and filters by the semantic conditions. Searching only the coarsest quotient would be incorrect; probe 06 exhibits the failure.

### 3.4 Native expression language

An expression is a rational/Boolean literal or one of the following JSON arrays. `e`, `a`, `b` stand for complete subexpressions in this table, not literal input tokens.

| Form | Semantics |
|---|---|
| `["arg", i]` | Entire point tuple at argument index `i` |
| `["coord", e, i]` | Coordinate `i` of the tuple returned by `e` |
| `["tuple", e1, ..., ek]` | Tuple of evaluated values; may be empty |
| `["add", e1, ..., ek]` | Scalar sum; empty sum is `0` |
| `["mul", e1, ..., ek]` | Scalar product; empty product is `1` |
| `["sub", a, b]` | Scalar difference |
| `["neg", a]` | Scalar negation |
| `["mod", a, m]` | Integer remainder; both arguments must be integers and `m>0` |
| `["floor", a]` | Exact integer floor of a rational |
| `["min", e1, ..., ek]` | Scalar minimum; at least one operand |
| `["max", e1, ..., ek]` | Scalar maximum; at least one operand |
| `["eq", a, b]` | Recursive type-sensitive equality |
| `["le", a, b]` | Scalar `a <= b` |
| `["lt", a, b]` | Scalar `a < b` |
| `["and", e1, ..., ek]` | Boolean conjunction; empty conjunction is true |
| `["or", e1, ..., ek]` | Boolean disjunction; empty disjunction is false |
| `["not", a]` | Boolean negation |
| `["if", c, a, b]` | Evaluate `a` if Boolean `c` is true, otherwise evaluate `b` |

Indices are nonnegative literal integers and must be in range. Arithmetic is scalar; vector operations require explicit tuple construction. Predicates require actual Booleans, not Python truthiness. Except for the selected branch of `if`, operands are evaluated eagerly. There is no evaluation of Python source, arbitrary function call, source-label lookup, or task-table access.

This is a declarative native interface. Exact evaluation and bounded expressions do not constitute a universal test of whether someone historically encoded a lookup table in numerical constants. The constructive witnesses use the formulas proved in `PROOFS.md`.

### 3.5 Paid reader primitives

A primitive record has:

| Field | Value |
|---|---|
| `name` | Identifier unique within its family |
| `arity` | Nonnegative integer |
| `expr` | Expression evaluated on that many point arguments |
| `resources` | Map from resource names to nonnegative rationals; default `{}` |

For a task of arity `r`, a primitive of arity `k` is instantiated at every member of `range(r)^k`. Repeated and reordered argument positions are allowed. A nullary primitive has one instantiation; a positive-arity primitive has none for a nullary task.

**Measurability is tested after instantiation.** An instantiated readout is available exactly when its result is constant on each fiber of its own view's observation tuple over all task worlds. A binary equality test instantiated as `p(x,x)` can therefore be available under a constant observation even if unrestricted `p(x,y)` is unavailable. In a linked pair, information from the other view does not license a local readout.

Only enabled, measurable readouts appear in cost certificates. Unmeasurable readouts are excluded; the engine never silently grants access to distinctions erased by observation.

### 3.6 Reader profiles

Each profile has `name` and these optional fields:

| Field | Meaning/default |
|---|---|
| `weights` | Nonnegative rational resource tariffs for `C_P`; default `{}` |
| `sequential_weights` | Resource tariffs for diagnostic `C_seq`; default `{}` |
| `observation` | Unary observation formula; default `["arg",0]` |
| `observations` | Family-name-to-observation overrides; default `{}` |
| `enabled_primitives` | Enabled primitive names; absent means every primitive |
| `switch_cost` | Cost for changing active view; default `0` |
| `coupling_cost` | One fixed charge per linked query; default `0` |
| `budget` | Optional maximum `C_P` |

A missing tariff is zero. The cost of one readout is the dot product of its resource record and the selected tariff record. These tariffs define the primitive-access model; they do not scalarize the multiple Pareto objectives. Zero-cost readouts are supported.

`O` specifies information potentially accessible through the reader interface. It does **not** reveal its entire value for free. The initial uncertainty is all of `A^r`; a reader acquires information by executing paid readouts. Computation and answer decoding after the reads have no additional tariff. These are formal reader assumptions, not empirical estimates of attention or perception.

`C_seq` repeats the exact optimization with `sequential_weights` and the same numerical link charges. It is reported separately and is not an unchanged Pareto coordinate in a modality comparison. Including a conflicting fixed `C_seq` axis would prevent the requested reversal.

### 3.7 Ambient law declarations

Each law has `name`, nonnegative `variables`, terms `lhs`, `rhs`, and nonnegative integer `tier`. A term is `["var",i]` or `["call",operation_name,term1,...,termk]`, with exactly the declared operation arity.

A law is reported as absorbed only if all four conditions hold:

1. The identity holds for every assignment in the original subject.
2. Every operation in the law has a native formula and is preserved on the candidate image.
3. Every referenced native operation is closed on the **full family domain** `D`.
4. The native identity holds for every assignment in `D^variables`.

Truth only on the chosen image does not establish ambient absorption. Failed identities are omitted from `absorbed_laws`; they are not assumed from the supplied tier. The tier is the maximum tier of the identities actually validated, or zero if none are validated. The numerical tier order is supplied with the brief; the output also retains exact law names. This is an explicit finite identity audit, not discovery of every universal Horn law of an unrestricted geometry.

## 4. Exact linked-view class

If `linked` is true, generate both orientations of each pair of distinct admitted candidate records satisfying:

- their kernels on `A` are equal;
- both preserve every operation and relation required by any task in the brief.

A link sends `phi_left(a)` to `phi_right(a)`. Equal kernels make this a well-defined bijection with the displayed inverse. Required operations commute with it, and required relation truth values agree. A pair of quotients with unequal kernels cannot have mutually inverse commuting maps on its images; such a pair is not silently given an extra identity key.

The active view starts at the left view, indexed `0`. A readout on the other view adds `switch_cost` and changes the active view. A linked query pays `coupling_cost` once, including a query with a constant answer. The optimizer permits adaptive mixed-view strategies and verifies them with the active-view state retained. Pure uninformative switching is unnecessary because the constant symmetric switching tariff satisfies the triangle inequality.

Linked dimension is the sum of the two ambient dimensions. Linked law names are the intersection of the two validated law-name lists; the tier is recomputed from that intersection. Pair admission depends on geometric kernels and operational validity, not on whether either individual observation channel is adequate. Two individually inadequate observations may become adequate jointly, as tested.

## 5. Output

Top-level fields are:

| Field | Contents |
|---|---|
| `schema_version` | `1` |
| `subject_size` | Number of subject elements |
| `quotients` | Coarsest congruences and induced tables |
| `candidates` | Every admitted single-view map |
| `links` | Every certified ordered pair in the declared link class |
| `evaluations` | One exact record per map/pair, task and profile |
| `frontiers` | Task/profile Pareto sets, including budget-restricted sets |
| `briefs` | Whole-brief worst-task costs and linked dominance results |
| `comparisons` | Task changes, modality reversals and simultaneous optima |
| `obstructions` | Complete single-view budget-infeasibility coverage |
| `enumeration` | Generated finite domains, counts, and universe name |

### 5.1 Quotients

Each record has:

- `tasks`: the brief's task names;
- `partition`, `blocks`: exact congruence classes;
- `operations`, `relations`: induced tables for the union of the brief's required signatures;
- `tasks_on_quotient`: induced task tables keyed by task name;
- `refinement_trace`: initial contextual partition followed by every strict refinement, ending at the fixed point.

The first records correspond to singleton tasks in input order. If there is more than one task, the final record is their joint brief. The initial partition compares every one-variable section of each task and required relation. Each next partition also compares current block labels after every elementary translation of a required operation. A trace with one partition is a fixed point immediately. The independent checker additionally enumerates all partitions and verifies that every admissible congruence refines the reported one.

### 5.2 Single-view maps

Each candidate has `id` (`c0`, `c1`, ...), `family`, `map`, `kernel`, `dimension`, `preserved_operations`, `preserved_relations`, `absorbed_laws`, `absorbed_law_tier`, and `cue_warrant:true`.

`map[a]` is the index of the generated domain point assigned to element index `a`. The list is synthesized, not supplied. Candidate order is family input order followed by lexicographic order of maps. Preserved-symbol and law-name lists are sorted. All equal Pareto vectors remain separate candidates.

`enumeration.family_domains[family]` lists domain points as lists of canonical rational strings. `candidate_counts[family]` gives the exact admitted-map count. `universe` is the literal string `finite_grid_all_task_sufficient_maps`.

### 5.3 Links

A link record has `id` (`l0`, ...), `left`, `right`, `kernel`, `forward`, `backward`, `dimension`, `absorbed_laws`, `absorbed_law_tier`, and `cue_warrant:true`.

`forward` lists `[left_point_index,right_point_index]`; `backward` lists the reversed pairs. Each list is sorted by its first coordinate. These are maps on the images, not on unused domain points. IDs refer to single-view candidates. All ordered admissible pairs are retained, including distinct maps from the same family.

### 5.4 Task/profile evaluations

| Field | Meaning |
|---|---|
| `id`, `kind` | Single or linked record; kind is `single` or `linked` |
| `task`, `profile` | Names identifying the calculation |
| `task_soundness` | Task factors through the geometric map on argument tuples |
| `operational_soundness` | Every required native operation/relation is preserved in every participating view |
| `cue_warrant` | Every declared cue is grounded; true for all admitted records |
| `kernel_adequacy` | Task factors through the single/joint observation tuple |
| `primitive_adequacy` | All available readout results jointly determine the task |
| `observation_witness` | Two task-world indices with equal observation and different answers, or `null` |
| `primitive_witness` | Two worlds with equal results under every available readout and different answers, or `null` |
| `C_P`, `C_seq` | Exact worst-case adaptive costs, or `null` for infinity |
| `dimension`, `absorbed_laws`, `absorbed_law_tier` | Structural metrics copied from the map/pair |
| `within_budget` | All feasibility conditions hold, and `C_P` is within the optional cap |
| `certificate_P`, `certificate_seq` | Complete Bellman certificates |

Task-world indices follow the same lexicographic product convention as task tables. A finite read cost does not excuse missing operational support. `within_budget` is false for any semantically or operationally invalid candidate, even if its numerical read cost is below the budget.

### 5.5 Bellman certificates

A certificate has `actions`, `states`, `root_mask`, `root_view:0`, and `overhead`.

Each action has:

- `id`: `v{view}:p{primitive_position}:` followed by comma-separated query-argument positions;
- `view`: zero or one;
- `cost`: its exact tariff, excluding switching and coupling;
- `blocks`: positive integer bitmasks of its response fibers, ordered by the smallest world index in each fiber.

Bit `i` denotes task world `i`. Primitive names do not determine IDs; their list positions do. Nullary actions have an empty suffix after the final colon. Actions that are constant at the root may be listed; they cannot improve a Bellman state.

Each state has `mask`, `view`, `cost`, and `choice`. The cost excludes the one-time `overhead`. Constant-answer states have cost `"0/1"` and `choice:null`. Infinite states have both cost and choice `null`. Other states name an action attaining their optimum; any tie is valid.

The certificate lists **every** state reachable by taking an informative action outcome from a nonterminal state, not merely the states in one chosen optimal strategy. States are sorted by `(mask,view)`. Every informative action produces proper subsets. The checker verifies complete reachability, reconstructs every action from formulas, then verifies the Bellman minimum using induction in subset size. Thus the certificate proves both an upper bound and the matching lower bound.

For a state `(S,v)`, the alternative using action `a` on view `w` costs

`a.cost + (switch_cost if v != w else 0) + max(child.cost)`.

A child with infinite cost makes that alternative infinite. No finite alternative means an infinite state. `C_P` equals root cost plus `overhead` when finite. Overhead is zero for a single map and the profile's coupling charge for a linked pair. Sequential certificates use the same action fibers with repriced readouts.

### 5.6 Pareto frontiers

Only fully feasible records participate. The Pareto axes are:

- minimize `C_P`;
- minimize ambient `dimension`;
- maximize verified `absorbed_law_tier`.

No weighted scalar combines these axes. Soundness, observation adequacy, primitive adequacy, operational validity and cue warrant are feasibility requirements and remain explicit output fields. `C_seq` is diagnostic.

For each task/profile, `members` lists all nondominated records, including links; `single_members` restricts to single maps. `budget_members` and `single_budget_members` compute the same frontiers after enforcing the budget. A budget does not alter the unrestricted frontiers. Equal vectors are all retained.

### 5.7 Whole-brief comparison

Each profile has a `briefs` record with `profile`, `tasks`, `scores`, `frontier`, and `linked_strictly_better_than_all_singles`.

A score gives `id`, `kind`, `sound`, `cue_warrant`, and `worst_cost`, the maximum task read cost. If any task is infeasible, the effective brief cost is infinite and is reported as `null`, including operational invalidity with otherwise finite access prices. Raw computational costs remain in the individual `evaluations`. This convention makes the stated soundness/warrant/cost comparison literal componentwise Pareto dominance.

The brief frontier compares the question's specified triple: worst-task read cost, cue warrant, and soundness. It does not add display dimension to that particular comparison. Among sound warranted records it retains every minimum worst-cost record. The optional budget is not used in this unrestricted comparison.

Each strict linked-dominance entry gives a link `id`, its `linked_cost`, and `single_lower_bound`, the minimum worst-task cost among feasible singles. Every feasible single therefore costs at least that bound. If no single is feasible, the lower bound is `null` and the feasible pair improves soundness. An infeasible single cannot defeat a fully sound pair.

### 5.8 Comparison certificates

`comparisons` has:

| Field | Records |
|---|---|
| `task_shifts` | For each profile and unordered task pair: `profile`, `from_task`, `to_task`, both single-view frontiers and their `common` IDs |
| `modality_flips` | For each strict reversal: `task`, `profile_a`, `profile_b`, candidate IDs `a,b`, and costs `[aPa,bPa,aPb,bPb]` |
| `no_single_winner` | For each profile: `tasks`, each task's `minimum_costs`, all corresponding single-view `minimizers`, and their `common` intersection |

All unordered task pairs are reported, including unchanged frontiers. All profiles receive a simultaneous-optimum record, including a nonempty intersection or a one-task brief. A modality reversal requires strict Pareto dominance in both opposite directions and feasibility at both profiles. The two profiles occur in input order; candidate orientation is chosen so `a` dominates `b` in the first profile. No metric is inferred from names.

### 5.9 Obstructions

An obstruction is emitted for each task/profile with no budget-feasible **single-view** map. Linked feasibility is still visible in other output sections. Each obstruction has `task`, `profile`, `budget`, `coverage`, and `empty_families`.

Coverage lists every admitted single candidate, with `id`, `reason`, `witness`, and `lower_bound`. Reasons are chosen in this order:

1. `operation`: required native signature support fails;
2. `task`: the task does not factor through the map;
3. `observation_kernel`: an observation-indistinguishable pair has different answers;
4. `primitive_kernel`: a pair indistinguishable by every available readout has different answers;
5. `budget`: the exact finite optimum exceeds the cap.

Kernel reasons include a pair of task-world indices. Other reasons use `witness:null`, with full tables and cost certificates supplying their verification. `lower_bound` repeats `C_P`, including `null` for infinite cost. A finite budget obstruction has a Bellman-certified lower bound strictly greater than the supplied budget.

`empty_families` lists families admitting no candidate for any requested task. For a family admitting some other task but not this one, its candidate evaluations supply the necessary failure coverage. The independent all-function enumeration proves that no admissible map was omitted. When no map exists at all, `coverage` is empty and the menu's empty families and exhaustive domain calculation certify nonembedding.

## 6. Complete minimal example

This input asks to distinguish two opaque states using a one-dimensional rational grid. It supplies no placement. Both bijections are synthesized, each with exact cost one.

```json
{
  "schema_version": 1,
  "subject": {
    "elements": ["alpha", "beta"],
    "operations": {},
    "relations": {}
  },
  "tasks": [
    {"name": "classify", "arity": 1, "table": ["left", "right"]}
  ],
  "families": [
    {
      "name": "line",
      "axes": [[0, 1]],
      "primitives": [
        {
          "name": "read",
          "arity": 1,
          "expr": ["arg", 0],
          "resources": {"access": 1}
        }
      ]
    }
  ],
  "profiles": [
    {
      "name": "reader",
      "weights": {"access": 1},
      "sequential_weights": {"access": 1}
    }
  ]
}
```

The coarsest congruence is `[0,1]`; the maps are `[0,1]` and `[1,0]`; their dimensions are one, costs are `"1/1"`, law tiers are zero, and both are on the frontier. Full multi-task, structural, geometric, modality, linked and obstruction examples are supplied in `probes/`.

## 7. Renaming and reproducible mathematics

Coherently relabeling elements and signature symbols transports congruences, maps, laws, query states, link bijections and frontiers. The same holds for renaming task/profile/family/primitive/resource identifiers with all references updated. Reordering declarations or axis-value enumerations can change numeric IDs; compare actual transported points and mathematical sets, not serialized names or an arbitrary optimal-choice tie.

`test_suite.py` performs this transport on all six fixtures under four deterministic randomized permutations each. It also compares coarsest congruences against a separate exhaustive partition oracle on thirty randomized finite subjects and verifies adaptive, nullary, observation, relational, law-absorption and Pareto edge cases. The suite uses generated mathematical examples; it does not use hashes, manifests, byte commitments, or security/forgery testing.
