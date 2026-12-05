# Q128-03 — Formal theory and scope of the frozen family construction

This document proves the construction fixed in `METHOD-FREEZE.md` (SHA-256 `0adf095d65081a8ddc5a5c15b5d9ce120793a10d03b7320a24e445d1922b6fd9`). The proofs use arbitrary finite native domains and relations; they do not depend on the independently selected fresh subject. Abstract counterexamples establish the scope boundaries.

## 1. Native interface and declared reconstruction language

Let the native field identities be a finite set `I`. Field `i` has a finite nonempty native domain `D_i`. Put

\[
X=\prod_{i\in I}D_i.
\]

The source defines a constraint-legal relation `L ⊆ X` by explicit finite constraint tables, and a focus `a ∈ L`. It also supplies the permitted variation semantics. In valid-replacement mode with editable fields `M`, put

\[
S=\{s\in L:s|_{I\setminus M}=a|_{I\setminus M}\}.
\]

In native-step mode, let `R ⊆ L × L` be the supplied directed steps and put `S=Reach_R(a)`, including the empty route to `a`. Every supplied edge must preserve the noneditable fields. Thus `S` is always finite and nonempty. Its members are the **admissible alternatives**, which need not equal all constraint-legal assignments. A ghost outside `S` may still belong to `L`.

The source must identify the fields and their domains. Translating a mathematical subject into these native fields is supplied work; the method documents it rather than claiming to discover it. No chart scope, product-factor partition, witness correspondence, or per-picture task allocation is supplied.

For a field scope `U ⊆ I`, a projection pane depicts

\[
R_U=\pi_U(S)\subseteq\prod_{i\in U}D_i.
\]

The frozen native-coordinate device admits every nonempty scope with `|U| ≤ k`. Its declared primary chart price is the number of binary sites, `∏_{i∈U}|D_i|`, plus `|U|` header registrations. A generic incidence painter puts a mark at precisely the displayed tuples in `R_U`. This is one uniform relational plotting rule. It supplies registration, a tuple coordinate convention, mark membership, and matching by native field identity; it does not supply which scopes are useful. Native value order supplies a display convention, not a new native law.

A family `H` has an explicit joint interpretation:

\[
J_H=\{x\in X:\forall U\in H,\ x|_U\in R_U\}
     =\bigcap_{U\in H}\pi_U^{-1}(R_U).
\tag{1}
\]

This natural-join rule is part of the derived family, with a certificate that `J_H=S`. It cannot remain an unstated assumption. Each pane being a correct projection does not itself prove the joint claim.

If the promise also requires distinguishing a selected complete assignment, retain observations of every field whose coordinate map is nonconstant on `S`. This is the visibility rule used by the implementation. A field constant on `S` is determined by the decoded alternative relation; a singleton native domain also determines its value directly. Requiring all fields with domains of size at least two would give the same exact portfolios: if such a field is constant on `S`, omitting it from every pane would let a ghost obtained by changing only that field pass the join. The implementation keeps the smaller, direct list of visibility demands.

## 2. Exact family synthesis as a ghost-exclusion cover

Call a tuple `z∈X\S` a ghost: it is not an admissible alternative for the declared variation, regardless of whether it separately satisfies the native constraints. For each admissible scope `U`, define

\[
G_U=\{z\in X\setminus S:z|_U\notin\pi_U(S)\}.
\]

**Theorem 1.** A family of admissible projection panes is exact precisely when its exclusion sets cover every ghost:

\[
J_H=S\iff\bigcup_{U\in H}G_U=X\setminus S.
\tag{2}
\]

**Proof.** Every true solution passes every projection pane, so `S⊆J_H` for all `H`. A tuple outside `S` fails the join test exactly when some selected pane excludes its restriction. Equation (2) follows. ∎

Thus a minimum-cost coherent family is an exact finite weighted-cover problem, not a hand-authored assignment of one task to each picture. Add field-visibility demands to the same cover if selected full-assignment identity is promised. The frozen method returns all covers minimizing its declared scalar price, with their separate site/header/chart-count vectors. It does not claim to enumerate every Pareto-optimal cover for all possible tariffs.

The returned tied covers are alternative portfolios. They must not be unioned into one enlarged permanent family. For example, two independent binary fields admit a single two-field chart of price `4+2=6`, and two unary charts of combined price `(2+1)+(2+1)=6`. Both are primary minimizers. If no promised reader advantage favors the two-chart organization, the one-chart organization suffices; retaining the tie in the certificate does not require showing both organizations permanently.

**Existence criterion.** There exists an exact family of admissible native-coordinate projection panes iff the join of every admissible projection equals `S`. A ghost surviving every admissible pane is a complete refusal certificate for that pane language. It also names the consequential missing question: whether that explicit tuple is an admissible alternative.

The arity-only version is `k`-decomposability. It is not complete for arbitrary encodings, derived tuple axes, additional predicates, or arbitrary graphical programs. Those are larger languages.

### Information limit of the same pane tables

Suppose a ghost `z` survives `H`. Then `S` and `S∪{z}` have identical projections on every scope in `H`. Their correct answer to “is `z` an admissible alternative?” differs. No decoder seeing only those pane tables can answer correctly for both native relations. An extra pane, source-law certificate, or derived relation distinguishing them is necessary.

The converse must be stated carefully. Even when `J_H=S`, the tables alone may also be projections of another relation: the full binary square and its diagonal have the same unary projections. What makes the emitted family an exact depiction of `S` is the explicit join denotation (1), warranted by the certificate. Any *valid output of this compiler* with those tables and that join rule has exactly the same denotation `J_H`; this is the relevant faithfulness statement.

### Ablation

For positive pane costs, every minimum exact family is inclusion-minimal. Delete a pane. Either the remaining join admits a ghost, or a field-visibility demand fails. If only visibility fails and the remaining lifted join is still `S`, choose an omitted field `i` with `|D_i|≥2` and any `s∈S`. Changing only coordinate `i` leaves every remaining pane test unchanged; exactness of their join makes the changed tuple another member of `S`. Thus two admissible alternatives have equal remaining observations. Every retained pane therefore buys a named capability: exclusion of an explicit inadmissible joint assignment or identification of the selected native assignment.

## 3. Derive independent blocks before overlapping relations

An exact disjoint factorization is a partition `P` of `I` satisfying

\[
S=\prod_{B\in P}\pi_B(S).
\]

For nonempty `S`, there is a unique finest such partition. This gives a principled separation between independently variable native blocks and coupled blocks.

**Proof.** A partition is exact iff `S` is closed under replacing any one of its blocks in one legal tuple by that block from another legal tuple. Suppose this holds for partitions `P` and `Q`. For `B∈P` and `C∈Q`, start with `a,b∈S`. First replace block `B` of `a` by `b|_B`, obtaining `v∈S`. Then replace block `C` of `a` by `v|_C`. The result agrees with `b` exactly on `B∩C` and with `a` elsewhere. Thus every intersection block admits substitution. Repeated substitutions prove that the common refinement is also an exact factorization. The finite meet of all exact partitions is therefore the unique finest one. ∎

A full-tuple equality test is required. Pairwise dependence is insufficient: the even-parity relation on three binary fields has rectangular projections on every pair, but no nontrivial Cartesian-product split. A graph built only from dependent pairs would falsely call its fields independent.

The factor partition is interpretive evidence. The frozen optimization still compares every device-admissible scope, including scopes crossing independent blocks; it does not restrict candidates to the factor blocks. The native constraints may already have supplied scopes, but the algorithm does not merely use that authored decomposition. It derives `S`, tests all device-admissible scopes, and calculates the family anew.

## 4. A systematic related-kind fallback

If small native-coordinate panes cannot express `S` exactly, introduce the derived witness kind

\[
W=S
\]

whose members are complete admissible alternatives, and derive incidence relations

\[
E_i\subseteq W\times D_i,
\qquad E_i(w,a)\iff w_i=a.
\]

Then

\[
x\in S\iff\exists w\in W\;\bigwedge_{i\in I}E_i(w,x_i).
\tag{3}
\]

The incidences can be displayed as **one coherent board** whose rows are witness IDs and whose columns are tagged native values `(i,v)`. A cell is marked exactly when `w_i=v`; each row has exactly one mark in each native-field group. Reading those marks reconstructs the entire native tuple denoted by the row. There is no additional free native-tuple lookup table. The board uses the same generic incidence painter. The common-row binding is derived from the identity of `w`; no map between finished pictures is input.

If this board alone meets the promised exploration uses, retain it as the adequate view. The failed native-coordinate charts may be shown as a diagnostic argument, but do not remain as unnecessary permanent views. The witness board is an expressly allowed extension when `allow_witness_ids` is true. It is not part of the optimum over native-coordinate projection panes.

The quantifier binding is consequential. Replacing (3) by

\[
\bigwedge_i\exists w_i\in W\ E_i(w_i,x_i)
\]

forgets the common witness and gives the product of unary projections. Each incidence may remain individually decoded correctly while the altered binding admits inadmissible global assignments. In the fallback case, a ghost surviving all admissible native panes also survives every unary projection, since `k≥1`. Therefore that same ghost passes the independently quantified incidences and fails the common-witness board. This is a constructive, exact joint-meaning test.

Charge the derived domain's `|S|` rows, native witness identifiers, marks, identity tests, and scans. If arbitrary tuple identifiers are free, a pane-arity lower bound is meaningless: a single packed tuple coordinate can encode the entire relation. The related-kind construction therefore supplies an explicit next action after an arity refusal; it does not invalidate the refusal's stated scope.

## 5. The surrounding space and licensed alternatives

Given the source focus `a∈S` and a partial pin assignment `c` on fields `C⊆I`, define the native fiber

\[
S_c=\{s\in S:s|_C=c\}.
\]

Its members are exactly the admissible alternatives matching the pins. If it is empty, the method reports that fact; it does not invent an alternative. The source focus remains fixed and legal; it need not satisfy a later exploration pin. Pins filter endpoints. They do not alter native transition permissions, and they do not by themselves require a route to remain in the pin-filtered subset.

This solution fiber is a derived set of alternatives, not a second depiction of the single candidate. Its projection panes, witnesses, and selected assignments inherit the preceding construction. An alternative tells the reader its exact agreement and difference with `a`; these differences can be read from aligned native field values.

Validity alone does not specify temporal or causal reachability. If the intended question is “what can this state become by the permitted commands?”, the native brief must supply those commands or their exact transition relation. Use its reachable fiber. If the purpose instead authorizes simultaneous coordinate replacement subject to final validity, the following canonical patch decomposition is available.

### Atomic endpoint patches

For `s,t∈S` in valid-replacement mode, define the endpoint interval

\[
I(s,t)=\{u\in X:\forall i,\ u_i\in\{s_i,t_i\}\}.
\]

Connect distinct `s,t` exactly when

\[
I(s,t)\cap S=\{s,t\}.
\tag{4}
\]

The edge is a legal simultaneous replacement that cannot be factored through a third legal assignment using only those endpoint values.

**Theorem 2.** Every pair in `S` is connected by these atomic patches. The same statement holds within any nonempty pin fiber if both endpoints belong to it and its own interval test is used. A path can be chosen so that each differing field changes exactly once, from its initial to its final value.

**Proof.** If `s=t`, use the empty path. Otherwise induct on the positive number of differing fields. If (4) holds, use the direct edge. Otherwise choose a third member `u` of `S` in the endpoint interval. Both `diff(s,u)` and `diff(u,t)` are proper subsets of `diff(s,t)`, and they partition it, because each coordinate of `u` chooses an endpoint value. Apply induction to both subpairs and concatenate. Every change is to its final value, and no coordinate is changed twice. ∎

Consequently any additive cost of changing fields has a path attaining the direct endpoint change cost. This does not include per-step overhead or other interaction costs. Those require their own tariff.

Do not replace (4) by globally support-minimal outgoing moves in a multivalued source. For

\[
S=\{(0,0),(1,0),(2,2),(2,3)\},
\]

the first two tuples have a smaller legal change in the first coordinate, and the last two have a smaller legal change in the second. Those globally support-minimal moves form two disconnected pairs. Endpoint-relative atomic patches avoid that error.

The patch graph is derived from native constraints and the declared replacement semantics. If the native brief provides a different actual transition relation, that relation governs reachability. Constraint-valid patches are not silently substituted for native actions.

## 6. Exact stopping for the whole purpose

If the promised purposes are finite computations determined by `S`, the native domains, active pins, and the selected alternative, then an exact family reconstructing those data is sufficient. In particular it supports admissibility tests, listing all compatible alternatives, complete native witness extraction, comparison with focus, and preservation of the same selected alternative during view changes. If an additional finite cost function is supplied, exact minimization over the compatible set is a further consequence of the same information; the frozen purpose does not promise a particular optimization speed.

### All pin contexts and all finite update sequences

For a partial pin map `c`, define `S_c` as in §5. If `S=J_H`, then

\[
S_c=\{x\in X:x|_{\operatorname{dom}(c)}=c\ \land\ \forall U\in H,\ x|_U\in R_U\}.
\tag{5}
\]

Equation (5) proves exactness simultaneously for every partial map; there are `∏_i(|D_i|+1)` such contexts. A reader can reconstruct `S` from the incidence marks, retain it as an immutable base, and evaluate (5) whenever the active pin map changes. A pin insertion or replacement updates the partial map; a deletion removes that binding. Native coordinate domains and current pin values supply all arguments to (5).

If the UI instead permits several active equality pins on one coordinate, retain the actual finite set of equalities. Interpret (5) as their conjunction; a contradictory set gives the empty alternative set. There are at most `2^(Σ_i |D_i|)` such pin sets. This is a larger syntactic context space but the same reconstruction proof. The implementation must state which update convention it uses.

For selection, retain either a particular `s∈S_c` or the full compatible set if only a partial choice has been made. A selected chart tuple `t` intersects the retained set with `π_U^{-1}(t)`. A transfer to another chart reads `π_V` of the same remaining assignments. A uniquely retained `s` therefore transfers deterministically; a non-singleton retained set transfers to its exact image and reports ambiguity.

**Theorem 3.** Every finite sequence of these pin updates, selections, and view transfers has exactly the same alternatives and native selected values whether performed through the emitted family or directly on `S`.

**Proof.** Initially the decoded family is `S` by the join certificate or common-witness theorem. Each pin update recomputes the same predicate-defined subset of that base. Each selection intersects with the same native equality predicate. Each transfer applies the same native projection to the same assignments. Induction on the finite command sequence preserves equality of the entire joint state, including any selected native assignment. ∎

Deletion requires the retained base or an equivalent ability to reconstruct it. Filtering only the current subset is insufficient: adding a pin can discard alternatives, and deleting it must restore them. A proof for adding pins alone is not the all-update theorem.

### Route evidence in native-step mode

An exact `S` board describes reachable endpoints, but not their licensed routes. Two different supplied step relations can have the same `S`. The frozen contract separately retains a checked path from focus to every reachable endpoint. When a route is requested, a one-off argument displays its successive native assignments and licensed step evidence, or the reader performs a charged search of the supplied relation.

Every retained path must start at the fixed focus, end at its recorded endpoint, and have every consecutive pair in the native step relation. Reachability closure ensures every endpoint of `S` has such a path. These conditions add the route part of the STOP certificate. A diagram of `S` alone cannot replace them. The paths are witnesses of possible execution, not records of an actual past execution.

The promise is endpoint exploration from the fixed source focus. It does not imply a route from every selected alternative to every other, or a route whose intermediate vertices satisfy arbitrary newly added pins. Those are different queries requiring additional checks.

This is a decidability and information-completeness claim, not an efficient-reader claim. Enumerating a join, a fiber, or minimum-cost repairs may take exponential time. Charge that work.

For a bounded reader, define the allowed observation/actions and solve the combined finite reader problem on the synthesized family. It is possible that exact information exists but the required answer cannot be extracted within the budget. Return the unresolved scenarios and query as the stopping counterexample, or add a justified materialized relation/graph and pay its construction and storage cost.

An additional graph defined solely from `S` adds no information if the reader already reconstructs all of `S` and has free unlimited computation. Its honest benefit must be reduced extraction cost, an explicit action/witness interface, or satisfaction of a bounded-reader requirement. If none of these is promised, retain just one adequate exact depiction or exact relation family, and produce argument diagrams only when used. A native-step relation is different: it is extra native evidence not determined by its reachable set. The strongest hand-designed baseline can use the same emitted family and tie its use cost.

## 7. Types and selection

The focus is an element of `L` and of `S`. A constraint-legal assignment is an element of `L`; an admissible alternative is an element of `S` and therefore of `L`. A proposed mixed assignment can be any element of `X`. A partial assignment is an element of a native product over a scope. The fiber `S_c` is a set of complete admissible alternatives. An incidence witness `w` is a particular legal assignment serving as a joint binding. A graph edge is a pair of legal assignments satisfying (4), together with its derived change support. These are different exact types and relations.

Projection `π_U` is a faithful code for a full assignment on a specified fiber iff its restriction to that fiber is injective. Otherwise a selected projected value has a many-valued inverse image. Injectivity permits a faithful *interpretation* of the same drawn tuple as a code for the original; it does not make the native partial tuple identical to the original full tuple. The report must state which native kind each displayed mark denotes.

For an adequate native portfolio, define its selected-point code by

\[
E_H(s)=(s|_U)_{U\in H}.
\]

**Theorem 4.** The visibility requirement makes `E_H` injective on `S`. If `H` and `K` are two adequate portfolios, the same-alternative translation on their valid selected-point codes is the bijection `E_K ∘ E_H^{-1}`. The individual chart map `π_U` has exact inverse selection fiber `{s∈S_c:s|_U=t}`.

**Proof.** If `s≠t`, some coordinate differs, and its map is therefore nonconstant on `S`. A chart scope observes that coordinate, so the corresponding entries of `E_H(s)` and `E_H(t)` differ. This proves injectivity. Both full codes then have inverse functions on their images, proving the claimed bijection. The last formula is the definition of the projection inverse image restricted to the current compatible alternatives. ∎

The same-alternative bijection is a semantic translation, not a free physical action. Its implementation reads the selected native bindings, retains them, and sets the destination selection markers; those reads, retained values, and writes must be priced. A single chart value cannot be treated as an unambiguous full code unless the stated injectivity test passes.

Carry selections as subsets of joint legal assignments, with their native variable bindings. A new selection intersects that set with its inverse image. Traversing a native relation joins on the same native identities. A view reads the image of the resulting joint set. Project away a binding only when the user intentionally discards it. Independent marginals are not a replacement for the joint selection.

## 8. Discovery protocol

The finite native schema, allowed relational constructors, generic plotting semantics, physical limits, purpose language, optimization objective, and applicability/coverage claim were fixed before the fresh subject was selected. The contract hash is recorded above. A separate agent supplies the fresh native model and its documented mathematical translation. Implementation can proceed from that frozen contract while the subject remains concealed. Correcting an implementation defect does not authorize silently changing the contract; every correction must be logged. Changing the method after seeing the fresh case would require identifying that change and a further independent test.

The freeze must prohibit native subject-name dispatch, supplied pane scopes, supplied witness identities chosen for pictures, supplied picture correspondence maps, and per-picture task lists. Native fields, constraints, distinguished candidate, anchor policy, and a global purpose are legitimate inputs within this declared class.

## 9. Missing premises and cost comparisons

### Variation is not determined by the constraint relation

Let `L` have two distinct legal assignments `a,b`, with focus `a`. Two variation briefs can agree on every native variable, domain, constraint, and the focus: one allows a valid replacement from `a` to `b`, while the other provides only the empty route at `a`. Their alternative sets are respectively a set including `b` and `{a}`. A method given only the common constraint information cannot choose the correct alternative space for both. The missing datum is the permitted variation semantics.

Supplying the editable set plus the valid-replacement policy, or supplying actual native steps, resolves the ambiguity constructively. The frozen method computes `S` for either choice and then derives the family. It does not declare the first choice intrinsically correct. For a single disputed endpoint, the missing permission can be one bit; for an entire family of possible changes, the source must determine every required reachability answer or an adequate rule generating them.

### Reader purpose and resources are also premises

If only the selected native assignment must be recovered, an injective code for that assignment can suffice. If the user asks which assignments are admissible alternatives, the source variation relation and a depiction of its permitted values become relevant. With a free unbounded decoder and unlimited computation, one injective packed record can reproduce any finite family. Thus a theorem that multiple views are intrinsically necessary requires a restricted observation/action contract or a typed pane language, and must charge any packed decoder it excludes from the comparison.

The native-coordinate minimum is exact for the frozen pane language and its declared price. The witness lift is an adequate extension, not a minimum over arbitrary displays. A full native solution table or an authored copy of the emitted family can match or improve use costs. Their finding costs may differ. The submission must therefore report source expansion, scope generation, cover search, keys, marks, retained bindings, reading, and one-off argument construction, rather than claim a universal discovery speedup.

No finite method can certify completion for an unspecified catalogue of every possible insight. Here the completion condition is precise: exact recovery of the permitted alternative relation, current selection, and retained route evidence for all pin contexts and their finite updates. A surviving ghost, a lost native binding, or missing route evidence is a concrete reason not to issue that certificate.
