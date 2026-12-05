# Q171 resolved: public authoring, composition, and readback

## Result

The required condition has two parts:

1. **Any meanings left ambiguous by an inscription must agree under every promised future use**, including whether a composition or revision is defined.
2. **The medium must implement the required operations on that information using public, physically available evidence, within the stated limits.** Distinguishable meanings alone do not provide an assembly operation.

There is an exact synthesis procedure when the native states, physical states, and allowed programs are finite or explicitly bounded. It searches for the public interpretation, authors' writing procedures, assembly and revision procedures, and readback; a parser with intended meanings is not an input. There is no terminating procedure for all computably specified subjects with unbounded future uses. Section 5 proves this by reduction from halting.

The constructive examples go beyond choosing parentheses. For ordered subtraction trees with value, indexed leaf replacement, and further subtraction as the promised uses, the exact information needed is the operand list and its coefficient signs. For Boolean equality networks assembled by identifying ports, the exact boundary information is an equivalence relation on exposed terminals. These are different assembly structures; the same future-use test derives the marks that their authors must preserve.

The accompanying replay uses actual binary images, independent input fragments, new receiving processes, and native answer checks. The final images do not refer to the original terms, renderer identifiers, editor state, or private edit history.

## 1. Specify the problem before choosing a notation

### 1.1 Native data

A native specification provides:

- Typed sets `X_t` of states and the states promised expressible.
- Lawful partial operations `f : X_t1 × ... × X_tk ⇀ X_t`. These include constructors, independent assembly, and revisions.
- Requested observations, and their result types.
- Native answer checkers when an answer must include a witness.

A state records every fact the contract may later inspect. If the contract asks about chronology, an integer value is insufficient native input. An unscheduled tree is also insufficient when independent branches could have been constructed in either temporal order. Chronology must be part of the native state, or a public evaluation schedule must define the question.

An edit needs an explicit target relation. In the subtraction example, “replace operand 3” means replacement of the third leaf in left-to-right order. It does not mean replacement of a particular internal subtree. In the network example, a pin is located by its physical boundary side and position. It is not located by an author-private vertex identifier.

### 1.2 Independent physical data

The medium specification provides physical states, available observations, raw placement/erasure/movement/combination operations, and costs. Its raw states have no native meanings yet.

Our concrete medium is a finite rectangular, registered grid of black or white cells. An author can inspect or set a selected cell, copy a rectangle, and produce a larger rectangle when the size budget allows it. Reading or setting one cell costs one cell access. Page dimensions and the grid registration are physical framing information. A full scan costs the number of cells, including blank cells, registration and pin fields. Raster transmission costs the raster's size; the text PBM file size is reported separately. Computation and returned witness size are accounted for separately from cell accesses.

The notation subsequently chooses fields, glyphs, and assembly conventions. Those are outputs or explicitly declared public choices, not meanings smuggled into the raw grid. A shared legend or executable reader is permitted: the designer is being asked to give authors a notation. Its distribution is setup communication, not evidence about an individual author's construction.

A physically printed machine-readable mark is admissible evidence. An SVG identifier, filename, unprinted AST, private session variable, or old edit log is not. A finer sensor can matter only if the physical specification permits it and charges its use. A collision in a coarse preview is not an impossibility proof when a paid probe can distinguish actual marks.

### 1.3 State the limits

One must specify the promised native states and future operations, permitted physical programs, and an objective before claiming an optimum. Relevant limits include canvas size, alphabet, read/write/communication cost, interpreter size, computation, and native-witness output. Different tradeoffs can yield different notations.

This answer gives exact information bounds for designated fields, exact finite optimization for an explicitly declared scan/action cost model, and full resource counts for the handoffs. It makes no claim about human recognition accuracy, visual preference, or globally smallest diagrams.

## 2. The native information that may safely be forgotten

For each native operation, hold all but one argument fixed at independently expressible states. This produces a one-hole native context. Include the unary revisions. A future experiment is any finite sequence of these contexts and revisions followed by an observation. Its result includes failure or undefinedness.

For deterministic observations, define

\[
x\simeq y
\quad\Longleftrightarrow\quad
\text{every promised future experiment has the same result on }x\text{ and }y.
\tag{1}
\]

This is an equivalence relation, preserves all requested observations, and is a congruence for every native operation. To prove the last assertion, replace equivalent arguments one at a time. Each replacement is a one-hole context, so it preserves definedness and the result's class. Conversely, any observation-preserving congruence makes every finite experiment agree, by induction on its length. Thus (1) is the largest such congruence.

An equality of present values can be strictly weaker. The distinction is not terminological: a revision may turn the two equal values into different values.

### 2.1 Computing the classes and a separating experiment

For finite native tables, start with the partition determined by all immediate observation results. Refine it by the vector, over all one-hole contexts, of either `undefined` or the current class of the successor. Repeat until unchanged.

Every strict refinement increases the number of classes, so there are at most `|X|−1` strict rounds. Every observation-preserving congruence refines every partition produced: this follows by induction on refinement rounds. The final partition itself is stable under all operations and observations, so it is exactly (1).

Record why each split happened. An immediate split supplies a distinguishing observation. A later split supplies the context causing it followed by an earlier distinguishing experiment. The procedure therefore returns a concrete future use separating any two inequivalent states. It can use that experiment to explain a refusal or generate a clarification question.

### 2.2 Keep joint possibilities

Let `D(p)` be the nonempty set of native readings of an accepted inscription `p`. A requested deterministic observation `q` is currently safe exactly when it is defined on every reading and

\[
\{q(x):x\in D(p)\}
\]

is a singleton. This licenses that observation, not every later observation. A promise that all future work can proceed without new evidence requires

\[
D(p)\subseteq [x]_{\simeq}
\quad\text{for some }x.
\tag{2}
\]

Preserve correlations. The joint possibilities `{(0,0),(1,1)}` are not the Cartesian product of their coordinate projections. Projection would introduce `(0,1)` and `(1,0)`, changing an equality or XOR query. Independently authored fragments initially justify independent choices; an explicit identification, repeated reference, or assembly constraint must then be imposed on those choices before any projection. A private memory that two fragments came from the same source cannot supply an identification to a later recipient.

For a task that accepts any witness in a set `W_q(x)`, a common deterministic answer is possible only if

\[
\bigcap_{x\in D(p)}W_q(x)\ne\varnothing,
\tag{3}
\]

and a permitted reader can find and emit such a witness. Pairwise compatibility is insufficient: `{0,1}`, `{1,2}`, and `{0,2}` intersect pairwise but have empty joint intersection. General witness problems therefore need the relation formulation below, not automatically an equivalence quotient.

## 3. The exact public-implementation condition

For a fully observed medium, seek a legal inscription set `L`, an interpretation relation `R ⊆ X × L`, and permitted physical procedures. Write `D(p)={x:R(x,p)}`. The constraints are:

1. **Authorability and coverage.** Every promised native state has an allowed writing procedure producing a related inscription. Every accepted inscription has at least one reading and is independently authorable under the declared language.
2. **Uniform legality.** For every tuple of accepted pages and every independent choice of readings, a requested native operation has the same definedness status. A public policy accepts exactly the promised legal cases and refuses the others.
3. **Assembly and revision.** For every accepted tuple, a feasible public physical procedure `A_f` produces an accepted inscription and

   \[
   \{f(x_1,\ldots,x_k):x_i\in D(p_i)\}
   \subseteq D\bigl(A_f(p_1,\ldots,p_k)\bigr)
   \tag{4}
   \]

   whenever `f` is defined. This quantifies over every legal independently authored input, not just the preferred writer's output.
4. **Readback.** Each required reader answers correctly for every `x∈D(p)`. Each emitted native witness passes its specified checker for every such reading. A contract may ask for an equivalent native representative; its witness relation then explicitly requires `x≃w`. This is a particular universally checked witness relation, not a relaxation of correctness.
5. **Physical scope and cost.** All reads, writes, branch conditions, messages, layout changes, and witness outputs are feasible within the physical specification. Branches may depend only on received observations and the public request.

If an identity layout change is mandatory, impose it as a required physical operation denoting native identity. For example, extra white spacing may not be excluded merely because a preferred renderer emits packed columns. If an unrecognized pattern is not legal, reject it; do not assign it a guessed meaning.

### Theorem: necessity and sufficiency

These conditions are sufficient. Each writer establishes `R`. Induction using (4) preserves it under arbitrary finite sequences of independent assembly and revision. The readback condition proves the next native answer and witness are correct. The induction never uses the previous author's private state.

They are necessary within the stated physical and program bounds. Take a correct public notation, its accepted inscriptions, their admissible native readings, and its actual public procedures. Coverage gives condition 1; independence and correctness give conditions 2–4; the limits give condition 5. If (2) failed for a no-question deterministic contract, a separating future experiment would start from the same received inscription but require different answers. No public reader could be correct in both cases.

**Sound inclusion in (4) is intentional.** Equality would incorrectly prohibit erasing harmless distinctions. For addition, an assembled flat strip can admit more trees than the particular assembly produced, while every admitted tree supports the same promised uses.

After a handoff, the next author must use the global set `D(p')`. They may not substitute the smaller image `f[D(p)]` remembered by the last editor. A clarification repairs the next handoff only if its answer, or an equivalent distinguishing mark, accompanies that handoff.

### Why semantic classes alone are insufficient

Consider a physical channel that permits an initial write of either of two marks and then seals the page. A later recipient can read it but has no permitted erasure, overprinting, or fresh output page within the revision budget. Two native Boolean states can be encoded and read. Native negation cannot be implemented as a revised inscription. It fails physical closure even though the medium distinguishes both classes.

If reading and redrawing are permitted at the recipient's cost, the obstruction disappears. Whether that procedure is allowed is physical input, not something to silently assume.

## 4. Synthesis without an input parser

Assume finite native states; finite, effectively tabulated operation/request and observation families; finite physical states and primitive/output alphabets; terminating native checkers; and bounded public-program length, memory, and action count. Under these hypotheses the preceding condition is decidable by finite search:

1. Compute the expressible native states and, for deterministic contracts, their future-use classes.
2. Enumerate bounded physical writing, examination, assembly, revision, and readback programs from the raw primitives. Their tables describe physical effects and costs, without native meanings.
3. Enumerate legal inscription sets and interpretation relations. In the deterministic quotient specialization, assign each accepted page one future-use class, or reject it.
4. Check coverage, every legal input tuple, native domains, (4), requested answers, witnesses, compulsory layouts, and costs.
5. Return a satisfying convention with its procedures, or exhaust the finite search. Optimize only against a supplied objective and limits.

All search domains are finite. Soundness follows from Section 3. Completeness follows because any valid implementation within those domains is one of the candidates. With `q` native classes and `m` fully distinguishable raw pages, the decoder-only search has `(q+1)^m` assignments, before program choices. This is an existence/decision result, not an efficient general compiler.

For partial physical observations, enumerate observation-based decision trees or strategies on physical states. Do not allow a strategy to branch on unobserved physical state. A bounded step count makes that search finite. The replay implements the fully observed specialization, with the complete scan charged.

### Implemented finite specialization

`finite_synthesis.py` takes independent native state/read/partial-operation tables and raw page/create/physical-plan tables. Physical plans are indexed by raw inputs and arity, not by native operation names. No decoder is supplied. It derives the largest contextual congruence, accepted pages, a codebook, writers, readbacks, witnesses, and assembly/refusal policies. Its checker directly evaluates all native readings of all accepted raw tuples.

The exact optimization model charges full scans, declared physical actions, declared handoff/output costs, and native-witness costs. Computation and initial codebook distribution are excluded from that particular minimax objective and must be added if a deployment charges them. Initial authoring and later revision have independently specified allowable plans. Consequently, the sealed-page obstruction is a legitimate input.

Three complete JSON inputs are supplied. The nine selftest groups cover future-edit separation, addition/history, two symmetric optimal codebooks, insufficient capacity, nonpreferred accepted pages, all nine pairs of three accepted input pages, definedness, physical closure, and an exact budget threshold. The finite scalar example has minimum request cost 3 in its declared model: one scan, one physical change, and one unit of witness output. This number is not a human reading-time claim.

## 5. What cannot be derived

### 5.1 An unbounded decision algorithm is impossible

Given a Turing machine `M`, let native states be `(b,n)` for `b∈{0,1}` and `n∈ℕ`. Supply generators `(0,0),(1,0)` and the edit

\[
\operatorname{next}(b,n)=(b,n+1).
\]

Use the total computable observation

\[
q(0,n)=0,\qquad
q(1,n)=
\begin{cases}
1&\text{if }M\text{ halts within }n\text{ steps},\\
0&\text{otherwise.}
\end{cases}
\]

Let the medium have one observable page and only its identity revision. A correct notation for all generated states exists exactly when `M` never halts. If it never halts, every answer is 0. If it halts after `h` steps, `(0,h)` and `(1,h)` require different answers from the same page.

A universal terminating synthesis decider would therefore decide halting by negating its answer. Such a halting decider cannot exist: a program that loops precisely when the proposed decider says it will halt contradicts the decider on its own description. Every individual native operation and observation in the reduction is total and computable; the obstruction is the quantification over unbounded future work.

Finite search and proofs for particular infinite families remain possible. Sections 6–7 give two such families.

### 5.2 Physics and mathematics need not choose a unique glyph

Two equally writable/readable interchangeable marks can encode two native classes in either order. Swapping the marks preserves the raw physical problem and its costs. No symmetry-invariant choice singles out one codebook. The replay returns both optimal assignments.

A designer may choose a public ordering, use a compatibility requirement, or specify an additional objective. That supplies a convention; it does not recover an erased earlier intention. The constructions here use explicit lexicographic tie-breaks and fixed field allocations. They are not claimed to be uniquely preferred by the subject.

### 5.3 Future-use requirements really change the answer

The same ordered addition trees and physical strip need no grouping marks for evaluation and indexed leaf replacement. Add a first-operation query and the contract distinguishes trees that the strip identified. Similarly, an unpinned equality network always has the all-zero assignment; merely asking for unpinned feasibility does not distinguish crossing from joining. Boundary pinning does distinguish them. A present-value requirement cannot stand in for the missing future-use specification.

### 5.4 When a default is justified

There are three valid cases: evidence selects a reading; the public authoring contract makes a convention normative; or a proof shows every admitted reading is equivalent for all promised work, so any representative is valid. A convention that bare subtraction is left-associated is valid for authors who used that convention. It cannot retroactively determine which erased tree an earlier author built. If the original author cannot answer and the distinguishing evidence is gone, return the joint alternatives and refuse the separating task.

## 6. Tree assembly: derive sign strips

### 6.1 Native states and uses

Take full ordered binary subtraction trees with integer leaves `(a_1,...,a_n)`. Native uses are reading those leaves, evaluating, replacing an indexed leaf, and subtracting independently authored trees. Leaf positions concatenate under assembly. Structural subtree edits and chronology queries are separate contracts.

For each tree define

\[
s_i(T)=(-1)^{r_i(T)},
\]

where `r_i(T)` is the number of right-child edges on the root-to-leaf-`i` path. Structural induction gives

\[
\operatorname{eval}(T)=\sum_i s_i(T)a_i,
\qquad
s(T-U)=s(T)\mathbin{+\!+}(-s(U)).
\tag{5}
\]

The first sign is `+`. When `n≥2`, the second is `−`: a second right-child ancestor would require a second earlier leaf, contradicting its position as leaf 2.

### 6.2 The exact quotient and native readback

Every word with prefix `+,−` and an arbitrary remaining sequence of signs is realized by a subtraction tree. Partition indices `2,...,n` into consecutive intervals, each starting at a minus sign and continuing through its following plus signs. For each interval `[j,k]`, form the left-associated subtraction

\[
B_{j,k}=(((a_j-a_{j+1})-a_{j+2})-\cdots)-a_k.
\]

Starting at `a_1`, subtract these interval expressions in order, associating to the left. The first leaf of each interval acquires a minus coefficient; every later leaf of that interval acquires a plus coefficient. This is a native tree with the requested signs, and is the reader's native witness.

The exact future-use class is `(ordered leaf values, sign word)`. Sufficiency follows from (5): observations, replacements, and assembly all operate on those data. Necessity follows by reading unequal leaf lists. With the list fixed, unequal signs either give unequal current values or are separated by replacing a leaf with differing signs from `a_i` to `a_i+1`. A bounded literal alphabet with at least two integers also suffices: choose any different permitted replacement.

Thus for fixed values and positions there are exactly

\[
1\text{ class if }n=1,\qquad 2^{n-2}\text{ classes if }n\ge2.
\tag{6}
\]

For `n=4`, there are five ordered binary trees but four future-use classes. In particular,

\[
((a-(b-c))-d)\simeq a-(b-(c-d))
\]

for this contract: both have coefficients `+ − + −`. Their first operations are respectively `b−c` and `c−d`, so a chronology task separates them. For these two chain-shaped trees the first operation is forced; a general branching tree additionally needs a chronological schedule if time order is queried.

### 6.3 What authors write and how they assemble

The public strip convention gives each operand an occupied column. A row identifies occupied columns; arbitrary entirely white columns may be inserted before, between, or after them. Separate rows hold the coefficient bit, integer sign, and binary magnitude. Literal minus signs and coefficient signs are different fields. The first two coefficient fields are reserved white because their semantic signs are already fixed. There is one freely chosen coefficient cell for each later operand.

To subtract two received strips, scan both, concatenate their ordered integer lists, retain the left sign word and negate the right sign word. Emit formerly implicit signs where necessary at the new positions. Then write a legal result page. This procedure works for every valid page, including layouts that the preferred writer never emits. It does not use either original tree.

To replace a leaf, find its occupied column and change its literal fields. If its magnitude needs more bits, append enough magnitude rows, setting every other newly allocated cell white; all existing columns and coefficient marks retain their positions. Thus arbitrary integer replacement is supported when the medium permits page growth. A fixed canvas budget instead imposes an explicit capacity bound. Readback constructs the interval tree above and evaluates its native subtraction instructions. An independent traversal propagates signs through that native tree and checks its full coefficient word against the page. The checker therefore rejects a wrong-grouping witness even when its current numeric value happens to agree. Iterative traversals and a flat postfix witness avoid a tree-depth limit in the executable. For addition, all coefficient signs are positive; no grouping bit is required for the same value/replacement/assembly contract.

### 6.4 Exact diagnostic and sharp information bound

| Native construction | Coefficients | Value at `(3,2,0)` | After replacing the last leaf by `1` |
|---|---|---:|---:|
| `(3−2)−0` | `+ − −` | 1 | 0 |
| `3−(2−0)` | `+ − +` | 1 | 2 |

In the pre-convention medium, a bare ordered list of operands retains both readings. Current evaluation is safe; the proposed replacement followed by evaluation is not. In the adopted sign format, by contrast, a white coefficient cell explicitly means plus; it is not an unknown bit. Ask whether the final operand belongs to a right subtree of odd or even right-edge parity; here this is equivalently whether the first two or last two operands were combined first. The answer becomes the final coefficient bit on the transmitted page.

When payload values and locations are held fixed and layout conveys no additional information, an auxiliary `b`-bit field has at most `2^b` states. Equation (6) forces `b≥n−2`. The sign strip uses exactly `n−2` variable cells. This counts distinguishable binary choices, not ink strokes: white is also a readable symbol, and locating its cell is charged. If positions or other marks also encode choices, count that channel instead; the result is not a universal area lower bound.

![Actual subtraction bitmaps and the separating edit](evidence/figures/subtraction.svg)

### 6.5 Independent handoff

Alice supplies the nonpacked strip for `8−3`. Bob independently supplies the nonpacked strip for `2−(1−0)`. A new process receives just the two images and the public subtract request. It produces values `(8,3,2,1,0)` and signs `+ − − + −`, with value 4.

Another new process receives that resulting image and replaces leaf 5 by 1. A third reader obtains 3 and emits the native witness

\[
(((8-3)-(2-1))-1).
\]

The parent audit independently evaluates the withheld original tree

\[
(8-3)-(2-(1-1))=3.
\]

The two native trees differ but are equivalent for every promised use. The recipient was not given the original tree. This is justified representative selection, not a claim to recover the original construction. Additional fresh-process edits replace that leaf by 32 and then −33, producing −28 and 37. The first edit expands the page from four to six magnitude rows; its ten additional physical cells are charged.

## 7. Port identification: derive an equality-wire convention

### 7.1 Native subject and the same consequential step

A native equality network has Boolean variables, equalities between variables, and an ordered boundary list. Internal variables are existentially quantified. Its boundary relation is

\[
R_G=\{b:\partial G\to\{0,1\}:b\text{ extends to values satisfying every equality}\}.
\]

Native assembly identifies publicly selected unpinned boundary variables and existentially hides an explicitly selected set of unpinned boundary variables. Identification itself does not silently hide a terminal. A pin assigns 0 or 1 to an exposed terminal. Supported revisions set, replace, or remove visible boundary pins; the native answer is feasibility and, when feasible, a boundary assignment. An assignment or contradictory equality path in the network reconstructed from the image certifies that answer. It does not promise a witness indexed by the original author’s hidden internal vertices. A pin that becomes internal must be retained visibly or removed by an explicit native unpin action. The implemented seam operation refuses pinned seams.

Let `π_G` partition the boundary according to equality connectivity. Then

\[
G\simeq H\quad\Longleftrightarrow\quad R_G=R_H
\quad\Longleftrightarrow\quad \pi_G=\pi_H
\tag{7}
\]

for unpinned networks with the same boundary and this contract. Current pin maps are additional visible state. Equal relations remain equal under conjunction with another network, identification of variables, existential projection, and pinning; this proves sufficiency. If partitions differ, choose two terminals identified by one partition and separated by the other. Pin them to 0 and 1. One network is inconsistent and the other has an extension, proving necessity.

This is the same derivation as for trees: find the distinctions preserved by every future native context, then make each required distinction observable. The composition calculation now uses existential conjunction and variable identification, not a binary-tree grammar or sign concatenation.

### 7.2 Deriving the visible choice

At a four-terminal crossing, two native choices are

\[
P:\ N=S\ \land\ E=W,
\qquad
J:\ N=E=S=W.
\]

Their relations in terminal order `(N,E,S,W)` are

\[
R_P=\{0000,0101,1010,1111\},\qquad
R_J=\{0000,1111\}.
\]

Both admit the all-zero state. Pinning north to 0 and east to 1 separates them. Enumerating all 16 boundary assignments therefore derives two required classes. On a fixed four-arm support a single observable state cannot implement both; two are sufficient.

Allocate a reserved pixel beside the center. The explicit public tie-break assigns white to `P` and black to `J`. Authors who identify the two variables must write that pixel; authors who only cross the two wires leave it white. The physical distinction is available before interpretation, but this correspondence is a published convention. Exactly one pixel changes.

For an interface with at most three incident wire ends, our declared native primitive joins all incident ends. There is one native behavior for each such interface, so no extra bit is required. This is a stated native vocabulary, not a claim that arbitrary three-terminal relations are expressible.

### 7.3 General independent authoring and readback

The page consists of seven-by-seven binary tiles, a one-tile pin ring, and four asymmetric visible registration patches. Each tile records which of its north, east, south, and west wire ends are present and, for four ends, the derived marker bit. Adjacent ends must match. Boundary side/offset determines port identity. Every pixel is validated; malformed marks, unmatched seams, and hidden pin erasure are refused.

For arbitrary assembly, decode every input boundary partition and pin map, temporarily identify each terminal by input position and public side/offset, take the union of the input equalities and requested identifications, then restrict the resulting partition to the unhidden terminals. Their order is input order followed by each page’s visible boundary order. Preserve every surviving pin, compile the result with the all-partition writer below, and publish the correspondence to its new top ports `N0,N1,...`. The native requests refer to ordered exposed terminals; side/offset selectors are the public method of locating them on each page. The executable `compose` implements this procedure, including arbitrary hiding of unpinned terminals, without requiring equal heights or a geometric seam. A geometric seam is an additional direct implementation when its interfaces match.

The reader reconstructs native equality constraints from local visible ends and matching neighboring ends, then takes transitive closure. Temporary addresses such as `r0c0N` are generated from page coordinates; they are not persistent author identifiers. If a class is pinned to both values, emit a path of equalities from the 0 pin to the 1 pin. Otherwise assign its pinned value, or 0 if unpinned, and check every local equality and pin.

The scope includes every legal finite tiling: branches, bends, alternate routes, cycles, blank tiles, and empty boundary. A closed loop absent from the preferred compiler's output is explicitly accepted and checked. Correctness for arbitrary layouts follows because the decoded constraints are the conjunction of all local constraints with exactly the stated seam identifications. Grouping the conjunction in any order gives the same relation.

Every finite boundary partition can be authored. Use one column for each terminal and one horizontal bus row for each partition class. Drop each terminal's vertical stem to its class's bus. Crossing an unrelated bus leaves variables distinct; reaching its own bus joins them. At most `n²` interior tiles suffice for `n` terminals. `partition_board` implements this construction. Thus every finite equality network is expressible up to (7), even though the original internal graph or its construction history need not be recovered.

If the contract later allows deletion of a named original edge, (7) is not sufficient. For example, a path and a triangle can connect the same boundary vertices but react differently to deletion of a corresponding edge. One must preserve the edge targeting relation and recompute the future-use criterion. The implemented boundary contract makes no claim to answer that extra question.

![The one-pixel choice and native witnesses after the pin edit](evidence/figures/networks.svg)

![A separately compiled four-terminal partition](evidence/figures/partition.svg)

### 7.4 Handoff and native checks

Alice sends a north–south equality wire with the north pin 0. Bob independently sends an east–west equality wire with the east pin 0. A new assembler reads both pages and receives the public choice either to leave the variables distinct or to identify them. It writes the corresponding marker. Both resulting pages are initially feasible.

A new recipient changes the east pin to 1 and hands off only the updated page. The crossing reader returns

\[
(N,E,S,W)=(0,1,0,1),
\]

which the native equalities independently accept. The junction reader returns the visible equality path `N→E` with pins 0 and 1, proving infeasibility. The receiver reads only image cells and the public convention. In a second seam handoff, an `NE` fragment and an independently authored `SW` fragment glue to give equality between the visible terminals `N0` and `S1`. The general assembly procedure also reads those two input images, identifies and hides their selected seam terminals, and recompiles the result. A separate reader of that result obtains `N0=N1=1`; the public correspondence identifies which surviving input terminal became each new top terminal.

## 8. Resource accounting and ordinary alternatives

### 8.1 Measured costs

| Task | Charged physical work and transmitted evidence |
|---|---|
| Packed three-operand strip, four magnitude bits | 3 columns × 7 rows = 21 binary cells; one variable grouping bit. Integer signs, magnitudes, occupancy, and reserved cells are counted. |
| Independent sign handoff inputs | Alice: 42 cells; Bob: 56 cells, including all nonpreferred white gaps. Full input scan: 98 cells. |
| Assembled five-operand strip | 35 output cells; 77 bytes in the delivered text PBM. No tree or hidden identifier is transmitted. |
| Leaf replacement in that strip | 35-cell validation/scan; at most 5 literal-cell writes in place. The delivered new-file replay writes all 35 cells. A fresh recipient scans 35 cells again. |
| One-cell network | 21 × 21 = 441 cells, including registration and pin ring; 891 bytes in text PBM. Full readback pays for all 441. |
| Crossing versus junction | Exactly 1 additional black pixel at the designated location. Once the support is located, one binary probe separates them. |
| East pin `0→1` | 10 changed pixels: 7 erased and 3 added. A conservative tile rewrite writes 49 cells; the delivered new-file replay writes the full 441-cell raster. |
| Overlaying two one-cell fragments | 882 input cells scanned and a 441-cell result written; later recipient inspection is separate. |
| General selected-port assembly | Scan all input rasters and the public identification/hiding request; compute the resulting partition; write at most `49(n+2)²` cells for `n` surviving terminals, including the frame. Any transmitted port correspondence is additional communication. The two-fragment general handoff writes 588 cells. |

Public requests also carry an operation name and any target information. A leaf edit carries its index and new integer; a pin edit carries side, position, and value. Their encodings are additional communication, not free hidden targets. A public legend is setup communication, shared by every baseline as well. Witnesses are explicit output: the strip emits a native tree as a flat postfix program with `n` leaf instructions and `n−1` subtraction instructions; the network emits a boundary answer with at most one value per decoded wire end or an equality path as a certificate on the recovered grid, not on the original hidden graph.

For a strip with `n` operands, `B` magnitude bits and `W` physical columns, full scanning costs `(B+3)W`; growth to `B′` adds `(B′−B)W` cells before the literal-field update. The native arithmetic uses `n` signed additions, with intermediate bit length `O(B+log n)`. Native-tree witness construction uses `O(n)` nodes. Its flat program has `2n−1` instructions; literal and index bit lengths, JSON punctuation and the separately printed expression still count toward output bytes. The network parser scans the entire raster. A linear graph traversal suffices for solving; the executable sorts addresses for deterministic output, giving an `O(A log A)` upper bound for `A` physical cells, apart from optional full boundary truth-table enumeration. That optional listing costs at least its exponential output size and can be omitted with `--omit-truth-table`.

### 8.2 Baselines under the same contract

| Baseline | When it suffices | What must be charged / what it does not derive |
|---|---|---|
| Print the complete symbolic construction | Whenever the medium can encode the full term and the recipient can parse it within the budget. This is a valid universal fallback for finite constructions with effective syntax. | Encode symbols and framing in the same physical channel; scan, edit, and output the term. It preserves distinctions the specified contract may not need. Chronology still requires a schedule or log if a tree does not fix it. |
| Explicit grouping | Solves the three-operand diagnostic and tree-sensitive uses. | Parenthesis placement, nesting, matching, and scanning. With a fixed reserved binary choice for the two trees, ordinary explicit grouping already carries the necessary one bit. There is no claim that a new glyph outperforms it. |
| Signed expressions | Exactly supports the subtraction contract in Section 6. | Ordinary coefficient signs implement the `n−2` necessary binary choices when the operand positions are fixed. This familiar notation attains the proved information bound. |
| Ordinary crossing/junction marking | Exactly supports the local network distinction. | A fixed dot/marker convention supplies the required binary choice. Our one-cell marker reaches both the one-bit bound and one changed-cell bound in the declared grid. Its framing and localization are additional costs. |
| Globally unique labels | Can preserve identity if their allocation and routing meanings are public. | Write and locate labels, communicate matches or rename maps, and preserve them through edits. They are unnecessary for the examples because ordered leaf positions and side/offset ports suffice. Labels do not by themselves say whether a meeting joins two variables. |
| Bidirectional grammar with supplied syntax | Provides valid printing/parsing when that syntax already preserves the promised meanings and edits. | The grammar, symbol encoding, and physical limits. It does not by itself decide which native distinctions are safe to quotient. Such a grammar is an admissible candidate in the synthesis problem. |
| Parser for an existing diagram language | Already settles the task if it covers every declared legal layout and its public assembly/revision procedures satisfy Section 3. | Recognition plus semantic adequacy, composition, revision, and witnesses under the same costs. If it meets the constraints and bound, no new convention is required. |

No bit bound here establishes a general advantage over well-chosen ordinary notation. The result identifies what information and assembly rule are warranted, and proves when familiar notation already supplies them.

## 9. Executable evidence and provenance

Run from the extracted directory:

```sh
python3 replay.py
```

This uses only the Python standard library and no network. It recreates `evidence/summary.json`, detailed native traces and checks, all bitmap handoffs, three SVG figures, a SHA-256 manifest, and the standalone `Q171-figures.html`. Receiving processes use fresh temporary working directories and only public bitmap paths plus public operation requests. The audit retains original terms outside the receiving program's inputs and compares the results afterward. This demonstrates the absence of a private-state dependency; it is not a study of human author performance.

Recorded checks:

| Check | Result |
|---|---:|
| Finite synthesis test groups | 9 passed |
| All ordered subtraction trees with 1–8 leaves | 626 |
| Native unit-basis evaluations used to recover their coefficients independently | 4,707 |
| Accepted nonpreferred strip layouts | 684 |
| Raw network tile types | 17 |
| Native local tile assignments | 97 |
| Partial pinning cases | 337 |
| Compatible ordered pairs of one-cell fragments | 145 |
| Native assignments checked across those seam compositions | 1,954 |
| General two-input composition cases with enumerated public requests | 1,369 |
| Boundary assignments checked across those general compositions | 25,913 |
| All one-tile hiding subsets | 97 |
| General pin preservation/projection cases | 577 |
| All boundary partitions on 0–6 terminals | 279 |
| Malformed pixel, unmatched seam, and hidden-pin-erasure refusals | 3 |
| Illegal general composition refusals | 4 |
| Same-value native witness from the wrong future-use class | Rejected |

The 1,369 general composition cases use enumerated requests on every ordered pair of local tiles; they do not enumerate every multi-port identification relation. An additional 1,100-leaf native-witness check in the replay verifies that the iterative reader and flat output avoid the earlier recursive-depth limitation. The finite checks validate implementations and the displayed traces. The induction, congruence, sign-realization, and existential-conjunction proofs establish the unbounded family claims; the numerical tests alone do not.

To inspect a single handoff independently:

```sh
python3 signs.py read evidence/strips/edited.pbm
python3 networks.py inspect evidence/networks/cross_edited.pbm
python3 networks.py inspect evidence/networks/join_edited.pbm
python3 finite_synthesis.py synthesize inputs/bit_palette.json --out evidence/bit_result.json
python3 finite_synthesis.py verify inputs/bit_palette.json evidence/bit_result.json
```

### Relationship to the linked work

The source comparison is based on the specified commit `e466b5a`, fetched directly from GitHub. It does not report rerunning those repository engines or changing the repository.

- [Typed graphical composition](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/e466b5a/tools/engines/diagram_calculus/README.md) derives finite-semiring matrix gates and equations with ordered ports, abstract wire incidence, and sequential/parallel assembly supplied. The missing step here is the public physical convention and its independent-author closure.
- [Q133](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/e466b5a/archive/docs/research/addressed/Q133.md) explicitly limits its result to supplied graph/interval/refinement policies. This answer exposes the choice variables and searches the bounded implementation space, while proving why no unrestricted algorithm or unique visual preference follows.
- [Open deductions](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/e466b5a/tools/engines/open_deductions/README.md) derives joint boundaries and typed substitution from supplied source rules and graphical conventions. Its exact lexical readback additionally retains syntax or a recipe. Here, sign-class readback deliberately reconstructs an equivalent native tree and proves that this is enough for the stated edits.
- [Raster evidence](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/e466b5a/tools/engines/raster_evidence/README.md) already performs exact finite reader synthesis from complete source/layout/raster cases. This answer additionally synthesizes the public interpretation and physical assembly policies; it does not describe that earlier work as merely recognition.

## 10. Disposition of the request

The general decision is resolved by the exact finite realizability condition and the impossibility of an unrestricted terminating decision procedure. The two constructive families derive authoring fields and assembly rules, retain precisely the distinctions required by their contracts, support independently authored nonpreferred layouts, and return checkable native results after fresh handoffs. Missing future-use information and arbitrary visual tie-breaks are identified explicitly. The costs and ordinary-notation comparisons are scoped to declared channels, so no unproved aesthetic, perceptual, or global-optimality claim remains part of the result.
