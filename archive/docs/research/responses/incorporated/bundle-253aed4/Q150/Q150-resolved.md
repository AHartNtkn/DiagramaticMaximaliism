# Q150 resolved — derive predicates, then derive their graphical arrangement

## Result

There is an exact construction on two unbounded source classes:

1. shortest-path distance matrices of all finite nonempty connected unweighted partial cubes;
2. meet and join tables of all finite nonempty lattices.

The common construction derives predicates from native structure, orders their truth sets by implication, and groups comparable predicates into graduated rulers. A marker position records a prefix of true predicates. The **same theorem** determines when one ruler suffices and when several are necessary. The metric translation derives distance cuts. The lattice translation derives indispensable tests from the operation the reader is to perform. Neither translation receives a graphical vocabulary or an assignment of source meanings to marks.

The crucial lattice qualification is that nondistributivity obstructs preserving **both** operations by intersection and union. It does not obstruct union for joins alone. The construction derives both choices and proves their different costs.

This is a construction principle with explicit medium and operation assumptions, not a claim that a mathematical subject determines a unique picture. The diagrams can tie the best symbolic implementation. Their substantive derived choices are their predicate meanings, which predicates can use one ordered ruler, and which requested operations require a further rule.

## 1. Inputs, medium, and what is supplied

### Native input

A metric input is an integer matrix `d` indexed by an explicitly enumerated finite set `X`; the task is `(x,y) ↦ d(x,y)`. A lattice input is two exact operation tables, with task `(x,y) ↦ x∨y` or both lattice operations. State labels are opaque identifiers. The algorithms do not inspect subject names.

A family can instead specify native formulas and an effective finite enumeration for each size. The executable examples generate paths, cycles, grids, trees, divisor lattices, partition lattices, subspace lattices and newly generated ideal lattices this way. The resulting tables, without family names, enter the same adapters. A presentation by laws suffices for the family theorem when it proves the stated hypotheses; constructing an individual figure also requires the particular finite model or an effective way to evaluate it. Laws that admit several models do not select one model's predicate vocabulary.

This does not assume an algorithm for arbitrary presentations of possibly infinite structures. The requested construction theorem is on the two explicit growing classes above.

### General drawing and reading resources

Use an extensible two-dimensional sheet or screen. A reader can distinguish labelled integer graduations, the left-to-right order of a row, which row a marker occupies, and separate operand markers. General construction instructions may draw points, segments, labels and repeated rows. Coordinates are exact discrete graduations; no claim relies on resolving arbitrarily small physical distances.

The reader may count labelled unit steps, add integer displacements, select the farther-left or farther-right of two markers, and follow a stated finite implication rule. A label lookup is charged when used. Arbitrary state-specific answer annotations are not treated as free.

These resources give ordinary numerical order a visible realization. They do **not** specify that a tick denotes a distance cut, a lattice generator, an excluded upper bound, or a prime power. They do not specify the number of rows, the grouping of ticks, or the answer rule for this source. Those are outputs.

There is an authored general construction rule: a finite chain of distinguishable prefix lengths may be drawn at consecutive integer positions. The subject does not force the author to adopt this rule instead of every other possible medium. Once it is adopted, its semantic assignments and grouping are derived and checkable. No list such as “path picture, square picture, divisor picture, lattice picture” is supplied or searched.

## 2. The common theorem: implication determines ruler grouping

Let `X` be finite and let `P` be a finite set of distinct nonconstant predicates `p : X → {0,1}` that separate all states. Define

\[
T_p=\{x\in X:p(x)=1\},\qquad
E(x)=\{p\in P:p(x)=1\}.
\]

Only the incidence relation `p(x)=1` is needed by the common compiler. Write `p ≼ q` when `T_p ⊇ T_q`: if `q` is true, `p` must already be true.

### Theorem 1 — exact grouping and readback

Suppose

\[
C_i=(p_{i,1},\ldots,p_{i,r_i}),\qquad
T_{p_{i,1}}\supsetneq\cdots\supsetneq T_{p_{i,r_i}},
\]

and the chains `C_i` partition `P`. Define

\[
k_i(x)=|E(x)\cap C_i|.
\]

Then:

1. the true predicates on each chain are precisely its first `k_i(x)` predicates;
2. `x ↦ (k_i(x))_i` is injective;
3. one marker at position `k_i(x)` on each graduated ruler preserves every predicate reading;
4. the minimum number of rulers, when every predicate is read by one positive threshold on one ruler, is the minimum chain-partition size, equal to the width of the implication order.

**Proof.** Nested truth sets imply that truth at position `t` entails truth at every earlier position. Thus each chain's Boolean pattern is a prefix. Expanding every prefix recovers `E(x)`, and separation recovers `x`.

Conversely, predicates read as “the marker has reached threshold `t`” on a single ruler have nested truth sets. Incomparable truth sets therefore cannot be assigned to the same ruler. Any permitted ruler assignment partitions the predicates into chains, and any chain partition works by the construction above. The equality with maximum antichain size is Dilworth's theorem [R1]. This is a restriction on the stipulated threshold readings, not a lower bound for arbitrary programs decoding arbitrary marks. ∎

### Reproducible minimization

Create left and right copies of `P`, with an edge `p_L q_R` for each strict relation `T_p ⊋ T_q`. A maximum matching of size `ν` yields `|P|−ν` chains. Its matched edges cannot form a directed cycle because strict inclusion cannot cycle. Each resulting directed path is a chain. Conversely, adjacent links in a partition into `k` chains form a matching of size `|P|−k`. This proves optimality of the matching construction. The implementation additionally outputs an antichain of the same size and checks its pairwise incomparability.

The theorem determines a consequential graphical choice. Predicates are not merely assigned separate labelled cells: the compiler decides which of them can be replaced by successive thresholds of one movable marker. A chain of `m` tests becomes one marker with `m+1` positions; an antichain of `m` tests needs `m` markers under the stated reading.

### What the common compiler does not infer

It does not infer a native task from an arbitrary incidence table. A native adapter must also prove a readback equation for the task. It does not assume that different rulers vary independently. The legal coordinate tuples are exactly those coming from native states; a six-cycle, for example, supplies six legal binary triples, not eight.

## 3. Distance input: derive separation predicates from distances alone

A partial cube means a connected unweighted graph whose shortest-path metric admits an isometry into a Boolean hypercube with Hamming distance. This includes all finite trees, rectangular grids, hypercubes and even cycles; the construction and tests below do not receive an embedding.

### 3.1 Exact adapter and recognition

Given the matrix:

1. Validate integer metric axioms.
2. Derive the graph with an edge `uv` exactly when `d(u,v)=1`.
3. Compute its shortest-path distances and require equality with the supplied matrix.
4. For every edge derive the two sets

   \[
   W_{uv}=\{x:d(x,u)<d(x,v)\},\quad W_{vu}=X\setminus W_{uv}.
   \]

   Reject an equidistant state. Identify equal unordered bipartitions.
5. Choose one side `T_i` of each distinct cut and verify

   \[
   d(x,y)=\sum_i|[x\in T_i]-[y\in T_i]|
   \tag{1}
   \]

   for every native pair.

No original network, axis, cut or coordinate is input. The witness for a predicate is an edge pair `(u,v)` and a direction: the reader tests one distance comparison. A truth-table legend for that predicate is optional and incurs its full size.

**Soundness.** Equation (1) gives an injective Hamming isometry, and step 3 establishes that the input is the derived graph's shortest-path metric. Hence the accepted input is in the declared class.

**Completeness.** Take any hypercube isometry of a partial cube. A graph edge changes exactly one Boolean coordinate. Comparing distances to its endpoints tests precisely that coordinate, so its `W`-cut is the corresponding coordinate cut. Every nonconstant coordinate changes along some path, so every such coordinate is discovered. Two distinct active coordinates cannot induce the same cut: an edge changing one changes no other. Thus the discovered cuts give exactly (1). ∎

Step 3 matters. A finite selection of hypercube vertices can have Hamming distances different from shortest-path distances in its unit-edge graph. A successful Hamming readback alone would not recognize the declared graph class. The executable negative tests cover both a disconnected unit-edge graph and a connected graph with a detour.

### 3.2 The common grouping theorem gives the distance reading

Apply Theorem 1 to the oriented cut predicates. On a chain, two states select prefixes of lengths `a,b`; their selected predicates disagree in exactly `|a−b|` positions. Therefore

\[
d(x,y)=\sum_i|k_i(x)-k_i(y)|.
\tag{2}
\]

The graphical meaning is now derived: a threshold means crossing one particular distance separation; a marker means the prefix of separations satisfied by a state; distance is total ruler displacement. This is an `ℓ¹` reading. If two rulers are displayed as Cartesian axes, the reader adds axis displacements; a Euclidean diagonal is not the operation.

### 3.3 Orientation is a real design choice

Complementing a cut leaves (1) unchanged but can change which predicates imply which others. Two executable policies are provided:

- **Root policy:** try every native state `r`, orient every cut away from `r`, and minimize the chain count. Its optimum is among orientations having a native all-zero state.
- **All-orientations policy:** try all `2^m` orientations and minimize the chain count. This is an exact finite method; its exponential preparation cost is charged.

The root policy produces one ruler on every path by choosing an endpoint. It need not attain the unrestricted optimum. On the four-leaf star, every root orientation needs at least three rulers, while center `(1,1)` and leaves `(0,1),(1,2),(2,1),(1,0)` give an exact two-ruler reading. The implementation checks this `3 versus 2` distinction.

For this graph class, all-orientation minimization also attains the minimum integer `ℓ¹` dimension. Indeed, any integer `ℓ¹` coordinate expands into its consecutive threshold cuts. A unit graph edge changes exactly one coordinate by one; its threshold cut is recovered by comparing distances to its endpoints. Connectedness makes every active threshold crossed by some edge. Each threshold is consequently one of the derived cuts, and two thresholds cannot duplicate that cut because their separating edge has length one. Thresholds belonging to one coordinate are nested. Thus every such embedding gives an oriented chain partition of the derived cuts; the converse is (2).

This is not a new or faster metric-embedding algorithm. Eppstein already gives polynomial optimization of integer lattice dimension using a matching in the semicube graph [R2]. The simple all-orientation implementation is provided for transparency and small reproducible examples. Our common theorem explains the same grouping decision after two different native translations; it does not outperform that baseline.

### 3.4 Required path and square tests

For the four-state path `A—B—C—D`, orient cuts away from `A`. Their true sets are

\[
\{B,C,D\}\supset\{C,D\}\supset\{D\}.
\]

They form one chain. The derived positions are `0,1,2,3`, and ordinary line distance computes every requested value.

For the square cycle `A—B—C—D—A`, the two cuts can have true sets `{B,C}` and `{C,D}`. Neither implies the other. They give

\[
A\mapsto(0,0),\ B\mapsto(1,0),\ C\mapsto(1,1),\ D\mapsto(0,1).
\]

All four bit patterns are realized, so independence is justified in this specific example. Opposite states have distance `2` by summing the two disagreements.

**Why the previous convention fails.** In any ordinary line-distance drawing, opposite states `A,C`, whose distance is `2`, can be put at `0,2`. Both `B,D` must have distance `1` from both, forcing both to position `1`; this contradicts `d(B,D)=2`. This excludes every isometry to a line, regardless of labelling. It does not exclude a one-line code with a non-distance decoder.

### 3.5 Growing and fresh metric inputs

For an `a×b` unit grid, the derived predicates split into `a−1` successive row thresholds and `b−1` successive column thresholds. For `a,b≥2`, a cut from each direction crosses, so two rulers are necessary and sufficient in the threshold construction. The fresh `3×4` example reads `(0,1)` to `(2,3)` as `2+2=4`.

For a six-cycle the three cuts are pairwise incomparable in every orientation: each side has three states and the sides are distinct. Three rulers are necessary, but only six of their eight binary settings denote native states. The fresh operands `B,E` have coordinate difference sum `3`. This example prevents an invalid inference from “different rulers” to “all combinations are available.”

The algorithm is reused for every new table. It does not claim that adding unseen states to a previously compiled metric requires no recompilation or validation.

## 4. Lattice input: derive marks from the requested operation

From the supplied tables derive `x≤y` by `x∧y=x`. Validate associativity, commutativity, idempotence and absorption. Bounds then follow from finiteness. The input supplies no preferred generators, Boolean tests, selected subsets or geometric interpretation.

### 4.1 If the requested operation is join, exact union is always available

Let `M` be the meet-irreducibles other than the top:

\[
m\in M\iff m\ne1\ \text{and}\ m=a\wedge b\Longrightarrow m=a\text{ or }m=b.
\]

Derive the predicates

\[
q_m(x)=[x\not\le m],\qquad Q(x)=\{m\in M:x\not\le m\}.
\tag{3}
\]

The mark means that the native upper constraint `m` is ruled out. This meaning is computed from the tables.

**Why these tests are derived from the task.** Every nonconstant join homomorphism `h:L→{0,1}` has a nonempty zero set closed under joins and downward under `≤`. Being finite, that set has a maximum `a`, so it equals `↓a` and `h(x)=[x≰a]`. These are all the elementary Boolean join readings, not a hand-selected vocabulary.

Every element is a meet of meet-irreducibles above it. The proof is induction upwards: a nontop element either is meet-irreducible or is a meet of two strictly greater elements. Hence

\[
x=\bigwedge\{m\in M:x\le m\}
 =\bigwedge(M\setminus Q(x)),
\tag{4}
\]

where the empty meet is the top. Thus `Q` is injective.

Each `q_m` is indispensable among Boolean join readings. A meet-irreducible in a finite lattice has a unique upper cover `m⁺`: if it had two distinct upper covers, their meet would be `m`; conversely, two strict upper elements whose meet is `m` lead to at least two covers. Any `q_a` separating `m` from `m⁺` must have `m≤a` and `m⁺≰a`. Unique-cover minimality then forces `a=m`.

Finally,

\[
x\vee y\le m\iff x\le m\text{ and }y\le m,
\]

so

\[
Q(x\vee y)=Q(x)\cup Q(y).
\tag{5}
\]

The common compiler groups these tests by implication. On each ruler, union of prefixes is the longer prefix. The reader constructs the join by moving each result marker to the farther-right operand position, then reads its native value by (4).

This works for **every finite lattice**, including nondistributive ones. A join-only task does not require closure after union if the mark meanings are chosen this way.

### 4.2 Derive the other convention without prescribing intersection

Alternatively, derive the nonzero join-irreducibles `J`. They form the unique inclusion-minimal join-generating subset of `L`.

To prove generation, induct downward: every nonzero element either is join-irreducible or is a join of two strictly smaller elements. To prove necessity, if a finite join-generating set generates an irreducible `j`, one of its joinands must equal `j`.

The native join laws are associative, commutative, idempotent, and have a bottom. Consequently a raw finite selection `S⊆J` can be interpreted as `∨S`: ordering or repeating the selections has no effect. Different selections can denote the same native element. Resolve this by the exact saturation

\[
P(x)=\{j\in J:j\le x\},\qquad
c(S)=P\left(\bigvee S\right).
\tag{6}
\]

Every `x` equals `∨P(x)`, so `P` is injective, and its legal selections are exactly the fixed points of `c`. Directly from the definition,

\[
P(x\wedge y)=P(x)\cap P(y),\quad
P(x\vee y)=c(P(x)\cup P(y)).
\tag{7}
\]

Intersection has been obtained as a consequence of the derived meanings; it was not supplied as a requirement of the input. On rulers, meet is the farther-left marker. Join is farther-right followed by the transported closure.

For the join-preserving convention, the dual correction is

\[
i(S)=Q\left(\bigwedge(M\setminus S)\right),\qquad
Q(x\wedge y)=i(Q(x)\cap Q(y)).
\tag{8}
\]

Here `i(S)` is the largest legal selection included in `S`. Every legal `Q(x)⊆S` implies `x≤m` for all `m∉S`, hence `x≤∧(M\S)`, proving maximality. The dual argument proves that `c(S)` is the smallest legal superset of `S`.

### 4.3 Exact ruler optima, beyond a fixed predicate list

**Theorem 2.** For every finite lattice:

\[
\begin{aligned}
\min\{k:L\hookrightarrow\prod_{r=1}^{k}C_r\text{ injective, meet=min}\}
 &=\operatorname{width}(J),\\
\min\{k:L\hookrightarrow\prod_{r=1}^{k}C_r\text{ injective, join=max}\}
 &=\operatorname{width}(M).
\end{aligned}
\tag{9}
\]

The `C_r` may be arbitrary finite chains. The one-state lattice needs zero rulers.

**Proof of the first equality.** An injective meet-preserving chain map `f` is monotone. For each attained nonminimal coordinate threshold, its inverse image is an upward set closed under meets. It therefore equals a principal filter `↑p`. All thresholds on one coordinate give a chain of such `p`.

Let `A` be the set of all threshold elements. For any `x`, put `y=∨{p∈A:p≤x}`. Then `y≤x`, and `y` satisfies every coordinate threshold satisfied by `x`; hence `f(y)=f(x)` and injectivity gives `y=x`. Thus `A` join-generates `L` and must include every `j∈J`. Each coordinate supplies a chain, so at least `width(J)` coordinates are necessary. A minimum chain partition of `J`, encoded by prefix lengths, attains the bound by Theorem 1 and (7). The second equality is the order-dual proof. ∎

This excludes compressing incomparable indispensable tests even by adding redundant thresholds. It does not exclude a nonmonotone single integer code with a lookup decoder, a vector-space span reading, or some other operation than coordinatewise min/max.

### 4.4 The exact law controlling two literal operations

For finite lattices, the following are equivalent:

1. the lattice is distributive;
2. `P` preserves joins by raw union;
3. some injective display preserves meet by intersection and join by union;
4. a faithful product-of-chains display preserves both meet by min and join by max.

**Proof.** In a distributive lattice, if `j≤a∨b` and `j` is join-irreducible, then

\[
j=j\wedge(a\vee b)=(j\wedge a)\vee(j\wedge b),
\]

so `j≤a` or `j≤b`. Thus (6) preserves union; the prefix compiler then preserves min/max. Conversely, intersection and union satisfy distributivity, as do coordinatewise min and max on chains. An injective map preserving both operations transfers that equality back to the native lattice. ∎

This is the finite distributive-lattice theorem in the form needed here; a machine-checked treatment of the classical result is available in [R3]. For a distributive lattice, arbitrary raw `J`-selections can still need downward closure. The assertion that closure disappears concerns unions of **legal input drawings**.

In a distributive lattice the two derived predicate families coincide up to renaming. For `j∈J`, the elements not above `j` are closed under join, with maximum `m_j`; then `j≤x` iff `x≰m_j`. If `m_j=a∧b` with both `a,b>m_j`, maximality would give `j≤a,b`, hence `j≤m_j`, a contradiction. Thus `m_j` is meet-irreducible. Conversely every `q_m` must occur: `P` is an injective family of Boolean join homomorphisms, and Section 4.1 proved each `q_m` indispensable in any such family. Thus either task-directed translation produces the same truth sets.

## 5. The changed lattice input, repairs, and a growing cost tradeoff

### 5.1 `M3` falsifies the earlier simultaneous reading

Write the three atoms as `a,b,c`. Its five `P`-selections are

\[
\varnothing,\quad\{a\},\quad\{b\},\quad\{c\},\quad\{a,b,c\}.
\]

The union `{a}∪{b}={a,b}` is not the drawing of `a∨b=1`. The derived closure rules are exactly

\[
\{a,b\}\Rightarrow c,\quad
\{a,c\}\Rightarrow b,\quad
\{b,c\}\Rightarrow a.
\tag{10}
\]

No sound positive rule with zero or one premise can produce the missing mark: the empty selection and each singleton are already closed. Thus a repair that retains these meanings and uses positive implications needs a test depending jointly on at least two selected marks. Binary rules suffice. This identifies an exact additional capability for this repair model.

The impossibility of simultaneously retaining both raw operations does not depend on these particular marks. In `M3`,

\[
a\wedge(b\vee c)=a\ne0=(a\wedge b)\vee(a\wedge c).
\]

Every injective intersection/union interpretation would make these equal.

### 5.2 A working join-only alternative changes mark meanings

The `Q`-selections are

\[
Q(0)=\varnothing,\ Q(a)=\{b,c\},\ Q(b)=\{a,c\},\
Q(c)=\{a,b\},\ Q(1)=\{a,b,c\}.
\]

Now union computes every join exactly. Intersection of the drawings of `a,b` gives `{c}`, whose interior is empty, the drawing of `a∧b=0`. Loss of distributivity forces reconsideration of at least one of the two proposed visible operations, not specifically the join operation.

Another valid reading sends the atoms to the three one-dimensional subspaces of `F₂²`. Meet is subspace intersection and join is span. This requires a span operation in the reader's repertoire. The abstract lattice does not select this medium or this field uniquely: three distinct lines in a real two-dimensional vector space, together with zero and the whole space, also realize these five meet/join values. The small counterexample rules out set union, not subspace span.

### 5.3 Same grouping reason on different growing source families

The native metric translator supplies cut predicates; the native lattice translator supplies indispensable operation predicates. After either step, **nested truth sets permit one prefix ruler and incomparable truth sets prohibit it**. Neither adapter decides the ruler grouping.

| Independently given native family | Derived predicates | Derived grouping |
|---|---|---|
| Unit path on `n` states | `n−1` successive distance cuts | One ruler |
| Unit square-cycle metric | Two crossing cuts | Two rulers |
| Finite lattice chain with `n` elements | `n−1` successive order thresholds | One ruler |
| Boolean lattice of rank `r` | `r` incomparable indispensable tests | `r` rulers |
| Divisors of `N=∏p_i^{e_i}`, with gcd/lcm | Prime-power irreducibles derived from the tables | One ruler for each distinct prime |

The divisor conclusion follows directly: a divisor with at least two nonzero prime exponents is the lcm of proper divisors, while each prime power is join-irreducible. Its irreducibles are chains `p_i,p_i²,…,p_i^{e_i}`, with different-prime chains incomparable.

For `360`, the compiler obtains `2<4<8`, `3<9`, and `5`, without receiving prime-exponent coordinates. Fresh operands read

\[
18\mapsto(1,2,0),\quad40\mapsto(3,0,1).
\]

Maximum gives `(3,2,1)`, decoded as `360`; minimum gives `(1,0,0)`, decoded as `2`. Symbolic prime-exponent tuples have exactly the same algebraic efficiency.

### 5.4 Partition lattices prove a substantive operation-versus-size tradeoff

For partitions of an `n`-element set with `n≥1`, ordered by refinement, `J` consists of the `binomial(n,2)` pair-merges. A mark `ab` means that terminals `a,b` belong to the same partition block. Distinct pair-merges are incomparable, so Theorem 2 forces `binomial(n,2)` rulers when meet must be minimum.

Closure is transitivity, with three binary implications for each unordered triple:

\[
\{ab,bc\}\Rightarrow ac.
\]

There are `3 binomial(n,3)` rules. Repeated application joins vertices along paths and selects every pair in each connected class, exactly computing the join partition's code.

For the fresh operands `12|34` and `1|23|4`, union selects `12,23,34`; closure adds `13,24,14`, producing the indiscrete partition.

In contrast, the meet-irreducibles are precisely two-block partitions. A partition with `k` blocks has `binomial(k,2)` upper covers, so exactly `k=2` gives a unique upper cover. There are `2^(n−1)−1` unordered nontrivial bipartitions, and they are pairwise incomparable. Therefore

\[
\begin{array}{ll}
\text{retain meet=min; add closure for join:}&\binom n2\text{ rulers},\\
\text{retain join=max:}&2^{n-1}-1\text{ rulers}.
\end{array}
\tag{11}
\]

The second lower bound holds for every injective join-preserving chain display, not just the explicit `Q` code. For this family, removing the closure step can require exponentially many rulers. A pure join task can therefore warrant either construction, depending on the cost assigned to marker count versus reader operations. The laws determine this tradeoff; they do not choose a human cost preference.

The linked lattice engine already tests partition closure [R4]. It is used here as a check and as a source of the proved dual ruler-count tradeoff, not presented as a previously unimplemented partition algorithm.

## 6. Construction and readback are executable

The accompanying directory has complete Python implementations, without external Python packages:

- `metric_native.py`: exact metric recognition, cut meanings and witness edges;
- `lattice_native.py`: validation, both derived predicate families, closures and native decoding;
- `q150_core.py`: the common matching-based ruler compiler, certificates, rule synthesis, and metric orientation policies;
- `render_q150.py`: a single renderer for the common output format;
- `run_q150.py`: fresh native model generation, exhaustive selected-model checks, and HTML generation.

Run:

```sh
python3 run_q150.py --output output
python3 audit_q150.py
```

The HTML has operand and operation controls, an exact initial SVG, derived predicate meanings, and the implication rules actually used. The same drawing routine handles all fourteen examples. It receives predicates, chain partitions, coordinates, and a short operation program. It has no branch selecting a drawing by model name. The Python compiler and static SVG construction have no fixed predicate-count limit. The supplied browser demonstrator is explicitly limited to 15 predicates for its JavaScript bit operations; the exhaustive rule routine defaults to a configurable 16-predicate limit. Larger inputs can use the unbounded Python/SVG route and the exact native closure fold instead of exhaustive rule preparation.

The readback programs compute distance by summing displacements, and lattice operations by union/intersection with the appropriate derived fixed-point rules. The HTML has a catalogue of native state labels and their codes for selecting inputs and identifying output labels. It has **no native pair-answer table**. That state catalogue still has a cost: `n` labels and their coordinate/selection data, and output identification scans it. The catalogue does not justify a claim of free native decoding.

### Recorded validation

The deterministic run uses seed `15020261204` and reports:

| Check | Executed amount |
|---|---:|
| Metric models | 45 |
| Ordered metric pairs | 3,880 |
| Finite lattice models | 40 |
| Ordered lattice pairs, each checked in both encodings | 9,600 |
| Raw selections checked for closure/interior | 3,584 |
| Metric rejection probes | 6 |
| Interactive examples | 14 |

Native models include generated trees, generated ideal lattices, fresh grids and divisor lattices, partitions through five terminals, and subspaces of `F₂³`. Several inputs are relabelled before compilation. This tests fresh native structures and not just new selections in a fixed demonstration table. Every reported lattice pair is checked against both native operations and both predicate conventions.

The generic matching code was independently compared with exhaustive antichain enumeration on 357 distinct transitive orders generated on five topologically indexed points; `audit_q150.py` reproduces that comparison. Raw-mask validation also checks that negative or out-of-vocabulary selections are rejected. These are finite executable checks of the implementation; the unbounded claims rest on the proofs above.

The actual JavaScript embedded in the explorer also passes all 3,104 displayed distance/join/meet queries against freshly generated native tables. With Node.js 18 or later, reproduce this using `python3 test_explorer.py --html output/Q150-explorer.html`. This tests readback execution with a minimal document interface, not a full browser layout. The overview and standalone SVGs are separately inspectable.

## 7. Full cost accounting and comparisons

Let `n` denote the number of native states, `m` the number of derived predicates, `w` the number of rulers, and `R` the number of emitted implication rules. Bounds below count exact comparison/table operations; a bitset operation on `b` bits additionally costs `O(ceil(b/W))` machine words. Ruler positions and source indices need their usual logarithmic bit lengths. Human perceptual time is not inferred from these bounds.

### Translation and preparation

| Work | Cost of the supplied straightforward implementation |
|---|---|
| Read metric or two lattice tables | `Θ(n²)` entries |
| Metric validation including triangle checks | `O(n³)` comparisons |
| Unit graph distances and edge-cut extraction | `O(n(n+e)+ne)` operations for `e` derived edges |
| Verify metric cut readback | `O(n²m)` bit comparisons |
| Lattice law checks and both irreducibility lists | `O(n³)` table operations |
| Predicate incidence | `O(nm)` bits |
| Inclusion tests and simple bipartite matching, one orientation | `O(nm²+m³)` scalar operations |
| All native-root metric orientations | At most `n` grouping runs |
| Every metric orientation | `2^m` grouping runs |

For connected partial cubes, `m≤n−1`: each cut must be crossed by a fixed spanning tree, and each tree edge crosses one cut. The root-policy implementation is consequently polynomial. The all-orientation routine deliberately raises a resource-limit error above its explicit `max_cuts` setting; the general theorem and the known polynomial metric algorithm [R2] are not limited to that demonstration setting.

### Rule preparation and operation cost

A generic exact closure basis can be built by enumerating all raw selections in increasing cardinality. For a raw `S`, compute native `c(S)`. If previously emitted rules do not yet derive it, add the missing consequences with premise `S`. Every rule is sound, so adding rules cannot spoil previously verified closures. After processing every `S`, fixed-point saturation is exact for every raw selection.

This is exhaustive preparation, not a hidden cheap oracle. In the common implementation, legal-code intersection costs `O(n)` bitset operations per raw selection; saturation needs at most `m+1` passes over `R` rules. A safe bound is

\[
O\bigl(2^m[n+(m+1)R]\bigr)
\]

bitset operations, plus validation and ordering. Since `R≤2^m`, a worst-case bound is `O(m4^m+n2^m)`. Storage includes rule premises and conclusions. Generic closure may instead use the original join table in `O(m)` native table operations, but that retains and uses the symbolic solver and its table; it is not a purely visual constant-cost repair.

The partition family has a separately proved compact transitivity basis. Its size is `3 binomial(n,3)` where here `n` counts terminals, not lattice states. A direct all-pairs transitive-closure procedure gives a polynomial reading; this does not make the generic table-to-rule discovery algorithm polynomial in terminal count.

Once coordinates are available, distance takes `O(w)` differences and additions. Raw min/max takes `O(w)` comparisons. Rule saturation has its displayed cost. Encoding an arbitrary state from native metric data needs `m` cut tests, each comparing two distances. Encoding from a lattice table needs `m` order tests. Native lattice decoding can fold the selected `J` elements by join or the unselected `M` elements by meet in `O(m)` table operations. The HTML instead uses an explicitly stored state catalogue.

### What a comparison can honestly claim

| Baseline | What the derived language changes | What it does not establish |
|---|---|---|
| Native distance table | Exposes separations and gives reusable additive coordinates | A table already answers an indexed pair in one lookup |
| Native lattice tables | Exposes indispensable predicates and operation-preserving groupings | A native join table already answers an indexed pair in one lookup |
| Native symbolic coordinates, prime exponents, bitsets or partitions | Gives the same algebra a graphical reading | No general computational or perceptual speedup |
| Original graph with step counting | Replaces path finding by ruler differences after compilation | Source translation is not free; graph navigation may be preferable |
| Fixed candidate-language search | A proved parametric constructor generates the meanings and grouping | A search including this constructor can tie it exactly |
| Labelled Boolean cells | Replaces a chain of `m` varying marks by one of `m+1` marker positions | The `m` threshold meanings and graduations may remain |
| Pair-answer lookup figure | Uses short operation programs instead of storing every pair answer | Input/output state catalogues and rule legends still count |
| Standard metric embedding/cut methods | Explains their role within the common cross-subject grouping theorem | No improvement over the best metric-specific optimizer is claimed |

With a source table, the source itself already has quadratic size. For the divisor family a prime-exponent method can avoid enumerating every divisor; for partitions, a native graph/partition algorithm avoids enumerating all lattice states. These are stronger computational baselines than the demonstration's dense tables. The claimed contribution is the derivation and proof of a reusable graphical convention and of its exact restricted tradeoffs.

The finite profile engine in [R5] already enumerates Boolean observations and derives quotient operations; it is not merely a menu of named shapes. The continuous engine [R6] already constructs candidates with ten authored production rules. The lattice engine [R4] already derives `J` marks, closure rules and the distributivity criterion. The present resolution uses those baselines honestly: it adds a common grouping theorem, a task-directed dual construction, exact chain-coordinate optima, and the operation-versus-size comparison. It does not claim universal discovery beyond a stated construction language.

## 8. Choices left open and the requirements for a third subject

The source does not fix colours, fonts, sheet orientation, the ordering of rulers, how to break ties between minimum chain partitions, a metric cut orientation, or which operation to keep literal when a tradeoff exists. The set of valid minimum solutions is preserved by native isomorphism; an index-based tie-break need not preserve an individual symmetric layout.

Several media can realize the same derived structure: rulers, labelled counters, prefixes of marked cells, set selections, or a suitable geometric incidence system. Theorem 1 compares the specified threshold reading. Theorem 2 compares operation-preserving chain coordinates. The line-distance and distributivity obstructions exclude precisely their stated conventions.

A third subject can use the common compiler after establishing all of the following:

1. **Effective native data:** instances, equality, and the requested task can be evaluated or certified exactly on the admitted family.
2. **Derived separating tests:** a finite predicate set is computed from native structure, with native meanings and a proof that distinct required states are distinguished. An arbitrary state-number code does not by itself give the desired structural readback.
3. **Task factorization:** prove how the requested native output is computed from predicate selections or prefix positions, and how the result is read back in native terms.
4. **Implications and polarity:** establish truth-set inclusion and determine which predicate complements are semantically permitted. The metric and lattice translations supply different polarity freedoms.
5. **Legal states and repair:** characterize or validate which coordinate tuples denote states; provide a proved closure, interior, or other correction if intermediate settings may be illegal.
6. **Reader resources and accounting:** identify the available visible operations, exact precision, encoding work, legends, rule generation, drawing area, reading work and output-decoding cost.

If these conditions hold, Theorem 1 applies without a new renderer. The native adapter must supply the substantive mathematical evidence; passing a subject name to a specialized renderer would not supply it. Failure of one predicate/operation contract does not exclude another construction.

## 9. Completion against the request

| Requested issue | Resolution |
|---|---|
| Derive mark roles from native input | Distance comparisons; indispensable join or meet tests, derived from tables |
| Derive an arrangement choice | Exact chain grouping, matching certificate and antichain lower bound |
| Same reason on different native structures | Theorem 1 used unchanged after metric and lattice translations |
| Growing source classes | All finite connected unweighted partial cubes and all finite lattices |
| Changed metric convention | Line-distance impossibility for the square; two-cut repair |
| Changed lattice convention | Distributivity obstruction, exact binary closure repair, and dual join-only alternative |
| Inspectable reproducible diagrams | One generic HTML/SVG renderer; complete source and deterministic checks |
| Fresh native instances and readback | Generated, relabelled and independently specified metric/lattice inputs |
| Baseline and lookup comparison | Section 7, including all preparation/encoding/decoding costs |
| Remaining choice and third-subject assumptions | Section 8 |

No assertion of a unique medium, unrestricted graphical optimum, universal discovery algorithm, or human performance advantage is needed to establish the requested construction principle.

## References

- **[R1]** R. P. Dilworth, *A Decomposition Theorem for Partially Ordered Sets*, Annals of Mathematics 51(1), 161–166 (1950). [Primary paper](https://mathweb.ucsd.edu/~asuk/dilworth.pdf).
- **[R2]** David Eppstein, *The lattice dimension of a graph*, European Journal of Combinatorics 26, 585–592 (2005), DOI 10.1016/j.ejc.2004.05.001. [Author's preprint](https://arxiv.org/abs/cs/0402028). Used as the existing stronger metric-optimization baseline.
- **[R3]** Matthew Doty, *Birkhoff's Representation Theorem For Finite Distributive Lattices*, Archive of Formal Proofs (2022). [Formal proof entry](https://isa-afp.org/entries/Birkhoff_Finite_Distributive_Lattices.html). The original theorem is G. Birkhoff, *Rings of sets*, Duke Mathematical Journal 3(3), 443–454 (1937), DOI 10.1215/S0012-7094-37-00334-X.
- **[R4]** Supplied repository, commit `1de9bbe`, [lattice language README](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1de9bbe/tools/engines/lattice_languages/README.md).
- **[R5]** Supplied repository, commit `1de9bbe`, [finite-profile proofs](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1de9bbe/tools/engines/carrier_discovery/PROOFS.md).
- **[R6]** Supplied repository, commit `1de9bbe`, [continuous constructors README](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1de9bbe/tools/engines/continuous_carrier_discovery/README.md).

The proofs specific to this synthesis are given in full above. `Q150-validation.json` records the executed finite checks. These tests support implementation correctness; they are not substituted for the unbounded mathematical proofs.
