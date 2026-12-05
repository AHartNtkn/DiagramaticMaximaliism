# Q187-02 · From native mathematics to a proposed concept and a usable figure

## Result and scope

This resolution gives a complete constructive answer for **finite deterministic native systems with specified observations and arbitrary finite action words**. It generates distinguishing experiments, new predictive equivalence classes, and all nontrivial exact independent two-coordinate descriptions of the resulting action system. It then constructs a correct transition or coordinate reading. The mediating classes, coordinate memberships, native translation and instance-specific legend are outputs.

The choice of construction language is explicit: future-observation substitution, equivalence closure under native actions, and exact Cartesian-product tests. This is a complete partial result on an independently recognizable scope. It is not a guarantee of unrestricted mathematical invention, compact naming, physical ontology identification, or human reading speed. The complete proofs appear below; the actual independently supplied source and applying-designer trial are preserved without replacing an unsuccessful case.

**Reading order.** The questions and figures below precede their selected answers. For an answer-free packet use `output/pdf/Q187-02-reader-print.pdf`. The self-contained `Q187-02-reader.html` also supplies all 34 factor alternatives. `trial/designer/reader.html` is the exact sealed reader used in the first-reading trial; the root delivery reader corrects the physical clearance of 18 alternative figures without changing their mathematical readings. `Q187-02-controls.html` supplies the other worked figures and separately revealed answers. `README.md` gives reproduction commands.

# A. Native question, figure and legend

## A1. The independently selected native source

There are 24 distinct firmware modes M01 through M24. Each of `index`, `exchange` and `reverse` is legal in every mode. A table entry is the exact mode after that command. The command names imply no additional laws. The binary reading `release` authorizes or inhibits release; reading it does not change the mode. There are no autonomous transitions or timing effects. Words execute left to right; a reading trace includes the initial reading.

The commissioning logger supplies the exact starting mode. The requested production capability is release after every future command word. An additional selected question asks for an exact firmware endpoint; that identity requirement is kept distinct from release equivalence.

These questions were fixed by the independent source author before the applying designer ran the guidance:

1. From M17, execute `index exchange index reverse exchange index`. Give the final exact mode and complete release trace.
2. Do M01 and M05 give equal release after every finite word? Prove this, or give a shortest distinguishing word.
3. Answer the same question for M01 and M04.
4. Let P be `exchange reverse` and Q be `index`. Do their final readings agree at every start? Do they remain equal after every common continuation? Give a start and shortest continuation witnessing any failure.
5. A patch changes only `release(M02)` from 0 to 1. Repeat Questions 2 and 3, and determine all pairs of distinct modes that remain equivalent for future release.

The following table gives every native fact. Its last column is a **derived dictionary for the figure**, not an input to concept discovery. The complete public JSON has only `states`, `actions` and `observations`; no latent coordinate or candidate name is supplied. [Public brief](trial/source/BRIEF.md), [native specification](trial/source/native.json).

| Native mode | index | exchange | reverse | Original release | Derived class |
|---|---|---|---|---:|---|
| M01 | M15 | M03 | M05 | 1 | q0 |
| M02 | M24 | M04 | M10 | 0 | q1 |
| M03 | M12 | M01 | M22 | 0 | q2 |
| M04 | M03 | M02 | M17 | 1 | q3 |
| M05 | M14 | M23 | M01 | 1 | q0 |
| M06 | M05 | M24 | M15 | 0 | q4 |
| M07 | M01 | M13 | M14 | 0 | q4 |
| M08 | M10 | M14 | M24 | 1 | q5 |
| M09 | M22 | M11 | M12 | 0 | q2 |
| M10 | M13 | M12 | M02 | 0 | q1 |
| M11 | M08 | M09 | M19 | 1 | q0 |
| M12 | M23 | M10 | M09 | 1 | q3 |
| M13 | M11 | M07 | M21 | 0 | q4 |
| M14 | M20 | M08 | M07 | 1 | q5 |
| M15 | M16 | M21 | M06 | 1 | q5 |
| M16 | M07 | M22 | M20 | 0 | q1 |
| M17 | M18 | M19 | M04 | 0 | q2 |
| M18 | M09 | M20 | M23 | 1 | q3 |
| M19 | M21 | M17 | M11 | 1 | q0 |
| M20 | M06 | M18 | M16 | 0 | q1 |
| M21 | M02 | M15 | M13 | 1 | q5 |
| M22 | M17 | M16 | M03 | 1 | q3 |
| M23 | M04 | M05 | M18 | 0 | q2 |
| M24 | M19 | M06 | M08 | 0 | q4 |

## A2. Original-law figure and exact reading

![Original release diagram: one panel per command](trial/designer/preview-original-svg.png)

A labelled port q denotes one derived predictive equivalence class. Repeated q labels across panels denote the same class; they are distinct drawn marks. A one-headed path means the command maps its source class to its destination class. A two-headed path denotes the two opposite transitions. A loop denotes a fixed class. The printed release value is the class's observation. Port position and distance have no further semantic meaning.

Start at the class in the dictionary, select the panel for the next command, follow its arrow, then locate the same destination label in the next command's panel. Induction over the command word justifies the resulting release trace. For an exact firmware endpoint, use the native mode table: equality of q labels is not equality of firmware IDs.

## A3. Changed-law figure and exact reading

![Default generated product for the changed release law](trial/designer/preview-patched-svg.png)

Every cell denotes the exact mode printed there. Same row means membership in one generated equivalence relation R14; same column means membership in another, R21. Each row-class/column-class intersection has exactly one mode. The cell's second printed value is patched release. For one command, use the old row to read its new row and the old column to read its new column, then use the new intersection. E means `exchange`, I means `index`, R means `reverse`.

The independent updates are justified by a substitution law, not by the rectangular layout. These coordinates do not claim to be separate physical actuators, and the observation can depend jointly on both. All 34 exact alternatives are supplied in the delivery reader. The displayed F18 is a deterministic default among equally priced alternatives, not a uniquely identified mechanism.

The source contract fixed A4 landscape, at least 10-point text, semantic-port separation of at least 4 mm, four main pages and two dictionary pages before source selection. The completed PDF meets these dimensions at its declared page size. It uses the unchanged original and F18 figures. The separate post-trial correction makes all alternative grids satisfy a stricter painted-edge interpretation of the 4 mm requirement. [Print measurements](evidence/print-validation.json), [actual SVG readings](evidence/svg-reading-verification.json).


# B. Constructive mechanism and complete proofs

### 1. The input is native behavior and a requested capability

Let S be a finite nonempty set, A a finite set of operation names, T_a:S→S the exact native operation for each a∈A, and o:S→O a finite tuple of requested observations. All these functions are supplied by finite tables or are enumerated from an exact finite native model. The intended capability is to determine o after any finite permitted operation word, starting at any admitted native state. A narrower fixed query may need fewer distinctions; that is a different capability and must be declared separately.

For a word w=a₁…aₗ, define T_w=T_aₗ∘…∘T_a₁ and T_ε=id. Operations are executed from left to right in the printed word. An experiment is the native function e_w(s)=o(T_w(s)). An experiment's semantic definition, rather than its spelling, is what justifies treating its result as evidence.

No partition of S, coordinate, latent state, invariant, or visual correspondence is an input. The construction makes a substantive general choice in advance: investigate distinctions necessary for future observations, then investigate exact coordinates on which native actions can be updated separately. This is a declared family of concept constructions. It is not a claim to propose every useful mathematical idea.

The finite scope is independently recognizable from native cardinalities, operation tables, and observation tables. It includes finite command systems, finite puzzles, bounded buffers, finite protocol models, and finite algebraic processes with a requested family of measurements. Infinite systems supplied only through samples are outside the theorem unless a separate finite-state theorem supplies the missing premise.

### 2. Generate predicates by counterexamples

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

#### What prompted the concept

The evidence prompting a new class is a failed substitution: two states predicted to be interchangeable cease to agree under a legal continuation. The new definition is their different experiment profile. The displaced explanation is the previous coarser partition. The diagnosis of an incorrect new concept is equally concrete: find a same-class pair with different observations or different successor classes.

For an old portrayal, extract the native identifications its permitted readings make. If it identifies a pair separated by a generated experiment, that experiment is a feasible distinguishing use. If it keeps extra distinctions, it may still be correct; the construction has established redundancy for this capability, not a false native claim.

### 3. Generate coordinate concepts by closure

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

### 4. The visual interpretation is an output of those laws

For a returned pair R,C, assign a distinct horizontal row to each R-class and a distinct vertical column to each C-class. The intersection of row U and column V denotes the unique q∈U∩V. The source-to-mark map is

\[
s\longmapsto([s]_\equiv\bmod R,[s]_\equiv\bmod C).
\tag{5}
\]

Its dictionary states each coordinate's native preimage explicitly. Same row means equality of the generated R-coordinate; same column means equality of the generated C-coordinate. Neither relation is asserted to mean proximity, metric distance, shared material, or a causal subsystem.

Print the derived maps f_a beside the row axis and g_a beside the column axis, and print o at the corresponding intersections. The reader begins at the native state's two derived coordinates, updates them according to the action word, then reads o at the final intersection. Equation (4), iterated by induction, proves that this is a native prediction for every finite word. A stationary axis for an action is a proved identity map, not an omitted dependency. Coordinatewise update does not imply separately controllable actuators: one native action may change both coordinates. The observations may depend jointly on the coordinate pair, and the factors need not denote physical subsystems.

The method can test further geometric simplifications. A cycle is licensed only if the coordinate update is the displayed cyclic permutation. An order-preserving rail is licensed only if the chosen order is preserved by the update. These checks concern the computed finite maps. A convenient arrangement never proves the needed native law.

If no proper product exists, draw one port per predictive class, with a labelled action path to each successor and a native observation glyph. The reading is transition tracing. This is a complete and valid alternative, although an authored state diagram may have exactly the same advantages and costs.

#### Positive-resolution construction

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

### 5. Cost and termination of discovery

The finite table boundary has n=|S| states, m native actions and p observation fields. Its literal data require mn transition destinations and pn observation values, before label bits. An explicit table is already an available exact baseline.

In the sequential counterexample construction, at most n−1 experiments are added, each by prefixing one action to a retained word. Consequently retained word lengths are at most n−1. Caching each experiment's outcome vector makes a new experiment require n successor-profile lookups; finding a refuted identification is finite exhaustive work. A simultaneous refinement implementation can inspect mn successor-class entries per round and has at most n−1 strict rounds. Witness extraction and verification are charged in addition to those table reads.

Let k be the quotient size and C the number of action-compatible equivalences. C is at most the k-th Bell number. The merge work list makes at most C·k(k−1)/2 closure proposals; each uses at most k−1 nonredundant merges plus finite action-image checks. Testing every unordered pair of generated relations needs at most C(C−1)/2 intersection tests. These bounds establish termination. They do not establish polynomial complexity of factor discovery; the number of proposed equivalences can itself be large.

Finite mathematical output does not imply that it fits a fixed page or that its dictionary is cheap. The output therefore includes its actual structural counts and required dimensions. The physical policy may paginate or reject a fit while retaining the exact mathematical result. A failed fit is not an impossibility theorem for every visual language.

### 6. Ambiguity and missing evidence

Equation (1) identifies the least predictive distinction uniquely as a relation on S. It does not identify a unique interpretation as hidden physical mechanisms. Theorem 2 can return multiple inequivalent coordinate pairs. All returned pairs support the same permitted native predictions because each is bijective on Q and satisfies (4). A new name for a coordinate is not new evidence.

If a new native observation o' is requested, rerun refinement with (o,o'). If a new native action is supplied, include its exact table and rerun. A previously valid equivalence can split, and a previously independent coordinate can cease to satisfy (2). The method then gives an explicit distinguishing word or action-image counterexample and constructs the changed depiction. If no split or compatibility failure occurs, the old interpretation remains adequate for the enlarged capability.

Two proposed ontologies can agree on every native experiment while suggesting different unnamed interventions. The native data then do not decide between those interventions: the experiment has not been specified. A new intervention must be given as an operation on native states, or justified by an added mathematical assumption. Only then can its predictions be compared. This is an identification limit, not a reason to omit a diagram of the original capability.

There is also a concrete limit to bounded observations when a finite model is unavailable. For any L, from their designated initial states, the one-state system that always reports 0 and the chain that first reports 1 after L+1 copies of a native action agree on every experiment of length at most L. Their predictions differ on the feasible word a^(L+1). This claim concerns those initial states, not every state of the chain. No decoder of only those bounded observations can choose the correct longer prediction without an extra bound or model premise. When complete finite models are supplied, searching their finite paired-state graph finds such a distinguishing word if one exists; a simple witness has fewer than the number of paired states transitions.

### 7. What this proves about discovery

The procedure proposes actual new predicates, predictive equivalence classes, and coordinate partitions. Each proposal is generated by native substitution or composition. Each has a finite reason for being retained or rejected. The marks denoting these derived quantities, and the update relations that a reader uses, follow from proved equations rather than from a supplied subject-specific legend.

The guarantee is a complete construction of the least exact predictive summary and every nontrivial exact two-coordinate product of its action algebra, followed by a correct finite drawing with a computable resource bound. Both coordinate sets must have more than one value; the trivial product Q × {∗} is available without search and is not enumerated. This makes explicit the frozen guide's restriction to proper relations in its coordinate-search rule. The guarantee does not promise a compact native name for every class, a uniquely identifiable hidden mechanism, or success at every mathematical question. A compact characterization discovered by a designer remains an explicitly additional invention with its own proof. The independent application tests what that designer actually had to supply.

### References and comparison status

The predictive construction is a finite complete-table relative of established automata minimization and observation-table learning. Dana Angluin, *Learning Regular Sets from Queries and Counterexamples* (1987), explicitly constructs states from experiment profiles and prices the teacher's membership and equivalence capabilities: <https://people.eecs.berkeley.edu/~dawnsong/teaching/s10/papers/angluin87.pdf>. Here complete native tables replace those oracle assumptions.

Compatible equivalences and direct-product decompositions are standard universal-algebraic constructions. The exact finite proofs above state the special case used in the design method. Stanley Burris and H. P. Sankappanavar, *A Course in Universal Algebra*: <https://www.math.uwaterloo.ca/~snburris/htdocs/ualg.html>.

Predictive quantities can also be generated as bases of native experiments in stochastic models; this is a relevant authored comparator, not an implemented extension here. Michael Littman, Richard Sutton and Satinder Singh, *Predictive Representations of State* (2001): <https://papers.neurips.cc/paper_files/paper/2001/file/1e4d36177d71bbb3558e43af9577d70e-Paper.pdf>.

For static binary relations, formal-concept Boolean factorization already constructs intermediate factors and their incidence meanings. Its optimality criterion is factor count, not arbitrary graphical cost. It is compared at that scope rather than treated as a weak direct-table baseline. Radim Belohlávek and Vilém Vychodil, *Discovery of optimal factors in binary data via a novel method of matrix decomposition* (2010): <https://www.inf.upol.cz/downloads/BeVy_Dofbdnmmd.pdf>.


# C. What actually happened in the withheld-concept trial

## C1. Separation and chronological evidence

The guide was frozen before an independent source author selected the first case. The source author received only a native-source contract. The applying designer received the frozen guide, exact public table and brief, and the generic discovery executable. Private generation notes, intended explanation, coordinates, translation and graphical dictionary were withheld. The first selected source was retained. The source was deliberately constructed; it was not sampled randomly. These are procedural separations between software agents, not cryptographic isolation or a human experiment.

| Recorded event on 5 December 2026 | UTC audit time | Evidence |
|---|---|---|
| Guide and source contract frozen, no source selected | 16:18:55 | `evidence/guide-freeze.json` |
| First public source and private notes sealed | 16:24:07 | `evidence/source-handoff.json` |
| Applying designer seals proposal, reader and 54-file manifest | 16:36:34 | `trial/designer/SEAL.json` |
| Root opens the author's private explanation | 16:37:04 | `evidence/author-reveal.json` |
| Fresh reader seals answers before comparison | 16:40:15 | `trial/reader/FIRST-ANSWERS.seal` |

The frozen guide SHA-256 is `76cc3509bd5d8b55af61af35e38fa3638f6c2ba182c52e19e513cad085565e93`. The public source SHA-256 is `94995321c31a535acc37a4f246617e323b808cf0c2d93b0852a363a76140b5ac`. The reader SHA-256 is `e3d178fe485a5e86ce33e46f2833c5bbcbb053509fcef07a9eedd6df87f4c99a`. The first-answer SHA-256 is `16888939058c07fa1c4725bb81d32e766ba9d3c538bf082174974f2d3e1b556f`. Executable verification checks these and the full designer manifest.

One executable change occurred after handoff: four witness-dependency fields and two checks were added. This is disclosed, rather than calling the whole executable unchanged. The exact original executable was recovered to its already recorded hash and retained at `evidence/discover-at-handoff.py`; the first output remains `discovery-initial.json`. Both final trial outputs use the frozen current executable. Quotients, predicates, compatible relations, products, coordinate maps and counters agree between the two versions. The guide, native source and construction rules did not change. [Exact change record](evidence/engine-audit-addition.json), [designer's chronological ledger](trial/designer/LEDGER.md).

## C2. Generated concepts and the designer's added ideas

Current release initially divides the native modes into two sets. Action-image counterexamples force a split into six classes. A second pass establishes stability. Retained experiments can be condensed into

\[
\kappa(s)=\bigl(\operatorname{release}(s),\;
\operatorname{release}(T_{\rm exchange}s),\;
\operatorname{release}(T_{\rm index}s)\bigr).
\]

The six codes, in q0 through q5 order, are 101, 010, 011, 100, 001, 110. These are counterfactual experiments on the exact native model; no nondestructive measurement of all three on one physical run is assumed. Equality of codes agrees with the generated predictive equivalence for every pair of native modes. There are 72 verified native-to-quotient transition equations, 24 observation equations and 15 class-pair distinguishing words. Stability proves all finite words, not only the selected examples. [Certificate](trial/designer/discovery.json), [proposal](trial/designer/PROPOSAL.md).

The applying designer supplied the condensation to three tests after inspecting generated witnesses. After enumeration, they also recognized that the one proper compatible relation pairs complementary codes: {{q0,q1},{q2,q3},{q4,q5}}. It can be described as retaining which of the three code positions differs from the other two. The executable returns class memberships and experiment predicates; the short verbal characterization remains an attributed mathematical addition.

The graphical additions were three command panels, repeated class labels, reversible transitions drawn as two-headed paths, fixed classes drawn as loops, and explicit source dictionaries. These choices are not mathematically unique. Each is checked against the native map. No four-token interpretation or special controller theorem was supplied to this designer.

## C3. Failed accounts and the evidence that displaced them

| Proposed account | Native comparison or failure | Consequence for the replacement |
|---|---|---|
| Equal present release makes two starts interchangeable | M01 and M04 both read 1; after `index` they read 1 and 0 | Add an experiment predicate; split the former class |
| The six classes are an independently updatable 3 × 2 grid: proper compatible class × release | The pairing is bijective, but q0 and q3 have the same release coordinate and different release after `index` | Reject independent updates; retain the dependent transition graph |
| `reverse` is a guessed simple swap or complement of κ bits | Direct substitution on the six generated codes refutes the guesses; exact pairs are in the ledger | Use the verified finite map rather than a convenient bit law |
| Equal immediate outputs of recipes P and Q justify substitution in later production | All immediate outputs agree, but a common additional command distinguishes their results | Compare continuation experiments, not only the immediate decoder |
| The old six-class figure can survive the service patch with one changed glyph | Modes previously identified cease to have equal future release | Recompute the task-relative classes and their possible coordinates |
| The patch therefore requires a full 24-port transition graph | Full compatible-equivalence enumeration finds 34 exact products | Replace the premature graph-only expectation by verified coordinate alternatives |

The last correction matters: the guidance did not merely endorse the designer's first idea. Its complete construction found a more structured replacement after a contrary expectation had been recorded. The ledger retains both failures and successful steps.

## C4. Selected answers, obtained after the figures

1. The exact mode path is **M17 → M18 → M20 → M06 → M15 → M21 → M02**. The original release trace is **0, 1, 0, 0, 1, 1, 0**. The native table supplies exact identity; the quotient supplies the same release trace.
2. **M01 and M05 are equivalent under the original law.** They map to q0. Every action preserves equality of q labels, so induction covers every finite word. An independent paired-native-state search checks the 24 reachable ordered pairs and their 72 outgoing action edges.
3. **M01 and M04 are not equivalent.** `index` ends at M15 and M03, with readings 1 and 0. The empty word gives 1 for both, so one command is minimal.
4. **P and Q give the same immediate reading at all 24 starts, but they are not interchangeable under continuations.** From M01, P ends at M22 and Q at M15; both read 1. Appending `exchange` reaches M16 and M21, reading 0 and 1. The additional word has minimum length one.
5. **Under the patch, M01 and M05 differ after `index exchange index`.** They reach M02 and M10, reading 1 and 0. No shorter word distinguishes them. M01 and M04 still differ after `index`. All 276 unordered pairs of distinct native modes are distinguishable. Their shortest-word length counts are 143 at length 0, 101 at length 1, 23 at length 2, eight at length 3, and one at length 4.

The changed observation produces refinement sizes 2, 8, 17, 23, 24. Thus release itself now requires all 24 native distinctions. There are 30 compatible equivalences and 34 exact products: six of shape 12 × 2, twelve of shape 8 × 3, and sixteen of shape 6 × 4. The last shape minimizes the stated axis-update field count: 3(6+4)=30 rather than 33 or 42. All sixteen ties are retained. The default F18 = R14 × R21 is the first in a deterministic enumeration, not a further native discovery. [Patched certificate](trial/designer/patched_discovery.json).

## C5. The first reading was executed

A fresh reader received only the sealed reader with its native questions, figures, legends and exact dictionaries. It did not read the answer sheet, discovery certificate, private generator or checker. It inspected rasterized SVGs and transcribed the displayed relations into an independent finite calculation. It used the native table for Question 1, the displayed quotient for Questions 2–4, and default F18's rows, columns and cell readings for the patch. Its answers were sealed before comparison.

All selected answers, all 276 patched pair witnesses, their endpoints and traces, minimal word lengths, the five bounded-word partitions and default-factor coordinates agree with independent native execution. The comparison code rechecks the sealed hashes. [First reading](trial/reader/FIRST-READING.md), [sealed answers](trial/reader/FIRST-ANSWERS.json), [comparison](evidence/reader-comparison.json), [complete comparison code](verify_reader_comparison.py).

This establishes an executed formal/software reading. It does not measure spontaneous human concept recognition, human speed, visual search errors or browser interaction. HTML pagination was not measured during the sealed trial. The separately completed PDF now supplies a measured print realization; it does not retroactively turn the earlier trial into a human or print trial.

## C6. Costs on the same inputs and uses

Counts below are specified operations and stored fields, not interchangeable units of human effort. The complete native table, discovery work, translation dictionaries and rendering work remain charged. The strongest authored route is allowed to reach the same mathematics and drawing.

| Route | Discovery and translation | Production or stored mathematical data | Reading a word of length ℓ |
|---|---|---|---|
| Direct native table | No concept search; transcribe the complete supplied native data | 24 IDs + 72 destinations + 24 readings = 120 scalar fields | ℓ destination lookups and ℓ+1 trace readings; exact identity retained |
| Ordinary symbolic reasoning | May run the same refinement and closure, or prove a smaller account by mathematical recognition; every native map still needs justification | Can use the identical quotient or factor tables; source dictionaries are identical when the summaries are identical | Same table lookups; paired-state search gives universal equivalence and shortest witnesses |
| Strong authored state depiction | Given or deriving the quotient, it can draw the same command panels; given the factor relations, it can draw the same grids | No weaker graph is imposed as the baseline | Same declared trace or coordinate operations; no measured speed ranking |
| Author's revealed four-position depiction | Private permutation dictionary supplied only after seal; recovery of that dictionary from the opaque native source is not free | 12 position-update entries; dictionary has 24 native keys and 96 token entries; patched release adds an exact arrangement condition | Two position moves per command for original release; four token moves for exact identity, plus decoding |
| Intermediate concept and visual dictionary supplied | No discovery search on this route; supplied translation is still stored and consulted | Can reproduce the identical delivered figures | Identical reading operations |
| Frozen method, original law | 24 initial observation reads; 144 refinement successor lookups; 18 closure calls using 954 action-table reads; six witness extensions; 24 source-to-class assignments | Six-class action table: 6 IDs, 18 destinations, 6 readings; actual drawing uses 18 port instances and 13 strokes for 18 directed transitions; full native table remains for exact identity | ℓ transitions, ℓ+1 release reads, initial class lookup and panel relocations; separate native tracking for exact mode |
| Frozen method, patch | 24 initial observation reads; 360 refinement successor lookups; 1,121 closure calls using 362,196 action-table reads; 378 proper-relation pair tests; all 34 products retained | F18 has 6 row labels + 4 column labels + 24 mode labels + 24 readings + 30 axis destinations = 88 model fields; 87 SVG text elements is a different counting unit | 2ℓ axis lookups, ℓ+1 joint readings, initial cell lookup; final cell gives exact mode |

Construction counters describe the instrumented operations named in `discover.py`; they exclude verification work, serialization, layout, source authorship and mathematical recognition. The separate verifier performs its own additional work. The original independent native checker records 576 paired searches, 1,970 dequeued pairs and 4,290 examined action edges across its selected and all-pair checks, including repeated searches. These are not a total-time comparison with discovery. [Native checker](trial/designer/checker/native_checker_results.json), [cost data](outputs/case-costs.json).

The generic construction pays more than the supplied-concept route. For the authored history control below, the established pattern-matching construction directly yields the compact automaton and is a stronger specialized route than enumerating 3,280 histories. The result here is a complete proposal mechanism without an instance-specific concept in its input, not a universal improvement over specialized mathematics.


# D. Authored controls and different repairs

These examples supplement the separately authored controller trial. The buffer illustration was selected with knowledge that a smaller predictive account might exist. Its concept and visual dictionary are withheld from the generic input, but it is not claimed to be a blinded source selection. The parity example was already disclosed by the request and is not evidence of concept discovery.

### 1. Reader figure: an alarm on a bounded native history

The native state is a word of length at most seven over A,B,C. Typing a letter appends it and retains only the last seven letters. The alarm is 1 precisely when the retained word is ABACABA. The capability is to predict that alarm after every future finite word.

**Read before the answers.** Use the following figure to append CABA to ABA and to BAA. Then read ABABACABA from empty. In the last task, pay particular attention to the fourth letter.

![Generated predictive units and their native letter actions](figures/01-history.png)

The native-only input has 3,280 histories and 9,840 transition entries. It contains no prefix, suffix, failure link, latent state, quotient or figure field. The generic program generates eight classes. In source order, their first representatives are

\[
\epsilon, A, AB, ABA, ABAC, ABACA, ABACAB, ABACABA.
\]

The actual split experiments, in discovery order, are

\[
A,\ BA,\ ABA,\ CABA,\ ACABA,\ BACABA.
\]

The present alarm already separates the full target from all other histories. Each generated experiment then separates another provisional identification. The strict class counts are 2,3,4,5,6,7,8. One additional pass establishes action stability. The detailed records give the source pair, prefixed action, earlier experiment, successor states and two outcomes.

#### The compact mathematical characterization was an additional step

Inspecting the eight representatives suggests a formula: the class of h is the longest suffix of h that is also a prefix of the target word. The generic engine does not print that verbal formula. It produces the complete class membership sets and defining experiment predicates. Recognizing the suffix formula from those sets is an explicitly added mathematical interpretation. It was checked on all 3,280 native histories and is proved below; merely noticing the representative names would not establish it.

Let p=ABACABA, L=7, and

\[
k(h)=\max\{j\in\{0,\ldots,L\}:p[0:j]\text{ is a suffix of }h\}.
\tag{6}
\]

For any next letter a,

\[
k(\operatorname{last}_L(ha))=k(p[0:k(h)]a).
\tag{7}
\]

To prove (7), a nonempty matching prefix of length j at the end of ha has a prefix of length j−1 at the end of h. Therefore j−1≤k(h), and that shorter prefix is also a suffix of p[0:k(h)]. Conversely, any prefix ending p[0:k(h)]a also ends ha. Truncation at L cannot remove a suffix of length at most L. The possible matching lengths therefore coincide. The alarm equals 1 exactly when k=L.

Equation (7) proves that the eight computed updates suffice for every future word. The classes are genuinely distinct: for i<j, append p[j:L] to the representative p[0:j]. It reaches p, whereas p[0:i]p[j:L] has length below L and cannot trigger the alarm. Thus no smaller exact predictive summary can solve the stated capability. This is a direct native proof independent of the program's finite checks.

The mechanism is the established pattern-matching construction associated with Knuth, Morris and Pratt. That authored method is a stronger comparator than a raw history table and is credited as such. The present result is recovery from the general finite procedure and a verified source-to-figure construction, not historical novelty in pattern matching. See Knuth, Morris and Pratt, *Fast Pattern Matching in Strings*, SIAM Journal on Computing 6(2), 323–350 (1977), <https://doi.org/10.1137/0206024>.

#### Selected readings and rivals

The figure gives these state paths:

\[
\begin{aligned}
ABA\text{ then }CABA &: 3\to4\to5\to6\to7,\\
BAA\text{ then }CABA &: 1\to0\to1\to2\to3.
\end{aligned}
\]

Their final alarms are 1 and 0. The histories ABA and BAA have the same length, the same counts of each letter, the same final letter, and the same current alarm. Those familiar summaries cannot license the requested substitution. The generated word CABA states exactly what their depiction lost: a difference in the native continuation that completes the target.

Starting empty and typing ABABACABA gives

\[
0,1,2,3,2,3,4,5,6,7.
\tag{8}
\]

A rival that resets to zero at every mismatch makes an incorrect prediction. At the fourth letter, ABAB still ends in AB; the required update is 3→2 under B. Resetting to zero would lose that live suffix and miss the eventual alarm. The B-panel visibly preserves it. This changed use is not a different labelling of the four-row parity example: it asks for a predictive memory under arbitrary native composition, and the failure is loss of a surviving continuation.

#### What determined the drawing

The eight classes are the new units. A marked port denotes one class. A path denotes the exact effect of one native input letter on that class. Repeated port numbers across the three panels denote the same class; changing panels is an indexed reference operation, charged as such. The printed strings are representative names justified by (6), not assertions that every native history in that class equals the representative.

The complete compatible-equivalence search returns eight relations but no nontrivial exact product. Independent coordinate axes are therefore rejected within the promised construction. The transition panels retain the action dependence. The algorithm determines the paths; the compositor chooses three panels and vertical placement. It does not claim that the lettering, typography or placement was mathematically unique.

### 2. A changed requested reading warrants a different repair

Keep the same native history update, but request the number of A letters in the retained word. This is a change of use, not a change of the source transitions. The original alarm concept is insufficient: histories A and AA denote the same old unit but have different current counts.

**Read before the answer.** Starting with ABACABA, type C and then A. Use the shift and sum in the next figure to determine the two successive counts.

![Derived age indicators and their dependent shift](figures/02-count-control.png)

The generic experiment-refinement stage now produces 128 classes. A compact interpretation follows from the same kind of generated continuations. Let c_j(h) be the native count after appending j copies of B, for 0≤j≤7. Pad a short history on the left with non-A positions. Then

\[
b_j(h)=c_j(h)-c_{j+1}(h),\qquad 0\le j<7,
\tag{9}
\]

is the indicator that the j-th position from the oldest end is A. This formula follows because the next appended B contributes no A and removes exactly that position. The full mask is obtained from the eight native experiment results; it was not an input coordinate.

Its update under a letter a is

\[
(b_0,b_1,\ldots,b_6)
\longmapsto
(b_1,b_2,\ldots,b_6,\mathbf 1_{a=A}),
\qquad
\text{count}=\sum_{j=0}^6 b_j.
\tag{10}
\]

Equation (10) proves sufficiency for every future word. Equation (9) proves that different masks are distinguishable by the requested experiments. Every seven-bit mask is attained by a length-seven A/B word, so the 128 masks are in bijection with the 128 predictive classes.

The selected counts are **3 and 4**. More consequentially, the new diagram retains an age distinction that the alarm diagram was entitled to discard. It also does not falsely assert independent coordinate updates: the new oldest bit depends on the previous second-oldest bit. The arrows depict that dependence. For example, histories BABBBBB and BBBBBBB have the same oldest bit, but appending B makes their oldest bits differ. The single oldest-bit equivalence therefore fails the action-compatibility test.

Recognizing successive count differences as expiring A indicators is additional mathematical work, prompted by the generated experiments. It is a completed compression beyond the automatic independent-product construction. The script verifies the full native-to-mask map, all 9,840 native updates, and 22,960 survival-difference identities. It performs generic refinement to obtain the 128 classes; it does not claim to have run the unnecessary full compatible-equivalence enumeration for this separate shift construction.

The result is a different repair for a precisely different lost capability. A fallback path suffices when a partial target match can still be completed; age-dependent shifts are required when future expiration affects a count. Neither repair is prescribed for every difficult subject.

### 3. The disclosed parity discriminator

Let E={000,011,101,110} and U={0,1}³. For every choice of one or two coordinate positions, their projected value sets coincide. After fixing x=1 and y=0, however, E permits only z=1 while U permits z=0 or z=1.

**Figure and task.** Inspect the permitted z values at the selected row and column before using the equation below.

![The same pair projections and different third-reading sets](figures/03-parity-control.png)

The single equation x⊕y⊕z=0 makes the three two-to-one dependencies consequences of one relation. Any coordinate is the exclusive-or of the other two. Three separate pair-projection diagrams erase precisely that three-way constraint. A full relation table preserves it but requires the reader to discover or be given its composition law.

The parity name and this comparison were already supplied in the request. This control verifies that a proposed interpretation can preserve the distinction, but does not establish discovery of the parity idea. The independent controller trial supplies the separate withheld-concept evidence.

The earlier auxiliary-witness construction is also an exact but different account. If a factor denotes a Cartesian product of allowed value sets for the three roles, every nonempty valid factor for E is a singleton. Allowing both bit values at any one role, while fixing one permitted value for each other role, would admit a tuple of opposite parity. Four singleton factors are therefore necessary. That fact shows the limitation of the product-witness vocabulary; it does not show that the native relation has no concise algebraic explanation. The new work makes its own proposal vocabulary equally explicit rather than claiming to search every explanation.

### 4. Reproducibility and evidence limits

`build_illustrations.py` regenerates the native history tables, calls the generic discovery program, checks the compact interpretations, produces the three SVG figures, and uses Inkscape for their PNG previews when available. Its formal history reader parses the actual SVG path endpoints and reconstructs all 24 displayed transitions before answering the native test words. It does not read an answer attribute from the SVG.

The figures have exact 297×210 mm canvases. History ports have 11.5 mm vertical pitch; the smallest text is approximately 10.77 points. Their exact dictionaries, action-panel indexing and arithmetic are part of the reading contract. These are geometric and formal-readback checks, not measurements of human comprehension, speed or spontaneous recognition.


# E. Revealed author account and the strongest case comparator

The source author received the source contract, not the discovery guide. The applying designer received the guide and public native table, not the private source generator. The first selected case was retained. The designer's proposal and reader were sealed at 2026-12-05 16:36:34 UTC before the private explanation was opened. Hashes and chronology are in `evidence/guide-freeze.json`, `evidence/source-handoff.json`, `trial/designer/SEAL.json`, and `evidence/author-reveal.json`.

The source was deliberately constructed, not randomly sampled. Its author knew a useful explanation. The trial establishes separation of supplied information and an actual application; it does not establish that the software models lacked prior mathematical knowledge or that a human population would reproduce the design.

### What the source author anticipated

The author privately generated the 24 firmware modes from permutations of four letters. The three commands permute positions. Release depends on whether the first position has A or B. Forgetting A/B identity and C/D identity leaves the two positions occupied by A or B, giving six classes. The source author expected this intermediate description to explain why four different exact modes have the same future readings.

The private four-letter presentation was not supplied in the public table. Native state IDs were scrambled by an explicit bijection. Thus an applying designer could execute every native command but did not receive the useful positions, letters, two-position sets or their visual meanings.

### What the designer actually produced

The generic procedure generated the six classes and separating experiments. The designer condensed those experiments into the operational code

\[
\kappa(s)=(\operatorname{release}(s),
\operatorname{release}(\operatorname{exchange}(s)),
\operatorname{release}(\operatorname{index}(s))).
\]

The six codes are 101,010,011,100,001,110. These are counterfactual experiment results computed from the complete native model; the display does not assume that the three results can be measured nondestructively on one physical run. Equality of the codes is equivalent to future-reading equivalence, verified for every native state pair and proved by stability under commands.

The designer did not recover or claim to recover the author's four-letter ontology. Its operational definition is different and supports the same required release predictions. It also rejected a three-by-two independent grid despite having a bijection to six cells: one proposed coordinate could not be updated independently. After the patch, the full search produced 34 exact products, from which a six-by-four figure was chosen under the stated field count while retaining all ties.

The match in class partition is evidence of correct discovery of the requested predictive distinction. It is not evidence that the native facts uniquely identify the author's preferred ontology. The patch's 34 valid products provide an explicit contrary example to uniqueness.

### A strong authored comparator, completed rather than assumed

**Read before the selected result.** The following comparator uses the private generator after reveal. Start at the four-letter arrangement for M17, follow each command's position paths, and read the successive release values.

![Author's revealed four-position construction](figures/04-authored-comparator.png)

The selected exact arrangement trace is

\[
DBCA\to ADBC\to DABC\to CDAB\to BADC\to ABDC\to CABD.
\]

The corresponding native mode trace ends at M02, with release trace 0,1,0,0,1,1,0. The construction is checked against all 72 native transition entries, all 24 original outputs and all 24 patched outputs. The dictionary from arrangements to firmware IDs is explicit in `outputs/author-comparator.json`.

This depiction needs only twelve position-update entries, compared with eighteen destinations in the six-class quotient. It requires tracking two marked positions per command for original release prediction or all four token positions for exact identity. The six-state graph uses one state transition per command. The authored arrangement-to-ID dictionary has 24 keys and 96 token entries; it cannot be treated as a free native field because it was absent from the public source. Under the patch it must also retain the extra exact-arrangement release condition CABD. These are different storage, discovery and reading costs; none proves that one display is best under every tariff.

The ordinary symbolic route may derive the same quotient, the same products, or the same position model. The method already supplied the intermediate concept and dictionary may draw exactly the same figures without their discovery search. Those are successful baselines. The contribution established here is an explicit native-to-concept proposal mechanism and an actual withheld-concept application, not superiority over all authored mathematics.

### Identity versus the selected capability

The original release quotient has six values; it does not identify exact firmware modes. The independent designer noticed that Question 1 separately demands an exact final mode and retained the native transition table for that part. The reader uses the six-state diagram for future release equivalence and the native table for exact identity. No theorem asserts that six values suffice for the combined capability of recovering arbitrary exact firmware endpoints.

If exact identity after every word is added as a requested observation, the predictive quotient has all 24 modes already under the original release law. Its compatible equivalences depend only on the induced action system, so the same 34 products available under the service patch are also available for that stronger exact-identity capability, with the original release decoder. The service patch changes which distinctions are necessary for release prediction; it does not create new native transition laws.


# F. Verification, prior work and closure of the request

## F1. What was checked, and what was repaired

`verify_delivery.py` is the single read-only verification entry point, apart from writing its own report. It checks frozen hashes; generic certificates; independent refinement-trace certificates; a fresh deterministic replay; the actual SVG path endpoints and visible labels; all factor coordinate equations; sealed reader answers against native execution; the history and changed-count derivations; the authored comparator; the exact-identity control; and the measured PDF. The report is `verification.json`. The complete code, native inputs and results are delivered.

Two verification issues were found and closed rather than hidden:

* The generic certificate checker established the final quotient and factorization but accepted some damaged refinement traces. `verify_discovery_trace.py` independently reconstructs every canonical refinement stage and checks that each prefixed witness uses a distinction available at its recorded earlier stage. Its adversarial checks reject missing or altered trace information. This supplements the frozen engine; the final mathematical result was not invalidated.
* The sealed designer's 4 mm grid-clearance check measured rectangle boundaries and omitted stroke width. Eighteen alternatives, F0–F17, therefore had only 3.55 mm between painted edges. The delivered copies reduce those rectangles' heights by 0.60 mm about their existing centres, preserving every label, coordinate, transition and reading. Their painted clearance becomes 4.15 mm. F18–F33 are unchanged and have at least 5.55 mm. The original graph has 15.55 mm. The original sealed files and erroneous nominal convention remain available for audit. `build_corrected_factors.py` reproduces the repair; the SVG audit checks actual painted geometry and visible text.

The measured six-page PDF is a post-trial production result: four main pages and two dictionary pages, all A4 landscape, text at least 10 points. Its original and F18 figures retain their exact physical dimensions. All pages were rendered and visually inspected. The print report separately gives nominal and painted-edge clearances, text bounds and page count. The interactive reader has not been subjected to a human usability or browser-rendering experiment. Those are evidence limits, not unfinished native questions.

The generic self-test includes forty small independently generated systems, 181 native pair comparisons against paired-state search, exhaustive partition enumeration for forty cases, four product controls, five rejected result-certificate mutations, seven rejected malformed or hint-bearing native inputs, and typed-value checks. The independent trace self-test checks thirty systems and rejects twenty-five trace mutations, including examples accepted by the frozen core checker. These counts name actual checks; they are not a probability-of-correctness claim.

## F2. Relation to the three project sources in the request

The previous **Q187** artifact derived mathematical tests inside explicitly selected native families. It does not by itself resolve this request's native-to-intermediate-concept step. The new executable instead begins with complete finite operations and requested observations, generates experiment predicates and class membership sets, then generates possible coordinate partitions by action closure. The construction language is still restricted and declared.

The **Q184-02** result froze a designer-led procedure and recorded the mathematical recognitions needed for matrix products and network response. Its replay checked disclosed constructions; it did not claim an algorithm guaranteed to perform their invention. This result supplies an actual terminating proposal rule on the narrower finite operational scope, while continuing to attribute compact descriptions and graphical composition to the designer when the generic executable does not produce them.

The project's **auxiliary-objects** construction already derives witnesses and resource coordinates within stated reader and update vocabularies. The new result does not claim that finite search of auxiliary descriptions was previously unavailable. Its particular completeness statement is the least future-observation quotient and all nontrivial exact two-coordinate products under arbitrary native action maps. Its limits are exposed by the parity control and the dependent-shift count repair. A failed product search is a failure within that coordinate vocabulary; it is not proof that no useful alternative concept exists.

Project references, at the revision supplied by the request:

* [Q187 complete derivations](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/24f22dd/docs/research/responses/pending/Q187-complete.zip)
* [Q184-02 resolution](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/24f22dd/docs/research/responses/pending/Q184-02-resolution.zip)
* [Discovering auxiliary objects](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/24f22dd/docs/domain-problems/discovering-auxiliary-objects.md)

The automata, universal-algebra, predictive-state, Boolean-factorization and pattern-matching references in Parts B and D credit the established constructions used or compared. No historical novelty claim is needed or made.

## F3. Disposition of every requested obligation

| Obligation in Q187-request-02 | Completed result and evidence |
|---|---|
| Start with native mathematics and a capability, withholding concept, translation, candidates and legend | Exact three-field native JSON; public/private source split; source handoff and full manifest |
| Disclose advance choices of the general library or construction language | Future experiment profiles; equivalence closure under actions; exact two-coordinate product criterion; fixed physical contract |
| Propose new units or predicates instead of requesting an invariant | Counterexample-generated experiments and predictive classes; exhaustive compatible-equivalence generation; complete executable and proofs |
| Give another designer specific actions and falsifiable judgments | Frozen guide; failed-substitution witnesses; compatibility and singleton-intersection tests; actual chronological ledger |
| Do not count supplied parity as discovery | Parity is explicitly a control; independent controller source supplies the withheld-concept trial |
| Construct the figure and define decisive marks | Original command panels; all 34 coordinate diagrams; source dictionaries, legends, exact readback equations and measured print packet |
| Put question, figure and legend before selected answers | Sealed answer-free reader and fresh reader's first-answer seal; Parts A, D and E preserve question-first presentation |
| Obtain a native answer or witness by a specified reading | Exact mode/release path; all-word equivalence argument; shortest continuation witnesses; all 276 patched pair witnesses |
| Changed input or use refutes a plausible rival | `release(M02)` patch; recipe continuation; count-reading change; mismatch-reset history control |
| Handle a fresh start and a prior depiction that loses a capability | Native-only controller start; predictive split/coordinate repair; history suffix retention; dependent age-shift repair |
| State strongest justified constructive scope | Complete minimal predictive quotient and exhaustive exact two-coordinate theorem on finite total deterministic native tables; computable drawing bound |
| Freeze guidance, retain an actual independent application and record supplied ideas | Freeze/source/designer/reader hashes; first source retained; κ condensation, complement-pair interpretation and panel composition attributed explicitly |
| Treat nonidentification constructively | All 34 predictive-equivalent products drawn; all sixteen minimum-field ties retained; no native experiment spuriously selects a hidden ontology |
| Compare strong authored, symbolic, direct and supplied-concept routes | Part C cost table; completed four-position comparator after reveal; specialized pattern-matching comparison; translations and reading work charged |
| Resolve implementation and delivery defects | Independent trace validator; visible-SVG audit; painted-clearance repairs; six-page print verification; aggregate verification and complete code |

Every native question in the submitted request's worked scope is answered. Every selected control and alternative described as delivered is constructed. The boundaries above specify what the theorem proves; they are not instructions left for the user to complete.
