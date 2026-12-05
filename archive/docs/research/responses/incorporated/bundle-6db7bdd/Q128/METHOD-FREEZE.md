# Q128-04 method freeze: derive and use contextual response maps

This contract fixes the native interface, constructors, uses, physical model,
discovery test, handoff semantics, and applicability before the fresh native
subject is selected. The compiler will also be sealed before inspecting that
subject. Later changes must be documented and cannot be relabelled as part of
this precommitment.

## 1. Native class and exact input

The native class is a finite many-sorted total algebra and a typed acyclic
calculation with individually identified editable input records. Internal
calculation vertices may be referenced more than once. A reference to the
same input record is not a copy with an independently editable value.

Input JSON fields:

- schema: exactly "q128-04.native-circuit/1".
- name: descriptive string, never a dispatch key.
- sorts: ordered records {id: string, values: [distinct string,...]}, nonempty
  sorts and nonempty domains, with distinct sort IDs.
- operations: ordered records {id: string, arguments: [sort-ID,...],
  result: sort-ID, table: [{arguments: [value,...], value: value},...]}.
  Operation IDs are distinct. Each operation table is total and single-valued on its typed argument
  product. Zero-argument operations are permitted.
- inputs: ordered records {id: string, sort: sort-ID, value: value,
  editable: boolean}, with distinct IDs.
- nodes: ordered records {id: string, operation: operation-ID,
  arguments: [reference,...]}, with distinct node IDs. A reference is exactly
  {input: input-ID}, {node: node-ID}, or
  {constant: {sort: sort-ID, value: value}}. The node-reference graph must be
  acyclic. Serialization order need not be a topological order.
- output: one typed reference.
- use: {scope_permission: "single_only" or "uniform_equal_inputs"}.

The native state is a complete value assignment to the fixed input-record
identities. Its whole value is the output of the typed calculation. The
native class permits every well-typed input assignment; no additional
state-legality predicate or undeclared intervention guard is assumed. The
source author supplies the native algebra, calculation, record identities,
current values, and permitted editing discipline. These are substantial
native data. No proposed intermediate kind, partition of records, grouping,
view, chart coordinates, mark correspondence, query instance, or target is
supplied. Intensional mathematics-to-table translation must be documented
and independently checked.

## 2. Declared native uses, chosen after construction

The reader may later choose any editable input record p, any target set of
native output values T, and whether a genuine change is required. There are
three explicit scope commitments:

- one: change just p;
- chosen: use a reader-specified eligible set K containing p;
- discover: derive every eligible set K containing p, with no supplied K.

An eligible K is nonempty, editable, and all its records have the same sort
and the same current value a. With single_only permission only singleton
sets are eligible. With uniform_equal_inputs permission every such set is
eligible. This is permission for a prospective simultaneous assignment of
one replacement value to those distinct records. It does not assert that
the records were one native record, copies made by one historical act, or
an already existing parameter.

A substitution query supplies replacement v and returns the exact native
updated assignment nu[K <- v], plus its whole output. An achievement query
supplies T and returns EVERY legal (K,v,updated-assignment) with whole
output in T, removing v=a if a genuine change is requested. Also report
the inclusion-minimal successful scopes; do not discard other legal
realizations or silently select one minimum.

An unresolved choice between scopes or replacement values is an exact
realization fiber. The reader can inspect it and commit to one member. The
record p alone never implies a collective scope.

After an edit, queries can continue on the new assignment. A retained scope
must be revalidated against the current values. A stale context/assignment
version must be rejected or explicitly rebased; never reuse its old
response as if the whole were unchanged.

## 3. Generic mathematical constructors

For each sort s of an editable input, derive the finite unary polynomial
algebra P_s(t) of maps D_s -> D_t:

1. Include every constant function into every native sort, and identity on s.
2. For each native operation f:t1*...*tr -> t, close under pointwise
   application (g1,...,gr) |-> (x |-> f(g1(x),...,gr(x))).
3. Identify maps exactly by their source sort, result sort, and complete native-value tables; retain
   construction witnesses. Iterate until every operation is closed.

The total number of possible typed maps is bounded by
sum_t |D_t|^|D_s|, so exhaustive closure terminates. This constructor is
supplied mathematical design work. The input does not supply the resulting
functions, effect classes, or their useful grouping.

For assignment nu and eligible K of sort s, derive the context response
F_(nu,K)(v)=eval(nu[K <- v]) by topological propagation: selected input
records become identity, other inputs and constants become constant maps,
and calculation vertices use the pointwise lifted operations.

Repeated references preserve the same input binding; uniform editing of
several distinct input records is a different, explicitly selected binding.
Group scopes only when their COMPLETE response functions are equal. Equal
response is equality of whole-output behavior, not equality of native
updated assignments. Retain every scope witness.

The bank includes maps realizable by some term; a reader may use a map for
this calculation only with its actual (nu,K) derivation. A freely chosen
map from the bank is not a licensed edit of this whole.

## 4. How a useful transition is discovered

Before a query, compile the primitive operation incidence tables, unary
function bank, and the current assignment's eligible scope-to-response
derivations. The generic bank remains sufficient after any later assignment
edit; recompute the relevant context derivation using the same compiled
operation tables and newly selected constants.

Partial sketches can evaluate candidate scopes at selected replacement
values. Agreement at current a is uninformative: every eligible scope
agrees with the present whole at a. A value at which two response maps
differ refutes merging their operational interpretations. Test all values
before certifying equality; report separating values.

At a later achievement query, derive the exact inverse fiber
F_(nu,K)^-1(T) for every eligible K containing p. Empty singleton fibers
and nonempty larger-scope fibers exhibit where a collective interpretation
enables an otherwise unavailable operation, PROVIDED collective editing is
permitted. Multiple minimal scopes remain actionable choices.

Choose between staying and switching using measured procedure costs,
including entry, teaching, orientation recovery, response reading, retained
scope/assignment evidence, return, native writes, and any context rebuild.
No claim of a canonical best geometry or human-time improvement is made.

## 5. Physical language and actual reader

Use one generic incidence painter. A typed finite map is an incidence table:
input tuples label rows, output native values label columns, and exactly one
binary site per row is marked. Function graphs use native replacement
values as inputs and whole values as outputs. A fiber groups input marks
by the output they reach. Native overview geometry is a typed directed
calculation graph with distinct input-record marks and ordered argument
ports; crossings do not create references. Spacing, node ordering, native
value order, and color are supplied conventions.

The actual reader receives compiled marks, keys, typed calculation
references, and the retained native assignment/commitment. It decodes
primitive/function maps from their displayed incidence marks, derives a
scope's response by the indicated pointwise composition, reads inverse
fibers, and returns by the actual assignment patch. It must not consult a
separate native evaluator or a query-to-answer cache at switches. Public
reusable response maps and their composition witnesses are allowed and
charged; source truth is checked independently only after the reader result.

The operation record includes algebra/model identity, assignment version,
selected input p, scope K or exact unresolved scope set, input sort/current
value, response derivation, intent (same substitution versus desired
effect), requested value/target set, and any reader choice. Return with a
chosen (K,v) changes exactly those native records. A full assignment may
be retained to resume; its storage and reads are explicit.

## 6. Costs and comparison policy

Report integer operation vectors, without treating unlike events as equal
human time: native translation/table entries; closure candidates and table
evaluations; scope enumeration and context composition; binary sites and
labels; taught conventions and alias definitions; record-ID/value reads;
primitive-map/response-site reads; fiber comparisons; orientation/entry/
return operations; retained records; native-value writes; rebuilds.

Compare all of:

- direct work on one native overview, including cached unaffected values;
- one rich overview with all the derived maps materialized, paying its
  construction/space/orientation price and avoiding view-switch cost;
- hand-authored projections with explicit linked identities and exactly
  the same qualified commitments (an authored copy can tie use costs);
- ordinary symbolic redescription, allowing a supplied simplified native
  formula or a named alias, and crediting that mathematical work.

For a transparent scalar policy use one unit for each charged discrete
reader action (map-row lookup, native-ID/value read, comparison, write,
entry or return), and report the vector underneath. Teaching is an initial
one-time cost; cold composition and warmed reusable maps are separate
regimes. A strict use-cost saving justifies a switch in the declared regime;
ties choose staying. Construction/space are separate lifecycle totals;
report the repeated-use crossover instead of hiding them.

The comparison is of explicitly implemented plans, not a proof of optimality
over all possible graphical or symbolic programs.

## 7. Coverage and limits to prove

- Least unary polynomial closure exists and terminates.
- Every derived F_(nu,K) has its stated native meaning, by node induction.
- Inverse fibers give exactly every promised substitution/achievement
  realization for every later legal p, T, K, and v.
- The retained operation record preserves exact native assignment identity
  or its explicitly enumerated remaining possibilities through entry,
  operation, return, rebase, and every finite composition of these steps.
- Two scopes can agree at current value yet differ under substitution.
- Even identical response maps can yield different native assignments;
  dropping K is unsound for native return.
- Dropping the actual scope-to-context derivation can offer bank functions
  that no permitted input edit realizes.
- Renaming native values/identities transports the whole construction.
  DAG unfolding is a presentation change only when repeated references
  keep the same editable input-record IDs. Other rewrites require a
  complete semantic equality certificate, not agreement at current values.
- Under a changed law, preserving a command and preserving its intended
  effect are distinct operations; compute and display both qualified
  continuations.
- A complete native overview has all information for unbounded
  calculation. Extra views need a declared operation/cost reason.

## 8. Fresh and control protocol

Freeze this file and the generic compiler before the compiler inspects the
fresh subject. An independent selector then supplies unrelated native
material, the source translation, native use, presentation variant, and
law/intention variant, but no useful grouping, derived function, view map,
or selected query. Avoid the supplied word example and the round03
ultrametric and Q191 abelian-group/function-band examples for discovery.

Compile and hash the model before an independent reader chooses the actual
input record, target, or substitution. Preserve every chosen query; do not
discard failures. Test the full entry/action/return/re-entry cycle and
check native results with an independently implemented evaluator. The
query class above may be known; its instances must be chosen afterward.

The supplied ABAB example is only a conformance control. Distinguish the
single input record from the original repeated-block-position scope.
After ABAB -> BBBB, retain the old two-position template role if that was
the commitment; recomputing BBBB's new primitive block B is a different
selection and must not silently redefine the old role.

## Pre-selection clarification record

Before compiler sealing and before any fresh subject was chosen, three
implicit typing conditions were made explicit: operation IDs are unique,
map equality includes source/result sorts, and every typed assignment is
native-legal in this class. The immediately preceding draft had SHA-256
3250c5031d914044c1901ce29f3f86e66088eb22adfc3c720c77850096f50529.
The final hash is recorded by the compiler seal and fresh selection record.
