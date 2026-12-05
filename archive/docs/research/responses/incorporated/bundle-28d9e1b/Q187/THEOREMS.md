# Constructing predictive concepts and their spatial interpretation

## 1. The input is native behavior and a requested capability

Let S be a finite nonempty set, A a finite set of operation names, T_a:S→S the exact native operation for each a∈A, and o:S→O a finite tuple of requested observations. All these functions are supplied by finite tables or are enumerated from an exact finite native model. The intended capability is to determine o after any finite permitted operation word, starting at any admitted native state. A narrower fixed query may need fewer distinctions; that is a different capability and must be declared separately.

For a word w=a₁…aₗ, define T_w=T_aₗ∘…∘T_a₁ and T_ε=id. Operations are executed from left to right in the printed word. An experiment is the native function e_w(s)=o(T_w(s)). An experiment's semantic definition, rather than its spelling, is what justifies treating its result as evidence.

No partition of S, coordinate, latent state, invariant, or visual correspondence is an input. The construction makes a substantive general choice in advance: investigate distinctions necessary for future observations, then investigate exact coordinates on which native actions can be updated separately. This is a declared family of concept constructions. It is not a claim to propose every useful mathematical idea.

The finite scope is independently recognizable from native cardinalities, operation tables, and observation tables. It includes finite command systems, finite puzzles, bounded buffers, finite protocol models, and finite algebraic processes with a requested family of measurements. Infinite systems supplied only through samples are outside the theorem unless a separate finite-state theorem supplies the missing premise.

## 2. Generate predicates by counterexamples

Start with E={ε}. Each retained word w defines a new predicate for every possible observation value v: the predicate is e_w(s)=v. A state profile is the finite tuple of these results. Initially the provisional prediction is that equal current observations denote the same predictive unit.

Suppose s and t have equal profiles but for some a their images T_a(s),T_a(t) have different profiles. Choose a retained e with e_e(T_a(s))≠e_e(T_a(t)). Then the new word ae is a specific native experiment refuting the proposed identification of s and t. Add ae, evaluate it on every native state, and partition by the enlarged profiles. Preserve the pair, new word, two outcomes, and the resulting split. No person is asked to supply a complete invariant.

An equivalent simultaneous implementation refines a state by its old class and the old classes of all action images. Each newly separated pair receives a witness formed by prefixing one action to an already established witness. The delivered implementation records those witness dependencies. It does not use an unpriced equivalence oracle: all consistency questions are checked against the supplied complete tables.

**Theorem 1 (generated predictive units).** This process terminates. Its final equivalence relation is

\[
s\equiv t\quad\Longleftrightarrow\quad
\forall w\in A^*,\quad o(T_w(s))=o(T_w(t)).
\tag{1}
\]

Every distinction between two final classes has an explicitly generated finite native experiment. Every action induces a well-defined map on Q=S/≡. The observation factors through Q. No deterministic exact summary supporting the stated capability has fewer distinct values than Q.

**Proof.** Each strict refinement splits at least one class, so there are at most |S|−1 strict refinements. Every retained experiment is an actual native word. Different final profiles therefore imply a native distinguishing word. At termination, equality of profiles is preserved by every action and implies equal present observations. Induction on word length proves agreement after every word, establishing (1).

For minimality, let h:S→H be any proposed exact summary with functions U_a:H→H and d:H→O satisfying h(T_a(s))=U_a(h(s)) and o(s)=d(h(s)). If h(s)=h(t), induction gives equal requested observations after every word. Consequently h(s)=h(t) implies s≡t. The map h(S)→Q taking h(s) to [s] is well-defined and surjective, so |h(S)|≥|Q|. Conversely Q supports the required actions and observation by stability. ∎

This is a task-relative minimum, not a declaration that the quotient classes are physical parts. It also is not a minimum-size drawing theorem. Distinct summaries may use different labels or retain extra native distinctions while remaining sound.

### What prompted the concept

The evidence prompting a new class is a failed substitution: two states predicted to be interchangeable cease to agree under a legal continuation. The new definition is their different experiment profile. The displaced explanation is the previous coarser partition. The diagnosis of an incorrect new concept is equally concrete: find a same-class pair with different observations or different successor classes.

For an old portrayal, extract the native identifications its permitted readings make. If it identifies a pair separated by a generated experiment, that experiment is a feasible distinguishing use. If it keeps extra distinctions, it may still be correct; the construction has established redundancy for this capability, not a false native claim.

## 3. Generate coordinate concepts by closure

The quotient Q can be smaller than S while still having no concise internal organization. A second construction asks whether native updates can be performed on separate coordinates. This condition is derived from the intended reading act: to update one coordinate without consulting the other, substituting a state with the same coordinate must leave the updated coordinate unchanged.

Call an equivalence relation R on Q action-compatible when

\[
q\mathrel R q'\Longrightarrow
T_a(q)\mathrel R T_a(q')\qquad(a\in A).
\tag{2}
\]

Do not require o(q)=o(q') in (2). A coordinate can contribute to an observation without determining the entire observation. Requiring preservation of o would defeat factor discovery: by Theorem 1, Q already has no proper equivalence preserving both actions and observations.

For any proposed pair identification, form the least action-compatible equivalence relation extending it. Repeatedly take equivalence closure and identify T_a(q),T_a(q') whenever q,q' have been identified. At most |Q|−1 nonredundant merges occur. This closure is computable directly from the native induced operations.

Start with equality, merge each possible pair in turn, and place every previously unseen closed relation on a work list. Repeat for every relation on that list. This enumerates all action-compatible equivalences. To see completeness, fix any such R. Its finitely many pairs generate it. Adding those pairs one at a time and closing never introduces a pair outside R, since R already satisfies (2). The resulting work-list path therefore reaches R. There is no list of named candidate coordinates in the input; their membership sets are generated by substitution tests.

**Theorem 2 (generated exact two-coordinate concepts).** For each pair R,C of action-compatible equivalences, the map

\[
\phi:Q\longrightarrow (Q/R)\times(Q/C),\qquad
\phi(q)=([q]_R,[q]_C)
\tag{3}
\]

is a bijection precisely when every R-class meets every C-class in exactly one q. In that case every native action has coordinate updates f_a,g_a such that

\[
\phi(T_a(q))=(f_a([q]_R),g_a([q]_C)).
\tag{4}
\]

The finite search enumerates every nontrivial bijective two-coordinate description with this update property, up to renaming coordinate values and interchanging the two axes.

**Proof.** The fiber of a coordinate pair (U,V) is U∩V. Thus singleton intersections are exactly injectivity and surjectivity of (3). Condition (2) makes f_a(U)=[T_a(q)]_R independent of which q∈U is chosen, and likewise for g_a. This proves (4). Conversely, any bijection ψ:Q→X×Y with coordinatewise native updates has kernels R of its first coordinate and C of its second coordinate. These kernels satisfy (2), and the bijection gives singleton intersections. Both kernels are enumerated, so the search returns the same coordinate partitions. ∎

The finite intersection test is essential. Mere agreement of class counts, trivial intersection R∩C, or generation of the universal relation by R and C does not by itself assert that every coordinate pair is attained. The algorithm checks actual intersections.

Theorem 2 makes a real choice about what deserves an axis: a derived equivalence satisfying a falsifiable substitution law. It can reject an intuitively plausible coordinate while accepting a less obvious one. If same-coordinate states have different image coordinates, the alleged independent update is wrong. The recorded pair and action pinpoint the dependence the drawing must restore.

## 4. The visual interpretation is an output of those laws

For a returned pair R,C, assign a distinct horizontal row to each R-class and a distinct vertical column to each C-class. The intersection of row U and column V denotes the unique q∈U∩V. The source-to-mark map is

\[
s\longmapsto([s]_\equiv\bmod R,[s]_\equiv\bmod C).
\tag{5}
\]

Its dictionary states each coordinate's native preimage explicitly. Same row means equality of the generated R-coordinate; same column means equality of the generated C-coordinate. Neither relation is asserted to mean proximity, metric distance, shared material, or a causal subsystem.

Print the derived maps f_a beside the row axis and g_a beside the column axis, and print o at the corresponding intersections. The reader begins at the native state's two derived coordinates, updates them according to the action word, then reads o at the final intersection. Equation (4), iterated by induction, proves that this is a native prediction for every finite word. A stationary axis for an action is a proved identity map, not an omitted dependency. Coordinatewise update does not imply separately controllable actuators: one native action may change both coordinates. The observations may depend jointly on the coordinate pair, and the factors need not denote physical subsystems.

The method can test further geometric simplifications. A cycle is licensed only if the coordinate update is the displayed cyclic permutation. An order-preserving rail is licensed only if the chosen order is preserved by the update. These checks concern the computed finite maps. A convenient arrangement never proves the needed native law.

If no proper product exists, draw one port per predictive class, with a labelled action path to each successor and a native observation glyph. The reading is transition tracing. This is a complete and valid alternative, although an authored state diagram may have exactly the same advantages and costs.

### Positive-resolution construction

For k=|Q| and m=|A|, a generic transition diagram has k vertices and mk directed edges, including loops and repeated endpoint pairs. Allocate separate columns to edge incidences, group the columns by their incident vertex, and allocate a private horizontal row to each edge. Route from one incidence port vertically to that row, horizontally to the other incidence column, then vertically to its other vertex. Every crossing of unrelated routes is an explicit bridge. With tile pitch σ sufficient for identifiers and the declared clearance, a rectangle of width

\[
(2mk+2k+2)\sigma
\]

and height

\[
(mk+2)\sigma
\]

suffices, in addition to the exact dictionary. Distinct vertical routes and distinct horizontal rows prevent coincident edges. Contracting each vertex rectangle recovers precisely the induced transition graph. This is a conservative construction, not a claim that the worked figures use that much space.

For a product with r rows and c columns, rc=k. A grid uses k intersections and r+c axis positions. The action tables have m(r+c) destination entries instead of mk. The observation table still has k values, and the native-to-coordinate dictionary remains charged. If axes need routed update diagrams, apply the same finite router to their r+c vertices and m(r+c) edges. This gives a computable total physical bound.

One native operation takes one indexed transition lookup in a state-table reader and two coordinate lookups in a product reader. A product may expose repeated structure while costing more lookups. No automatic human speed advantage follows. For a literal path reader, charge all traced segments and junction scans as well as labels.

## 5. Cost and termination of discovery

The finite table boundary has n=|S| states, m native actions and p observation fields. Its literal data require mn transition destinations and pn observation values, before label bits. An explicit table is already an available exact baseline.

In the sequential counterexample construction, at most n−1 experiments are added, each by prefixing one action to a retained word. Consequently retained word lengths are at most n−1. Caching each experiment's outcome vector makes a new experiment require n successor-profile lookups; finding a refuted identification is finite exhaustive work. A simultaneous refinement implementation can inspect mn successor-class entries per round and has at most n−1 strict rounds. Witness extraction and verification are charged in addition to those table reads.

Let k be the quotient size and C the number of action-compatible equivalences. C is at most the k-th Bell number. The merge work list makes at most C·k(k−1)/2 closure proposals; each uses at most k−1 nonredundant merges plus finite action-image checks. Testing every unordered pair of generated relations needs at most C(C−1)/2 intersection tests. These bounds establish termination. They do not establish polynomial complexity of factor discovery; the number of proposed equivalences can itself be large.

Finite mathematical output does not imply that it fits a fixed page or that its dictionary is cheap. The output therefore includes its actual structural counts and required dimensions. The physical policy may paginate or reject a fit while retaining the exact mathematical result. A failed fit is not an impossibility theorem for every visual language.

## 6. Ambiguity and missing evidence

Equation (1) identifies the least predictive distinction uniquely as a relation on S. It does not identify a unique interpretation as hidden physical mechanisms. Theorem 2 can return multiple inequivalent coordinate pairs. All returned pairs support the same permitted native predictions because each is bijective on Q and satisfies (4). A new name for a coordinate is not new evidence.

If a new native observation o' is requested, rerun refinement with (o,o'). If a new native action is supplied, include its exact table and rerun. A previously valid equivalence can split, and a previously independent coordinate can cease to satisfy (2). The method then gives an explicit distinguishing word or action-image counterexample and constructs the changed depiction. If no split or compatibility failure occurs, the old interpretation remains adequate for the enlarged capability.

Two proposed ontologies can agree on every native experiment while suggesting different unnamed interventions. The native data then do not decide between those interventions: the experiment has not been specified. A new intervention must be given as an operation on native states, or justified by an added mathematical assumption. Only then can its predictions be compared. This is an identification limit, not a reason to omit a diagram of the original capability.

There is also a concrete limit to bounded observations when a finite model is unavailable. For any L, from their designated initial states, the one-state system that always reports 0 and the chain that first reports 1 after L+1 copies of a native action agree on every experiment of length at most L. Their predictions differ on the feasible word a^(L+1). This claim concerns those initial states, not every state of the chain. No decoder of only those bounded observations can choose the correct longer prediction without an extra bound or model premise. When complete finite models are supplied, searching their finite paired-state graph finds such a distinguishing word if one exists; a simple witness has fewer than the number of paired states transitions.

## 7. What this proves about discovery

The procedure proposes actual new predicates, predictive equivalence classes, and coordinate partitions. Each proposal is generated by native substitution or composition. Each has a finite reason for being retained or rejected. The marks denoting these derived quantities, and the update relations that a reader uses, follow from proved equations rather than from a supplied subject-specific legend.

The guarantee is a complete construction of the least exact predictive summary and every nontrivial exact two-coordinate product of its action algebra, followed by a correct finite drawing with a computable resource bound. Both coordinate sets must have more than one value; the trivial product Q × {∗} is available without search and is not enumerated. This makes explicit the frozen guide's restriction to proper relations in its coordinate-search rule. The guarantee does not promise a compact native name for every class, a uniquely identifiable hidden mechanism, or success at every mathematical question. A compact characterization discovered by a designer remains an explicitly additional invention with its own proof. The independent application tests what that designer actually had to supply.

## References and comparison status

The predictive construction is a finite complete-table relative of established automata minimization and observation-table learning. Dana Angluin, *Learning Regular Sets from Queries and Counterexamples* (1987), explicitly constructs states from experiment profiles and prices the teacher's membership and equivalence capabilities: <https://people.eecs.berkeley.edu/~dawnsong/teaching/s10/papers/angluin87.pdf>. Here complete native tables replace those oracle assumptions.

Compatible equivalences and direct-product decompositions are standard universal-algebraic constructions. The exact finite proofs above state the special case used in the design method. Stanley Burris and H. P. Sankappanavar, *A Course in Universal Algebra*: <https://www.math.uwaterloo.ca/~snburris/htdocs/ualg.html>.

Predictive quantities can also be generated as bases of native experiments in stochastic models; this is a relevant authored comparator, not an implemented extension here. Michael Littman, Richard Sutton and Satinder Singh, *Predictive Representations of State* (2001): <https://papers.neurips.cc/paper_files/paper/2001/file/1e4d36177d71bbb3558e43af9577d70e-Paper.pdf>.

For static binary relations, formal-concept Boolean factorization already constructs intermediate factors and their incidence meanings. Its optimality criterion is factor count, not arbitrary graphical cost. It is compared at that scope rather than treated as a weak direct-table baseline. Radim Belohlávek and Vilém Vychodil, *Discovery of optimal factors in binary data via a novel method of matrix decomposition* (2010): <https://www.inf.upol.cz/downloads/BeVy_Dofbdnmmd.pdf>.
