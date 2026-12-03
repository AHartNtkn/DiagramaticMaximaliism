# Q120 resolution: deriving auxiliary sorts by certified design search

## 1. Result and scope

There is a terminating procedure for a transferable finite fragment. It derives the auxiliary records and their incidences from the supplied tables, verifies the proposed reading or editing convention, and compares the result with direct answers, exact quotients, and one record per true tuple. It returns all optimal alternatives over the fixed source when symmetry prevents an intrinsic choice.

The procedure has two levels:

1. **Bounded certificate-machine synthesis:** an exact decision and optimization theorem for an explicit language of finite records, incidences, reader programs, and update programs. Auxiliary sorts, cardinalities, tables, and programs are search variables.
2. **An executable core:** complete enumeration and optimization of common-mark witnesses for finite symmetric relations, role-specific witnesses for arbitrary finite relations, and Boolean coordinates with uniform local command effects for finite partial-operation tables. These constructions reduce to finite obligation-cover problems. Direct, quotient, and tuple descriptions are explicitly costed competitors.

The accompanying program implements the second level. Its optimality claims concern that core's record and data-cell objectives. It does **not** claim to compute the optimum of the larger certificate-machine language. The larger language has a separate exhaustive construction and proof below.

This resolves the design question relative to a declared task, language, and tariff. No empirical claim about human perception is needed. The construction can select a direct view, an auxiliary sort, or several inequivalent alternatives. It does not infer physical parts or actual histories from a table that specifies only judgments.

The complete executable supplement is `Q120-reproduction.zip`. Its solver reads `inputs.json`, never `reviewer_key.json`. The latter records how the shuffled controls were generated and is used only by the checker.

## 2. What enters the procedure

### 2.1 Finite subject and uniform task

A subject is a finite many-sorted structure with explicitly enumerated source sorts and operation or relation tables. A partial operation includes its definedness table. Source identifiers are opaque: their spelling has no mathematical interpretation.

A static task specifies a finite query domain and an output for each query, either directly or by a fixed expression over the supplied tables. Examples are membership in a specified relation, evaluation of an operation, or equality of an operation result with a supplied argument. The expression, not an example-specific decomposition, supplies the same task across a family.

A dynamic task specifies:

- a finite state set `S` and command set `A`;
- a partial transition table `δ : S × A ⇀ S`;
- the allowed starting states;
- an output map `o : S → O`, when outputs are required;
- optionally, a finite monitor for a judgment on the command sequence.

For example, one fixed task schema asks whether a supplied command word is executable, identifies its first failed step if it is not, and reports the outputs after legal prefixes. Here the failure signal is emitted at the input position being attempted. Returning that position as an unbounded integer additionally requires a charged counter or a retained input log; a bounded-length task can instead include a finite counter. Taking `o` to be source-state identity also requests the exact endpoint name. A finite monitor permits additional regular sequence judgments. This does not cover an arbitrary unbounded history predicate without a finite monitor or a separately retained history.

Uniformity means that the same algorithm accepts every finite table of the specified signature. A computable family generator can supply the table for each size. It need not supply latent parts, regions, coordinates, factor maps, or geometric positions. The theorems for the two control families and the command families below hold for all their stated sizes; they are not extrapolations from the test files.

The executable core preserves the entire supplied command table and permits initialization at every supplied state. A fixture's `initial` field is only an example starting point for a diagram. Restricting a task to states reachable from a designated start requires restricting the table first, or using the allowed-start product verification of Theorem 1; the core does not silently discard unreachable rows.

The JSON frontend implements relation membership, an optional unique-evidence constraint, and command legality with optional exact state identification. Arbitrary output maps and finite sequence monitors belong to the proved general construction; they are not additional undocumented JSON features of this executable.

### 2.2 Task information versus interpretation choices

The designer may specify costs, budgets, permissible reader operations, whether explanations must be unique, and whether one invariant diagram or an invariant family of alternatives is wanted. These are design requirements, not auxiliary incidences.

The language author still chooses:

- finite versus unbounded auxiliary domains and the search bounds;
- the permitted relation arities and local update functions;
- the meaning of an incidence glyph, an empty position, and a command arrow;
- whether a proposed explanation is existential, conjunctive, or another permitted program;
- the tariffs for data, identifiers, instructions, reads, comparisons, and writes;
- the equivalence allowed between outputs, including whether Boolean complementation is allowed in addition to renaming records.

The procedure chooses the **values** of the unknown sorts and maps within this language. It does not choose its own semantics of explanation without an author-supplied interpretation language. This is necessary: on the same table, giving priority to storage and giving priority to one-step lookup can select different designs, as Section 8 demonstrates.

## 3. A language that searches for sorts, maps, and readers together

### 3.1 Bounded certificate machines

Fix finite bounds on the number of fresh sorts, their cardinalities, the number of table declarations, table arity, total immutable and mutable stored cells, registers, program instructions, and literal data. List lengths count toward the stored-cell bound. A fresh sort is a finite set of record identifiers distinct from the source identifiers. Tables may store Boolean relations, functions, partial functions, and finite lists of identifiers of specified sorts. Their types, cardinalities, and entries are enumerated.

Reader and update programs use a finite typed instruction language. One explicit choice is the following algebraic syntax; it specifies complete instruction alternatives rather than a source-specific oracle:

```haskell
data Sort = Bit | Source Int | Fresh Int

newtype Table = Table Int
newtype Register = Register Int
newtype ProgramCounter = ProgramCounter Int
data Literal = Literal Sort Int

data Instruction
  = ReadCell Table [Register] Register ProgramCounter
  | WriteCell Table [Register] Register ProgramCounter
  | ReadLiteral Literal Register ProgramCounter
  | Equal Register Register Register ProgramCounter
  | Negate Register Register ProgramCounter
  | Conjoin Register Register Register ProgramCounter
  | Copy Register Register ProgramCounter
  | Branch Register ProgramCounter ProgramCounter
  | Return [Register]
```

Each register and literal has a declared finite sort. `ReadCell` and `WriteCell` act on the explicitly stored typed tables. A list is an explicitly stored length and indexed sequence. A bounded counter is a finite sort with a charged successor table or a fixed, charged reader primitive. Every program counter names an instruction in the stored program. Transactions that fail to terminate are rejected by the verifier.

The palette can include other fixed finite primitives, provided their semantics and costs are explicit and they cannot consult the source task table invisibly. A source-dependent decoder, an answer array in a primitive, an inverse index, and a literal branch tree all count as stored data or code. Program instructions, field reads, identifier comparisons, and writes have declared nonnegative prices; zero-price primitives are explicit choices of the model, never an implicit inference that decoding is free.

This language expresses a direct table, a quotient map followed by a quotient table, records with tuple projections, incidence searches, and coordinatewise updates. It also expresses combinations of those choices. In particular, a quotient followed by an incidence construction is permitted: quotienting and introducing incidences are not mutually exclusive mathematical operations.

### 3.2 Exact finite synthesis theorem

**Theorem 1 — bounded synthesis.** For a finite subject, a finite task interface, the bounds above, and decidable finite tariffs and display constraints, one can compute:

1. every admissible design up to renaming its auxiliary records while fixing the source;
2. all minimum-cost designs or the entire Pareto frontier;
3. whether any admissible design meets the stated budget;
4. a finite verification or obstruction certificate.

The resulting family is equivariant under every source relabelling preserving the task, bounds, and tariff.

**Proof.** There are finitely many choices of fresh sorts and their sizes. For each, the typed table domains are finite, so there are finitely many table assignments. There are finitely many typed programs under the register, instruction, and literal bounds. Enumerate all of them.

For a static task, evaluate the candidate on every legal query, checking its output and any promised witness relation against the source tables. The reader may inspect only its own charged data. The verifier may inspect the original tables.

For a dynamic task, form the product of the finite source task machine and the candidate display machine. Include the source state, any supplied task monitor, the display's mutable values, and its finite control state. Start from every required source/display initialization. Explore every reachable product state and every interface command. Reject a differing output, a differing enabledness judgment, an incorrect successor, an invalid promised certificate, or a nonterminating transaction. A transaction has finite configuration space, so nontermination is detected by a repeated configuration. When no discrepancy is reachable, induction on command length establishes correctness for every finite execution.

The same finite exploration computes worst-case transaction cost. A query distribution can instead specify an exact rational expected cost. Costs of an unbounded interaction are sums of the verified transaction costs, not a claim that an infinite workload has finite cost.

Evaluate the tariff on every surviving design. Comparing the finite list proves the optimization and budget statements. An unsuccessful exhaustive run is an obstruction relative to these bounds; a list of locally failing candidates or a checkable exhaustive search certificate verifies it. There is also a derived-bound variant: if every complete description `c` has score `J(c)≥ε|c|` for a fixed `ε>0`, and a direct-table description has score `U`, every design that can tie or improve it has `|c|≤⌊U/ε⌋`. Enumeration to this description-length bound gives the optimum in the fixed finite-state language. This argument requires a charge bounding every syntactic resource; it is unavailable when unbounded data or code can have zero static charge.

Finally, transport all source-valued fields and task inputs along a source isomorphism. This gives a bijection on candidate designs, preserves every verification test and the cost, and transports the entire set of optima. Quotient only auxiliary renamings over the identity source. This proves equivariance. ∎

This theorem is a finite search theorem, not a polynomial-time claim. General-purpose exhaustive program search is expensive. The following core gives an explicit candidate generator and a smaller verification problem for useful classes.

## 4. The executable core: local validity followed by obligation coverage

The core has two ways to obtain reusable records from source tables. Both first enumerate **locally valid** candidate records and then select records covering a finite set of requirements. In neither case is an auxiliary incidence table supplied.

Let `P` be the enumerated valid records and `U` the required judgments or distinctions. For each `p ∈ P`, compute `C(p) ⊆ U`, the requirements that `p` certifies. A selected set `F ⊆ P` is adequate exactly when

\[
\bigcup_{p\in F}C(p)=U.
\tag{1}
\]

For a requirement of exactly one witness, replace coverage by

\[
\forall u\in U:\quad |\{p\in F:u\in C(p)\}|=1.
\tag{2}
\]

For additive positive prices `c(p)`, this is finite weighted set cover or exact cover. The implementation enumerates all sound candidates, including nonmaximal supports. Restricting to maximal supports is unsafe when incidence size or reading cost matters.

A complete recurrence branches on an uncovered requirement `u`. For each eligible candidate certifying `u`, pay its price and recurse after adding its certified requirements. In the exact case, reject a candidate whose requirements intersect those already covered. Each recursive step covers a new requirement, so the recurrence terminates. Every adequate extension must select at least one of these candidates, so the recurrence gives both the optimum and all optimal record sets. Duplicate derivations of the same set are removed.

The implementation optimizes two additive objectives separately: number of records and displayed data cells. It does not silently infer the full multiobjective frontier from these two minima. A full frontier, inspection constraint, or layout constraint is obtained by enumerating the finite adequate sets and checking the additional objective, as in Theorem 1.

An uncovered requirement in the union of **all** valid candidates is an existence obstruction. If every requirement is covered somewhere, selecting all candidates satisfies (1). This sufficiency does not apply to (2) or to an additional budget; those require the exact-cover or optimization test.

## 5. Relational witnesses and their visible interpretation

### 5.1 Arbitrary finite arity

Let a task ask for membership in

\[
R\subseteq X_1\times\cdots\times X_r.
\]

A candidate witness record is a tuple of nonempty subsets

\[
p=(A_{p,1},\ldots,A_{p,r}),\qquad A_{p,j}\subseteq X_j,
\]

such that

\[
A_{p,1}\times\cdots\times A_{p,r}\subseteq R.
\tag{3}
\]

The search enumerates these subsets. It returns a selected finite set `W` and the incidences

\[
I_j(x,w)\iff x\in A_{w,j}.
\]

The diagram has one named mark per `w`, with an incidence list for each source value in each role. A reference glyph labelled `w` denotes that same auxiliary record wherever it is printed; repeated reference glyphs are not distinct records.

The reader accepts a tuple exactly when

\[
\exists w\in W:\quad\bigwedge_{j=1}^r I_j(x_j,w).
\tag{4}
\]

A witness is found by intersecting the displayed incidence lists, or by scanning the mark columns. All list reads and comparisons are charged. Once a particular mark has been found, its `r` incidences verify that certificate.

**Theorem 2 — relational exactness.** Formula (4) equals `R` exactly when every selected record satisfies (3) and its product sets cover `R`.

**Proof.** If (4) holds, the tuple belongs to one selected product, and (3) makes it a member of `R`. Conversely, coverage supplies a mark for each tuple in `R`. ∎

After a complete search of the visible incidences, no witness means false. An unfinished search establishes nothing about a negative answer. Two witnesses certify the same true answer twice; they do not make its truth uncertain. If the task asks for a unique explanation, condition (2) decides whether that additional requirement is feasible.

One record per true tuple is always a candidate: take singleton subsets in all roles. It has no reuse across distinct tuples. The search may keep it, find larger reusable products, or select a direct table after costing both.

**Higher-arity control.** For the ternary parity relation

\[
R=\{000,011,101,110\},
\]

every sound product fixes all three bits. If one role admitted both values, fixing values in the other roles would produce one even and one odd tuple. Thus exactly four witness records are necessary and sufficient. With one header and three incidence references per record, the witness description costs 16 data cells; the direct Boolean table has 8 cells. Here the input supplies no reusable common witness of this product form, and the direct view wins this data comparison.

### 5.2 Same-sort common marks

For a symmetric irreflexive relation `E` on `V`, the common-mark policy ties the two role incidences together:

\[
\widehat E(u,v)\iff u\ne v\ \land\ \exists w\,[I(u,w)\land I(v,w)].
\tag{5}
\]

The explicit inequality prevents self-adjacency. Write `C_w={v:I(v,w)}`. Local soundness says exactly that `C_w` is a clique; global completeness says that the pairs from these cliques cover every edge. Supports of size zero or one certify no query and can be removed under a positive record price. Repeated identical supports can also be removed. Thus the complete search space is the set of subsets of all cliques of size at least two.

This is the classical edge-clique-cover/set-intersection correspondence, used here as a generator inside a costed design procedure [1]. It is not presented as a new graph-recognition result.

## 6. The two shuffled adjacency controls

### 6.1 The ten-state table: five forced marks

For the reviewer's construction, let `T(n)` have the two-element subsets of an `n`-element set as vertices, adjacent when distinct subsets intersect.

**Clique lemma.** Every clique of size at least four in `T(n)` consists of pairs incident to one common underlying element.

**Proof.** Two intersecting distinct pairs can be written `{a,b}` and `{a,c}`. A pair intersecting both and not incident to `a` must be `{b,c}`. A pair incident to `a` and intersecting `{b,c}` is one of the first two. Therefore a clique with no common element has at most three vertices. ∎

For `n≥5`, the graph has

\[
N=\binom n2,\qquad M=n\binom{n-1}{2}
\]

vertices and edges respectively. Every clique has at most `n−1` vertices. Consequently at least `n` marks are needed to cover `M` edges. The `n` stars attain that bound. Equality forces every selected clique to have `n−1` vertices, hence to be a star; there are exactly `n` such stars. The optimum is therefore unique over the fixed source up to renaming the marks.

For `n=5`, this proves **five marks, twenty incidences, and one optimal support family**. Each source vertex is incident to two marks, and each adjacent pair has exactly one witness. These five supports cannot be blocks of a partition: each source vertex belongs to two distinct supports.

The actual solver input, with all subset names removed, is:

```text
0011111100
0001011111
1001100111
1110010101
1010011011
1101101001
1100110110
1111001010
0110101101
0111110010
```

Number rows `0,…,9`. The unique output, expressed as five supports, is

\[
\{0,2,3,7\},\quad\{0,4,5,6\},\quad\{1,3,5,9\},\quad
\{1,6,7,8\},\quad\{2,4,8,9\}.
\]

The solver enumerates 30 two-cliques, 30 three-cliques, and 5 four-cliques. The lower bound and equality argument independently establish its optimum.

### 6.2 The six-state table: exactly two optimal choices

For `T(4)`, there are 6 vertices, 12 edges, and maximum clique size 3. Four marks are necessary. At equality all four supports must be triangles and their edge sets must be disjoint.

The eight triangles are the four stars and the four sets of all two-element subsets of a three-element underlying subset. The stars give one four-mark solution; the other triangles give another.

There are no mixed four-mark solutions. If star `S_i` is selected, every nonstar triangle whose underlying three-element set includes `i` shares an edge with it. The only nonstar triangle still permitted uses the other three elements. That triangle shares an edge with every other star. Thus including it prevents extension to four edge-disjoint triangles. An equality solution must consist entirely of one type.

The actual input is:

```text
001111
001111
110101
111010
110101
111010
```

Its two output families are

\[
\begin{aligned}
F_1&=\{\{0,2,3\},\{0,4,5\},\{1,2,5\},\{1,3,4\}\},\\
F_2&=\{\{0,2,5\},\{0,3,4\},\{1,2,3\},\{1,4,5\}\}.
\end{aligned}
\]

Both have four marks, twelve incidences, and exactly one witness per edge. The source automorphism

\[
(0\ 1)(2\ 4)(3\ 5)
\]

exchanges `F₁` and `F₂`. Renaming marks cannot change their supports over the fixed source. These are two inequivalent designs, despite being exchanged by an automorphism of the source.

### 6.3 One invariant diagram is a different requirement

The six-state graph is `K_{2,2,2}`. Its automorphisms permute the three nonadjacent pairs and swap their members, giving `3!·2³=48` automorphisms. They act transitively on the twelve edge supports and on the eight triangle supports.

An invariant support family must select whole orbits. Selecting all eight triangles gives each edge two witnesses; selecting all twelve edge supports gives each edge one. Hence:

| Requirement on one diagram | Minimum marks | Incidences | Witnesses per edge |
|---|---:|---:|---:|
| Invariant; at least one witness | 8 | 24 | 2 |
| Invariant; exactly one witness | 12 | 24 | 1 |

Returning `{F₁,F₂}` as a family is already equivariant, with four marks in each alternative. It does not require paying for one eight-mark incidence diagram. If a single four-mark choice is required, a distinguished maximal triangle selects the unique optimum that includes it. That distinction is additional data.

## 7. Quotients, direct answers, and tuple records

### 7.1 Exactly what the quotient baseline preserves

A pure relational quotient requires

\[
E(u,v)=\bar E(q(u),q(v))
\tag{6}
\]

on **all** source pairs, including the false diagonal, with the class pair alone determining the answer. Equality of full adjacency rows is the coarsest such equivalence. If `q(u)=q(v)`, (6) makes their rows equal. Conversely, row equality makes the quotient relation well defined in both arguments.

This baseline is precisely stated: a decoder additionally consulting original source equality is a richer language. A task restricted to distinct pairs can also admit different quotients. Neither variation is silently identified with (6).

The ten-state table has ten distinct rows. For disjoint generating pairs, the fifth underlying element gives a vertex adjacent to one but not the other; intersecting pairs are already distinguished by the diagonal. Its exact quotient therefore makes no reduction.

The six-state table has the three classes

\[
\{0,1\},\quad\{2,4\},\quad\{3,5\},
\]

and `E(u,v)` is exactly `q(u)≠q(v)`. This is a genuine competing design. In each four-mark optimum, the two members of any one quotient class have different, disjoint mark sets. Thus the quotient preserves adjacency but cannot recover either chosen incidence map.

For general tasks and operations, enumerate partitions and retain only those for which task outputs are constant on class tuples and operations have well-defined class outputs and definedness. This finite check is also part of Theorem 1. Search all admissible partitions when decoding or layout costs could favor a refinement; minimum class count alone does not minimize every display cost. The executable reports the coarsest relational quotient and, for commands, the coarsest future-legality quotient as diagnostic baselines.

### 7.2 A declared accounting model

Measure data separately from code and reading:

- `H`: auxiliary record headers;
- `I`: positive state-to-mark references, grouped in state rows;
- `B`: stored answer cells;
- `J`: nonidentity command-to-coordinate incidences, each storing a coordinate reference and an effect tag;
- `D`: source/class decoder entries and other indices;
- `L`: reader/update program storage;
- `M_live`: live marking or state-register storage, separately from the static description;
- `R(q)`: primitive reads, comparisons, and writes used for query or command `q`.

For the numerical data examples, one header, one reference, one Boolean answer cell, and one target-or-blocked answer cell each cost one **static description field**. Thus relational witnesses cost `H+I`; Boolean-coordinate descriptions cost `H+I+2J`. Common source labels and source-row boundaries are part of the fixed source-address frame. Mode-specific headers, command-list boundaries, indices, identifier bit widths, and program storage may be priced additionally; none is a free answer channel. These numerical field totals are not bit counts and do not include live working memory.

The chosen field tariff is an explicit option supported by the theorem, not a purported measurement of perception. For a bit tariff, charge every identifier's width and every list boundary. For example, twenty references to five marks already require sixty fixed-width bits, before headers and boundaries, whereas the ten-state upper-triangular Boolean table uses forty-five answer bits. The displayed-field advantage at that size therefore does not imply a bit-storage advantage.

For the executed choice profiles, fix the same source/command row frame, row-end markers, and finite reader-library installation in every candidate, and charge them to every candidate. Charge one mode tag in each candidate. These common setup charges cancel in the rankings; the numerical tables show the remaining variable fields. Auxiliary headers and their references remain variable and are charged. The fixed library has no source-specific answers. Runtime field inspections, comparisons, and writes are charged separately; the data-minimization profile imposes no runtime cap, and the one-inspection profile constrains field inspections. Changing to candidate-specific code installations or a different boundary tariff requires recomputing the comparison. This convention makes the reported field rankings precise without treating decoding or stored answers as an uncharged oracle.

For command execution, a coordinate design also uses `H` live Boolean cells, while a direct or tuple reader maintains one source-state reference. A quotient reader maintains one class reference. These are explicitly different memory costs; a bit tariff also distinguishes a bit from a source reference. The numerical profiles minimize static fields without a memory cap, while reporting these live-state requirements separately. Adding a live-memory weight or cap requires including them in the objective. In particular, the three-independent-command advantage of 21 versus 24 static fields is not a theorem that its complete operating memory is smaller under every tariff.

Comparisons concern the deployed reader data **after compilation**. If the original answer table remains available to the reader, its retained cells are charged in that design too. Verifier-only access to the input is not reader access. This also distinguishes total deployed cost from the marginal cost of adding a diagram beside an already retained table.

### 7.3 Concrete comparisons

| Subject | Direct answer cells | Common-mark data `H+I` | True-tuple data `H+I` | Quotient data |
|---|---:|---:|---:|---|
| Ten-state table | 45 | 25 | 90 | No class reduction |
| Six-state table | 15 | 16 | 36 | 9 fields with inequality decoder; 12 with a stored quotient table |
| Ternary parity | 8 | 16 for role-specific witnesses | 16 | No reduction in any individual role |

The quotient's nine fields are three class headers and six source-to-class references. Its inequality operation is a charged reader instruction. The twelve-field variant also stores the three upper-triangular class answers.

For the ten-state witness lower bound, `H≥5` and

\[
30\le\sum_w\binom{|C_w|}{2}\le\tfrac32\sum_w|C_w|=\tfrac32 I,
\]

so `I≥20` and `H+I≥25`. For the six-state graph, `H≥4` and `12≤I`, so `H+I≥16`. The displayed solutions attain both bounds. These are data optima within the common-mark language, not merely costs of feasible examples.

For `T(n)`, `n≥5`, the forced star construction has `H=n` and `I=n(n−1)`. Thus it derives reusable incidences on every member of an unbounded family. The source labels remain opaque; their mark references are explicitly stored.

### 7.4 Finding evidence is not just checking evidence

Assume query rows are already selected and a direct answer cell is addressable by the row/column convention. Reading that stored cell costs one inspection; the table itself was charged.

In each optimal control incidence view, a row has two mark identifiers. One specified reader loads both two-entry lists and merges them in a displayed mark order. This uses four identifier reads and at most three **mark-identifier comparisons in the merge**. Source-equality, query-validation, and address operations are additional charged operations. A supplied common mark can instead be checked by two incidence inspections. These are different tasks and have different costs.

Negative results require completing the relevant search. A precomputed pair-to-witness index can reduce search, but its entries are additional stored answers. A primitive called “find a common mark” must have its implementation or explicit tariff charged; the theorem does not make it a free visual operation.

Therefore the ten-state table supplies a concrete budget reversal in this core:

- a cap of 30 on variable description fields, after the common setup is budgeted, admits the 25-field incidence view while excluding the 45-field direct table and 90-field tuple view;
- a one-inspection query budget admits the addressed direct table and excludes this incidence-list search reader.

These statements leave code and address-frame costs explicit and assume their stated budgets permit the fixed readers. They are not optimality claims about arbitrary compression programs. Theorem 1 handles any enlarged, bounded reader language by charging and searching its additional programs.

## 8. Changing the explanation requirement on the same table

Let the graph have vertices `a,b,c,d` and edges `ab,ac,bc,ad,bd`. Its only triangles are `abc` and `abd`.

For ordinary positive explanations, the unique minimum support family is

\[
\{abc,abd\}.
\]

It uses two marks and six incidences. Edge `ab` has two witnesses; all answers remain exact.

If every true answer must have exactly one witness, two triangles cannot both be selected. Three edge supports cannot cover five edges. Hence the exact optimum is three marks, with precisely the two alternatives

\[
\{abc,ad,bd\},\qquad\{abd,ac,bc\}.
\]

Both have seven incidences. Swapping `c,d` exchanges them. A two-mark budget therefore permits ordinary explanations and obstructs unique explanations on the very same subject. This local witness-multiplicity issue differs from the six-state control, where each alternative has unique local witnesses but the design itself is ambiguous.

If all four vertices must be treated invariantly under source symmetries, a unique-witness diagram for this graph must use its five edge supports. The symmetry exchanges the two triangles, so it cannot select just one, while selecting both duplicates the witness for `ab`.

## 9. A second family: resource coordinates from partial commands

### 9.1 The finite-coordinate construction

Let `δ : S × A ⇀ S`. Choose a finite local value set `D` and a finite palette `K` of partial maps `D ⇀ D`. Neither the coordinates nor their source values are input.

A candidate record is

\[
p=(b_p,\tau_p),\qquad b_p:S\to D,\quad\tau_p:A\to K,
\]

retained exactly when every supplied transition satisfies

\[
\delta(s,a)=t\quad\Longrightarrow\quad
\tau_p(a)(b_p(s))\text{ is defined and equals }b_p(t).
\tag{7}
\]

Enumerate all maps `b_p` and all assignments `τ_p`. All assignments consistent with observed transitions must remain available: making every unforced local value undefined can improve blocking but increase effect storage under an identity-default tariff.

For output map `o:S→O`, the obligations are

\[
U_o=\{\{s,t\}:o(s)\ne o(t)\},\qquad
U_{\rm block}=\{(s,a):\delta(s,a)\text{ is undefined}\}.
\]

A candidate certifies a pair in `U_o` when its values differ, and certifies `(s,a)` when its local map is undefined at `b_p(s)`. Select a cover of these obligations.

For exact source-state identity, use every distinct state pair. For legality alone, it is sufficient to cover just the disabled pairs. Separating all different future-legality classes is equivalent at the level of complete solutions: equality of a complete coordinate code already preserves every future legality judgment by the theorem below. The executable uses this latter separation list when `identify_state` is false.

### 9.2 Exact execution theorem

For selected coordinates `P`, define

\[
h(s)=(b_p(s))_{p\in P}.
\]

At vector `x`, command `a` is enabled precisely when every `τ_p(a)(x_p)` is defined. Its result has coordinate `τ_p(a)(x_p)`.

**Theorem 3 — execution and first failure.** A selected family satisfying (7) preserves all source outputs and all finite executions exactly iff it covers the output and disabled-pair obligations. With every distinct state pair required, `h` is injective and identifies the supplied transition system with the system on `h(S)`.

**Proof of sufficiency.** If `δ(s,a)=t`, (7) makes every local update defined and gives the output vector `h(t)`. If `δ(s,a)` is undefined, a covering coordinate has an undefined local map and blocks the command. Hence enabledness agrees exactly on `h(S)`, and legal updates commute with `h`.

Equal codes cannot have unequal required outputs, because such a pair would have to differ at a selected coordinate. Equal codes also have equal enabled command sets, since command enabling is a function of the code. Their enabled successors again have equal codes by the commuting update equation. Thus code equality is an output-preserving transition congruence.

Induction on a word now gives the displayed vector after every legal prefix. The first undefined source step is the first blocked display step, with a coordinate witnessing its failure. This proves all finite words, rather than only a fixed replay length. Separating all state pairs gives injectivity. ∎

**Necessity.** In a coordinatewise realization of this specified form, each coordinate obeys every source transition, giving (7). Distinct required outputs must have different codes. A disabled source command must be undefined in at least one coordinate; otherwise the display would enable it. These are exactly the cover obligations. ∎

Only vectors in `h(S)` have the guaranteed interpretation. Initializing from a supplied state and following legal commands preserves this set. Arbitrary manual bit changes are not licensed edits; they require a separate task and verification test.

The necessity and sufficiency proof works for every finite palette and local value set. It is materially different from pairwise adjacency: witnesses now obstruct invalid steps, and a successful step simultaneously updates all coordinates. Its Boolean specialization is the region-synthesis construction [2,3].

### 9.3 Boolean consumption and production

Use `D={0,1}` and the palette

| Local map | Input 0 | Input 1 |
|---|---|---|
| `id` | 0 | 1 |
| `take` | undefined | 0 |
| `put` | 1 | undefined |

The source-state incidence is `I(s,p) ⇔ b_p(s)=1`. Nonidentity effects give two further incidence relations, `Take(p,a)` and `Put(a,p)`.

Draw a named circle for each coordinate and show its current bit by a filled or empty position. Draw a command with arrows from the circles it consumes and to the circles it produces. An arrow from a coordinate requires bit 1 and changes it to 0; an arrow to a coordinate requires bit 0 and changes it to 1. Coordinates without an arrow retain their bit. The effect tag is part of the stored incidence, not an interpretation inferred from arrow direction alone.

A failed command is certified by a `take` arrow at bit 0 or a `put` arrow at bit 1. Finding one requires scanning the command's displayed incidence list. If there are `J_a` nonidentity incidences, all `J_a` may need examination. With a list entry storing a coordinate reference and effect tag, a direct implementation reads those two fields and the current bit, then writes the updated bit when the command succeeds. A success checks **all** guards before making any writes. This prevents a partial update when a later guard fails.

Several unsatisfied guards are several valid certificates of the same blocked step. No unsatisfied guard proves enabling only at a verified valid marking and after every relevant incidence has been checked.

There are at most `2^{|S|}3^{|A|}` raw candidates. Enumeration is finite, and no compatibility condition between selected valid coordinates remains beyond coverage. An uncovered state pair or disabled pair is therefore a complete existence obstruction for this palette.

## 10. Independent commands and competing commands

### 10.1 Independent one-shot commands

For `k≥1`, let

\[
S=\{0,1\}^k,\quad A=\{1,\ldots,k\},\quad
\delta(x,i)=x[i:=0]\ \text{exactly when }x_i=1.
\]

The solver receives only the shuffled partial-command table. The coordinate notation is used here to prove what that table forces.

**Theorem 4 — complete candidate classification.** In the three-map palette, the useful candidate records are exactly the `k` availability predicates `b_i(x)=x_i` and their complements. The former use `take` on command `i`, the latter use `put`; every other command uses `id`. The only remaining valid predicates are the two constants with every effect `id`.

**Proof.** The transitions for command `i` pair every bit vector with `x_i=1` with its counterpart having `x_i=0`. A `take` effect therefore forces the predicate to be exactly `x_i` on all vectors. A `put` effect forces `1−x_i`. An identity effect makes the predicate independent of `x_i`. If every effect is identity, changing coordinates one at a time shows the predicate is constant. ∎

Only the two orientations of coordinate `i` can block command `i` where it is disabled. Every adequate family must select at least one orientation for every coordinate. Selecting exactly one is sufficient. Hence

\[
H=k,\qquad I=k2^{k-1},\qquad J=k.
\tag{8}
\]

There are exactly `2^k` minimum families when Boolean values are fixed and equivalence allows only renaming coordinate records. Complementing a predicate changes its incidence table. An author convention that prefers `take` over `put` selects availability predicates; it is not forced by the transition table under a symmetric tariff. Allowing local Boolean complementation as an additional equivalence is another explicit choice.

From an initial vector, a word is legal iff its command names are distinct and each named coordinate was initially 1. The first repeated or initially unavailable command has the stated empty-coordinate witness. Different orders of distinct enabled commands give the same endpoint.

For the supplement's shuffled eight-state table, the three `take` supports are

\[
\{1,3,6,7\},\qquad\{0,1,3,4\},\qquad\{1,2,4,7\},
\]

for commands `a0,a1,a2` respectively. The table, the six useful candidates, and all eight minimum families are included in `inputs.json` and `results.json`.

### 10.2 Commands competing for one condition

Let `S={ready,spent}` and let every one of `k` command labels send `ready` to `spent`, with no command enabled at `spent`.

The only useful predicates are `1` at `ready` and `0` at `spent`, with every command `take`, and its complement with every command `put`. Therefore

\[
H=1,\qquad I=1,\qquad J=k.
\tag{9}
\]

This is one reusable logical condition incident to all commands. It is not an assertion that the subject has a particular physical resource.

The tables distinguish the examples. One condition consumed by all independent commands would incorrectly block the second of two different initially enabled commands and fails (7). The competing table has no such legal second step, so one consumed condition is exact.

### 10.3 Costs can reject the derived resource view

For `n` states, `k` commands, and `M` defined transitions:

| Description | Charged data under the stated field tariff |
|---|---|
| Dense direct table | `nk` target-or-blocked cells |
| Sparse direct table grouped by source | `2M` command/target fields, plus its charged list boundaries or indices |
| One record per true transition | `M` headers plus `3M` source/command/target references |
| Resource coordinates | `H+I+2J`, plus any additional boundary or index charges |
| Quotient | source/class map plus class records, quotient transition data, and decoding costs |

The sparse table's absence convention must be complete: an absent command in the entire source row means blocked. Its search cost includes scanning or a charged index. A sparse transition list is not a free constant-time dictionary.

For independent commands, `M=k2^{k−1}`. The two-field sparse data count equals the dense count. The resource data count is

\[
k2^{k-1}+3k,
\]

which is smaller than `k2^k` exactly for `k≥3`. In the checked two- and three-command instances the comparisons are 10 versus 8 and 21 versus 24. For three competing commands they are 8 versus 6: the direct table wins this data comparison even though the one-condition explanation is correct.

These are field-count comparisons with declared boundary conventions. A different identifier encoding, index requirement, program fee, or query workload can reverse them. In particular, `I=k2^{k−1}` is charged. The result does not claim exponential total compression by counting only `k` circles and `k` arrows while discarding the opaque-state incidence table.

To initialize from an arbitrary source name, the reader must consult its stored coordinate values. To return an exact source-state name after updates, it must decode the coordinate vector. Injectivity proves that the inverse exists; it does not make its evaluation free. A dense comparison with every stored state code takes at most `nH` bit comparisons, plus reads. An inverse dictionary or a maintained source-state pointer requires its own stored data and update mechanism. If every step asks for the original endpoint name, these costs can favor the direct table.

For legality of every future word, the two command families have discrete behavioral quotients: distinct states already differ on an enabled one-letter command. Thus quotienting does not remove their source-state distinctions.

## 11. Certified limits and task changes

### 11.1 A Boolean-coordinate obstruction

Take a single total command on three states forming a directed cycle. Permit **all nine** partial Boolean maps, not just `id,take,put`.

Every valid Boolean predicate is constant. If a predicate were nonconstant, the induced map on `{0,1}` would be total on that image and satisfy `f³(v)=v`. It would therefore be a permutation of two values with cube equal to identity. It must be the identity, which forces the predicate constant along the three-cycle, a contradiction.

No candidate separates any distinct source states. Thus exact state identification is impossible in this Boolean-coordinate language, regardless of the number of coordinates. This is an unbounded-in-coordinate-count obstruction, not merely a failure at one search cutoff.

A three-valued coordinate with the cyclic local map succeeds. Its larger domain and local map must be charged. If the task on the **same** three-state subject asks only whether a word is legal, every word is legal. The one-class quotient, or the empty coordinate family, suffices. The identity requirement is what made the Boolean obstruction relevant.

### 11.2 A palette-specific enabling obstruction

Let command `a` be a self-loop at state `p` and undefined at state `q`. Every valid signature in the three-map palette is `id`, because neither `take` nor `put` fixes a bit. Therefore no coordinate can block `a` at `q`.

Adding the map `read1`, defined only by `1↦1`, permits predicate `b(p)=1,b(q)=0`; its complement works with `read0`. The supplement checks both the obstruction and this extension. This identifies exactly which interpretation choice changed the answer.

### 11.3 Endpoint evidence and actual history

The generated diagram certifies executions consistent with the input. It does not identify which execution a user performed. In the independent family, `ab` and `ba` can have the same endpoint; in the competing family, different one-letter commands have the same endpoint.

More generally, a history judgment is recoverable from an endpoint exactly when it is constant on the set of histories evaluating to that endpoint. This follows directly from the well-definedness condition for factoring the judgment through the evaluation map.

For a known start and literal labelled command paths, the whole history is determined by the endpoint exactly when every reachable vertex has a unique path from the start. Equivalently, the reachable directed multigraph has indegree zero at the start and indegree one at each other vertex, counting differently labelled edges separately. Necessity follows because two incoming edges or a return to the start give two histories. Conversely, reachability and those indegree conditions exclude a reachable cycle and force a unique predecessor chain. Retaining the actual command log is the general alternative; its storage is charged if the task requests it.

## 12. Relabelling, uniqueness, and what the inferred records mean

For a source automorphism `σ`, transport a relational support `C` to `σ(C)`. For commands, also transport command labels by `π` and put

\[
b'_p(s)=b_p(\sigma^{-1}s),\qquad
\tau'_p(a)=\tau_p(\pi^{-1}a).
\]

These transformations preserve local validity, coverage, and every relabelling-invariant tariff. Thus the optimum **family** is intrinsic to the specified source, task, and language.

Two outputs over a fixed source are equivalent only when bijections of their auxiliary sorts preserve all their incidences, effects, and reader structure while fixing each source identifier. For support families without duplicate supports, this is simply equality of the unordered support sets. Isomorphism after also moving source states is a different relation.

**Theorem 5 — the exact selection criterion.** A nonempty optimal family admits a deterministic choice commuting with all source isomorphisms iff, for each source-isomorphism class, it has an auxiliary-isomorphism class fixed by every source automorphism.

**Proof.** An equivariant choice evaluated on a source automorphism must be fixed. Conversely, select such a fixed class on one representative of each source-isomorphism class and transport it to other sources. Two transports differ by a source automorphism, so fixedness makes the result independent of the transport. ∎

The ten-state control has one such class. The two minimum six-state classes are exchanged, so neither is fixed. Returning both is the exact equivariant answer. Enumeration order, a lexicographic identifier order, or a random seed cannot convert a nonfixed class into an intrinsic choice; an order used to select must be acknowledged as additional source structure.

Geometric row and column order is a layout choice. The semantic result is the incidence relation and the permitted reader/update operations. A changed row order does not change the derived structure; a changed incidence does. If layout order affects reading cost, include it among the search variables and transport or optimize it explicitly.

The shared inference in the relational and command constructions is now precise:

1. enumerate possible maps from the supplied finite sorts into a fixed small local language;
2. reject maps violating a local law on supplied true tuples or transitions;
3. compute which global judgments, distinctions, or failures each surviving record certifies;
4. select an adequate family under a cost or budget;
5. compare its charged reader with direct, quotient, and tuple readers;
6. return its isomorphism class over the source, or the entire family if the choice is ambiguous.

The family-specific ingredients are the local law, the direction of certification, and the reader/update semantics. Relational marks certify true tuples existentially. Command coordinates constrain successful steps conjunctively and certify absent steps by one failing guard. The latter needs the execution induction; the former does not. No theorem equates those interpretations or declares every discovered predicate a physical part.

## 13. Reproducibility and independent checking

The supplement uses Python 3.10 or later and only the standard library. Run from its extracted directory:

```bash
python3 make_inputs.py
python3 synthesize.py inputs.json results.json
python3 check.py inputs.json results.json --reviewer-key reviewer_key.json
python3 choose.py inputs.json results.json decisions.json
python3 check_readers.py inputs.json decisions.json
python3 render_diagrams.py
```

`make_inputs.py` constructs the finite tables and writes the generating labels separately. `synthesize.py` reads only formal signatures, source labels, tables, and the unique-evidence/state-identity/palette task fields. The dispatcher uses the table's mathematical signature, not an instance name or a hidden generating label. Every new subject of one of these signatures enters through the same procedure.

`choose.py` performs the cross-construction decision. Its `data_fields` profile compares the specified dense and sparse direct readers, pure quotient readers, tuple records, and every minimum-data witness or coordinate family. Its `auxiliary_evidence` profile requires the tuple/witness/coordinate form of evidence. Its symmetric-relation `one_inspection` profile excludes the fixed readers requiring more than one field inspection. It returns every tied winning description over the source. These are exact comparisons of the declared constructors; they are not a search of arbitrary compressed programs or arbitrary intermediate reading budgets. Because the first two objectives concern static fields alone, discarding nonminimum-data families within a constructor cannot discard a better solution. The one-inspection exclusion applies to every nonempty incidence-search family under the specified reader, independent of its field count.

The executed choices include the ten-state mark view at 25 fields, its direct table under the one-inspection budget, the six-state quotient at 9 fields for Boolean answers, both four-mark alternatives at 16 fields when auxiliary evidence is required, the parity table at 8 fields, all eight coordinate alternatives at 21 fields for three independent commands, and the tied dense/sparse direct descriptions at 6 fields for three competing commands. The complete alternatives and their deployed data are in `decisions.json`.

`read_design.py` implements the fixed reader library. Its frame-extraction function copies only source identifiers, sort sizes, command names, the signature, and the state-identification flag. Its `Reader` receives that frame and the chosen charged deployment; no original answer or command table is supplied except when that table is the explicitly charged direct design. It reports field inspections, comparisons, writes, and address/local-map operations. The cumulative meters, the verifier state hook, and CLI step-number logging are instrumentation, not additional answer-producing reader primitives.

For example:

```bash
python3 read_design.py inputs.json decisions.json table_10 incidence_witness.0 query 0 2
python3 read_design.py inputs.json decisions.json commands_3 coordinate_probe.0 run 1 0 0
```

The first returns true with mark `0`, after four incidence-reference inspections. The second starts at source state `1`, applies command `0` to reach state `4`, then blocks the repeated command with coordinate `1` as witness. The failed step makes no live-state write. The reported runtime includes the initialization and endpoint-decoding work.

The expected optimization results are:

| Input | Useful candidates | Minimum records | Number of minimum families | Minimum data fields |
|---|---:|---:|---:|---:|
| Shuffled ten-state relation | 65 | 5 | 1 | 25 |
| Shuffled six-state relation | 20 | 4 | 2 | 16 |
| Diamond, ordinary evidence | 7 | 2 | 1 | 8 |
| Diamond, unique evidence | 7 | 3 | 2 | 10 |
| Ternary parity | 4 | 4 | 1 | 16 |
| Two independent commands | 4 | 2 | 4 | 10 |
| Three independent commands | 6 | 3 | 8 | 21 |
| Three competing commands | 2 | 1 | 2 | 8 |
| Three-cycle, pure palette | 0 | impossible | 0 | — |
| Three-cycle, all Boolean maps | 0 | impossible | 0 | — |
| Three-cycle, legality only | 0 | 0 | 1 | 0 |
| Selective self-loop, pure palette | 2 | impossible | 0 | — |
| Selective self-loop, all Boolean maps | 6 | 1 | 2 | 4 |

“Useful” means certifying at least one obligation, not necessarily belonging to an optimum. Constant predicates that certify nothing are excluded from the reported useful catalogues.

`check.py` is independent of the solver: it does not import its candidate generators or cover recurrence. It reconstructs the relevant finite catalogues, verifies submitted incidences and effect maps, checks all returned optimal families, and establishes their optima by exhaustive small-subset checks or the control lower bounds and their equality cases. It checks command semantics by finite product exploration from every source state, rather than by replaying words up to an arbitrary length. It also checks the six-state symmetry claims and the separation between the reviewer key and solver input. `verification.txt` records the executed check result.

`check_readers.py` independently checks each compiled deployment through the executable reader. It verifies **70 deployed designs, 892 static queries, and 399 source-state/command commuting equations**, including the charged scalar-field counts, every reported winning tie, the one-inspection bounds, exact endpoint decoding, and unchanged state after failed commands. Comparing each implemented successor with a fresh initialization at the true target proves the implementation's local commuting equations; induction then proves all executions. `reader-verification.txt` records this run. The core certificate checker separately visited **271 product states across 13 fixtures**.

`diagrams.svg` gives a precise example of the list-reference convention and the resource-arrow convention. It is generated from the checked output; its ordering is a display choice.

## 14. Relation to the supplied baselines

The graph witness generator is the set-intersection/edge-clique-cover construction [1]. The command-coordinate generator specializes to region synthesis; the use of a finite palette of partial Boolean maps is an established net-synthesis formulation [2,3]. The role-specific relational generator is an exact Boolean product cover. Their correctness is proved directly above.

The supplied project notes already explain formal concepts, incidence-derived constructions, region synthesis, relational descent, and task-conditioned finite search [4–6]. Formal concepts close subsets of an already supplied object–attribute incidence; they do not by themselves decide which new incidence sort is worth introducing. The graph and command candidates here are enumerated from the original relation or command tables, before such an auxiliary incidence is given.

The design conclusion comes from combining fresh-sort synthesis with exact semantics, charged readers, competing descriptions, budget decisions, and ambiguity over the fixed source. The pinned task-conditioned notes explicitly allow zero extra cost for arbitrary finite computation on returned primitive values, including answer decoding [6, §7]. That is a different access model. Here a stored source-specific decoder and the operations used to read it are charged; identifying a source state does not automatically answer every task for free.

No novelty priority is asserted for the individual mathematical ingredients. The deliverable is the complete procedure, the family theorems, the certified design decisions, and the independently checkable execution described here.

## References

1. P. Erdős, A. W. Goodman, L. Pósa, “The Representation of a Graph by Set Intersections,” *Canadian Journal of Mathematics* 18 (1966), 106–112. [DOI and publisher record](https://doi.org/10.4153/CJM-1966-014-3).
2. É. Badouel, L. Bernardinello, P. Darondeau, *Petri Net Synthesis*, Springer, 2015. [DOI](https://doi.org/10.1007/978-3-662-47967-4). See also the [2011 Badouel–Darondeau draft, §§1.3–1.6](https://www.cmi.ac.in/~madhavan/courses/concurrency2017/literature/badouel-darondeau-pn-synthesis-2011.pdf).
3. R. Tredup, C. Rosenke, “On the Hardness of Synthesizing Boolean Nets,” ATAED 2019, pp. 71–86. [Primary paper](https://ceur-ws.org/Vol-2371/ATAED2019-71-86.pdf). Its Boolean interactions are the eight nonempty partial maps; the ninth map is everywhere undefined and is retained here for completeness when a command may be disabled everywhere.
4. DiagramaticMaximaliism, [“Deriving views of related mathematical objects”](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/a865d8623b8712062fd2355e792a0f82db6c9c11/docs/domain-problems/instance-views.md), pinned commit `a865d8623b8712062fd2355e792a0f82db6c9c11`.
5. Same project and commit, [“Exact compositional discovery: theorems and declared scope”](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/a865d8623b8712062fd2355e792a0f82db6c9c11/tools/engines/compositional_carriers/PROOFS.md).
6. Same project and commit, [“Task-conditioned synthesis and reader-driven medium selection”](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/a865d8623b8712062fd2355e792a0f82db6c9c11/tools/engines/task_carrier_synthesis/PROOFS.md).

## Obligation audit

| Requirement in Q120 | Resolution |
|---|---|
| No supplied auxiliary sort, incidence, projection, decomposition, or layout | Sections 2–5 and 9; solver consumes only the source tables and task fields |
| State the search language and its author's choices | Sections 2–4 |
| Produce derived records, maps, and a usable diagram | Sections 5, 6, 9, 10; `results.json` and `diagrams.svg` |
| Witness soundness, completeness, absence, and ambiguity | Theorems 2 and 3; Sections 5, 8, 9 |
| Check edits and all sequences | Theorems 1 and 3; finite product checker |
| Do not manufacture actual history | Section 11.3 |
| Compare direct, quotient, and true-tuple descriptions | Sections 7 and 10.3 |
| Charge state encodings, stored answers, decoders, and reader primitives | Sections 3, 7.2–7.4, 9.3, 10.3 |
| Give task and budget reversals | Sections 7.4, 8, 10.3, 11 |
| Respect relabelling and distinguish alternatives over the same source | Sections 6.2–6.3 and Theorem 5 |
| Resolve both shuffled adjacency controls | Section 6; independent equality-case checks |
| Supply a materially different transferable family | Theorem 3 and both command families; also arbitrary-arity Theorem 2 |
| Identify shared inference and family-specific limits | Sections 11–12 |
| Reproducible inputs, outputs, and independent checks | Section 13 and the complete supplement |
