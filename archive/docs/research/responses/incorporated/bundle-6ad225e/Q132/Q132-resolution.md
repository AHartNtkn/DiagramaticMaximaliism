# Q132 resolved: derive activities and compare their costs before choosing a workload

## 1. Result and scope

There is a complete construction for the following unbounded class: finite affine model families over the two-element field, equipped with finitely many structural linear maps. It accepts the equations, maps and one legal instance. It accepts no selected question, edit, workload, renderer or table pairing a subject with a visual method.

The construction produces alternative drawings, source-denoted observations, source-denoted legal translations, executable readers, executable manipulations, and separating experiments. Its comparison retains the identity of each source experiment. It does not replace that identity with a histogram or a workload-weighted score.

The central formulas are these. Write the source state as

\[
x=x_0+Nz,\qquad z\in\mathbb F_2^d,
\]

and store the display bits \(y=Bz\), where \(B\) is invertible. Then

\[
\boxed{R_B(q)=\operatorname{wt}(qB^{-1})},\qquad
\boxed{W_B(\delta)=\operatorname{wt}(B\delta)}.
\]

The first quantity is the exact number of bit inspections needed to return the source observation \(qz+c\). The second is the exact number of single-cell toggles needed for the source translation \(x\mapsto x+N\delta\). The equalities allow adaptive readers; they hold in every finite dimension. Section 5 proves them, extends them to vector results and redundant displays, and gives an exact characterization of terminal experiments with branching.

The method derives higher-level operations from inverse columns. On graph edge chains it derives cycle additions. On Boolean polynomials it derives additions invariant under a specified finite difference. On a fresh simplicial-chain input it derives tetrahedral-cycle additions. A kernel of dimension zero prevents these invariant-preserving controls; a visual resemblance to a cycle or region does not suffice.

This resolves the requested construction and guarantees for the declared class. It does not claim an optimal graphical language for every mathematical subject or a model of human visual attention. The remaining designer choices are listed explicitly in Section 12; they are choices of source structure, device and resource allowances, not missing steps in the construction.

## 2. Starting data and reusable source language

### 2.1 Subjects

A presentation supplies:

1. An ordered list of \(m\) source coordinates.
2. Equations \(Ax=b\), with \(A\in\mathbb F_2^{p\times m}\), whose solution set \(X\) is nonempty.
3. Finitely many structural maps \(H_j:\mathbb F_2^m\to\mathbb F_2^{h_j}\), with ordered output labels.
4. An instance \(x\in X\), used only to populate the drawing after its coordinates and geometry have been chosen.

All dimensions are unbounded. An inconsistent presentation or an illegal instance is rejected. The empty coordinate list, singleton model families, zero maps, dependent equations and dependent map rows are permitted.

Examples of structural maps are vertex–edge incidence, simplicial boundary, and finite difference of a Boolean polynomial. Declaring those maps is mathematical input. The procedure does not infer a topology or an algebraic operation from an unlabeled bit string. Equations and structural maps are not a task shortlist: every source-coordinate observation and every legal translation remains expressible and is compared, whether or not it is a row of a supplied map.

The executable JSON schema has `name`, `variables`, `equations`, `maps`, and `instance`. An equation has `terms` and `value`. A map has `name`, `outputs`, and `rows`. **Each row is a list of source indices, not a dense list of zeroes and ones.** Repeated indices cancel modulo two. Initial example files contain no additional fields. Optional `definitions`, used for the later abbreviation test, name expressions without adding structural maps or device instructions.

### 2.2 Activities

An affine observation in the original subject is

\[
\operatorname{Obs}(r,c)(x)=rx+c,
\quad r\in\mathbb F_2^{1\times m},\ c\in\mathbb F_2.
\]

A vector construction returns a tuple of these explicit bit values. A translation is

\[
\operatorname{Shift}(v)(x)=x+v,\qquad Av=0.
\]

These quantify over all coefficients and all legal translation vectors. They are not finite menus. A returned tuple can be retained, passed to another construction, or used for control; output size and retained state must be charged.

The executable finite-program grammar is the following algebra:

\[
\begin{aligned}
P::={}&\operatorname{Return}[\operatorname{Obs}(r_1,c_1),\ldots,\operatorname{Obs}(r_s,c_s)]\\
 &\mid\operatorname{Shift}(v);P\\
 &\mid\operatorname{Branch}(\operatorname{Obs}(r,c),P_0,P_1).
\end{aligned}
\]

Expressions admit XOR and conservative names. Programs are finite; there is no implicit unbounded loop. Branching on a basis of source observations can express every function on a fixed finite model family, although the resulting program can be exponentially large. The efficient exact formulas below concern affine observations, tuples and translations. The general decision-tree characterization does not promise an efficient optimizer for arbitrary branching programs.

For example, `{"return":[{"terms":[0,2],"constant":0}]}` asks for the sum of original source coordinates zero and two. It is an activity supplied **after** synthesis. `run_program` evaluates finite programs and returns answers, the final source state, inspected addresses, toggled addresses and resource counts. Its `resources` field accounts for the semantic experiment. Its final-state readback is an additional diagnostic pass, charged in `diagnostic_resources`; `combined_value_resources` sums those two value-access/output accounts. The final source and display values are therefore never presented as free reconstruction. Diagnostic serialization size is also reported separately. Neither the counters nor the straightforward compilation assert a globally optimal procedure after cancellation or reuse across instructions.

### 2.3 Normalization

Gaussian elimination constructs \(x_0\) and a matrix \(N\) whose columns form a basis of \(\ker A\). It chooses the nonpivot original coordinates as \(z\), so the map \(L\) selecting those coordinates satisfies

\[
LN=I_d,\quad Lx_0=0,\quad AN=0,\quad Ax_0=b.
\]

Thus \(x=x_0+Nz\) is a bijection from \(\mathbb F_2^d\) to \(X\). An original observation becomes

\[
rx+c=(rN)z+(rx_0+c),
\]

and a legal original translation becomes \(\delta=Lv\), with \(N\delta=v\). Observations differing only by consequences of the source equations are normalized correctly, including their affine constants. In particular, a structural quantity forced constant by \(Ax=b\) does not receive an informative display cell.

## 3. One construction policy

The policy is fixed before any activity is selected:

1. Emit the free-coordinate drawing, \(B_0=I_d\).
2. For each supplied structural map \(H\), compute \(M=HN\).
3. Scan the rows of \(M\) in source order. Retain a row exactly when it increases the span of previously retained rows. Do not replace a retained row by its elimination residual; its original source meaning is retained.
4. Scan the free-coordinate rows \(e_1^T,\ldots,e_d^T\). Append a row exactly when it increases the span. The resulting \(d\times d\) matrix is \(B_H\).
5. Invert \(B_H\). Record every stored observation as an original-source affine form, and every one-cell toggle as an original-source translation.
6. Apply one renderer to every certificate: labeled bit badges, dots recording source-coordinate coefficients, and dots recording which original coordinates a one-cell toggle changes. Coordinates, labels and geometry depend on the presentation, not on the live instance.

The policy contributes rank splitting, coordinate completion, order-based tie breaking, and this incidence layout. The device contributes addressed bit access and single-cell toggles. No graph, polynomial or simplicial dispatch occurs in the synthesizer or renderer. Source adapters compute mathematical incidence or finite-difference matrices; they do not choose drawings or activities.

The output may have equivalent entries. A zero-dimensional or one-dimensional F2 model has only one invertible basis up to cell permutation. More generally, if the selected maps yield only permutations of the free-coordinate basis, the procedure reports no strict access trade-off among its proposals. It does not infer that every possible encoding would tie. The main examples below have distinct bases and explicit witnesses in both directions.

### Theorem 1: total construction and derived invariant-preserving edits

For every nonempty presentation, the policy terminates and every emitted \(B\) is invertible. Let \(r=\operatorname{rank}(HN)\). In a split drawing the first \(r\) bits determine all of \(Hx\). The remaining \(d-r\) unit controls decode to a basis of

\[
\{v:Av=0,\ Hv=0\}.
\]

**Proof.** Coordinate rows span \((\mathbb F_2^d)^*\), so the retained independent rows can always be completed to a basis. Every row of \(HN\) is a linear combination of the first \(r\) rows, hence their values determine \(HNz\); adding \(Hx_0\) gives \(Hx\). A unit toggle in a completion position \(i>r\) changes \(z\) by \(B^{-1}e_i\). The first \(r\) coordinates remain zero on this displacement, so \(HNB^{-1}e_i=0\). These \(d-r\) displacements are independent. Rank–nullity makes them a basis of \(\ker(HN)\); the injective map \(N\) gives the stated original-source basis. All displacements also satisfy \(Av=0\). ∎

This is a splitting of the linear map into its image information and its kernel directions. The procedure derives both an observation and a manipulation from a stored coordinate. They must not be confused: a stored coordinate can be the value of one original variable, while changing it with other displayed values fixed changes several original variables.

An optional generated brief can require any collection of structural outputs to be preserved. For a generated direction \(v\), the condition is the explicit equality \(H_jv=0\) on those outputs. The certificate lists this condition's result. It does not infer that preservation is desirable.

## 4. Device and complete resource account

### 4.1 What an inspection and a toggle mean

The active drawing has \(d\) live bit cells. `Inspect i` returns the value of one addressed cell. `Toggle i` complements that cell without returning its old value. Display-cell addresses require at most \(\max(1,\lceil\log_2(d+1)\rceil)\) bits. The word-RAM controller's actual word width must also address the source, static tables, program and allocated workspace: take \(w\ge\max(1,\lceil\log_2(L+1)\rceil)\), where \(L\) bounds the number of addressed records. It has ordinary Boolean operations and explicit output. Index calculation, route lookup, control and output are separately charged. On a bit-operation device, processing an address word incurs its bit cost; a small live dimension does not make a large static table freely addressable.

The live instance is stored only in the active drawing. There is no free retained copy of \(x\), no answer cache, and no instance-dependent label, geometry or program. The original instance is available to the builder, then excluded from the reader's access. The lower bounds concern uniform procedures correct for every legal instance, not a person who memorized the answer while entering one example.

The static SVGs expose values for review. Their theoretical inspection count is a specified access model, not a claim that a human cannot perceive multiple printed marks at once. The offline trial shutters the values during a reading exercise and separates preview/verification from a fresh trial.

Each complete primitive source edit has a commit boundary. With an invertible display every intermediate bit pattern still decodes to some legal \(Ax=b\) state. An additional activity-specific invariant such as \(Hx\) is guaranteed before and after its complete source edit; the device does not promise that every intermediate physical write preserves it. If that invariant must hold at every semantic state, add its fixed value to the source equations and resynthesize. Redundant caches require transactional consistency at commit boundaries, as explained in Section 10.

### 4.2 Resource vector

Use the vector

\[
(P,K,S,C,R,W,F,A_{\rm addr},O),
\]

where \(P\) is presentation compilation and drawing construction, \(K\) static storage, \(S\) live storage, \(C\) activity compilation, \(R\) inspections, \(W\) cell toggles, \(F\) local Boolean work, \(A_{\rm addr}\) address/control work, and \(O\) explicit output bits. Bounds on these coordinates define allowed uses before a workload is selected. No scalar weighting is implicit.

The following are conservative costs for the implemented construction. They are not lower bounds on every possible builder.

| Stage | Charged work |
|---|---|
| Normalize \(Ax=b\) | Dense elimination uses \(O(pm\min(p,m)+md)\) field operations, plus input parsing and storage. |
| Process one map with \(h\) rows | Compute \(HN\) in \(O(hmd)\); independent-row selection/completion in \(O((h+d)d^2)\); invert in \(O(d^3)\); derive original-source unit translations in \(O(md^2)\). |
| Compare the whole portfolio | With \(V=1+\#\{H_j\}\) views and \(H=\sum_jh_j\) map rows, the implementation compares every ordered pair. Transfer construction, witness searches and preservation checks add \(O(V^2(d^3+md^2+pmd+Hm+1))\) scalar work, plus explicit label/output processing. The \(+1\) accounts for per-pair work even in dimension zero. |
| Common static data | Source equations/maps, labels, \(x_0\), free-index list, and \(N\), including \(md\) bits for dense \(N\). |
| Per-view matrix certificates | \(2d^2+2md\) bits for \(B,B^{-1}\), original-source observation coefficients, and original-source unit translations; offsets, labels, routes and layout records are additional. This is exactly the scope of the executable's `dense_matrix_metadata_bits` field. |
| Portfolio comparison certificates | \(O(V^2d^2)\) transfer-mask bits, \(O(V^2m)\) source witness bits, and preservation/output-label lists of up to \(O(V^2H)\) entries. Literal label bytes and serialization are additional; this storage is not included in the per-view matrix field. |
| Source validation and loading | Inspect the \(m\) supplied source bits, check every equation, extract the \(d\) free coordinates, evaluate \(Bz\), write \(d\) cells, then discard temporary instance data. |
| Evaluate \(Bz\) | A direct parity circuit uses \(\sum_i(\operatorname{wt}(b_i)-1)\) XORs; every basis row is nonzero. This bound may exceed a circuit reusing partial sums. |
| Draw | Emit \(O(md+d)\) incidence positions and value marks, plus label/coordinate text. Large source labels and output files are not free. |
| Compile arbitrary original observation | For a flattened source mask, \(O(md+d^2+m+d)\) bit work computes \(rN\), \(rNB^{-1}\), the constant and address list. Parsing/expanding a source expression additionally costs its expanded length. |
| Execute a compiled scalar observation | \(R\) inspections and address visits; at most \(R\) XORs for a constant-initialized accumulator; one output bit. A stored source-row descriptor already has a one-address route paid for in construction. |
| Compile arbitrary original translation | Check \(Av=0\), extract \(Lv\), compute \(BLv\), and list its support: \(O(pm+d^2+m+d)\) bit work. |
| Execute a compiled translation | Exactly \(W\) cell toggles and address visits; no inspections with the declared toggle primitive. |
| Produce a tuple | Inspect the union of its routes once; charge arithmetic for all returned expressions and all output bits. |
| CLI final-state diagnostics | A separate fresh pass inspects all \(d\) final display bits, decodes with \(B^{-1}\) and \(N\), and emits \(m+d\) source/display value bits. Its simple constant-initialized parity circuits use \(\sum_i\operatorname{wt}((B^{-1})_i)+\sum_j\operatorname{wt}(N_j)\) XORs. Trace/value-payload serialization bytes are reported separately from semantic output bits. |

If the device offers assignment but not toggle, a state-unknown changed bit must also be read, or an equivalent old-value cache must be accounted for. If raw \(x\) is retained and kept current alongside the drawing, an edit also requires \(\operatorname{wt}(v)\) raw-coordinate writes. That is a different storage configuration.

A one-inspection advantage below is an exact advantage in \(R\), within an allowance that already pays the stated compilation. It is not a claim that an arbitrary one-off coefficient vector can be parsed, compiled and answered in constant total time. For generated parameterized activities, the producer can supply the address route as part of the brief; its construction and static size are charged once.

The executable field `compile_bit_operations_bound` concerns flattened-coefficient route compilation. Parsing JSON, expanding conservative definitions, and serializing reports additionally cost their processed/output lengths. The result's `resource_scope` states this boundary. A diagnostic pass deliberately rereads the final display; it is a concrete verification procedure, not a lower bound on optimal reuse of values already learned by the experiment.

## 5. Exact structural comparison

### Theorem 2: affine observations and translations

For a fresh reader on an invertible display \(B\),

\[
R_B(q)=\operatorname{wt}(qB^{-1}),
\]

\[
R_B(Q)=\bigl|\{i:(QB^{-1})_{\bullet i}\ne0\}\bigr|,
\]

\[
W_B(\delta)=\operatorname{wt}(B\delta).
\]

The first two equalities concern an explicit scalar or vector result. Returning an unevaluated expression or a pointer is not that result.

**Observation upper bound.** Write \(a=qB^{-1}\). Inspect exactly the coordinates in its support and XOR their values with the constant. For a tuple, inspect the union of all supports and reuse each inspected value.

**Observation lower bound.** Because \(B\) is invertible, every \(y\in\mathbb F_2^d\) is legal. Fix an execution path. If a relevant coordinate \(i\) is not inspected, the two initial states \(y\) and \(y+e_i\) produce the same inspected values, hence the same adaptive choices and return. Their required scalar or vector results differ. This is a contradiction. The argument also permits known toggles during the reading procedure: identical transcripts cause identical toggles, leaving the uninspected difference undetected. Thus every terminating path must inspect the full relevant support.

**Translation upper and lower bounds.** The final display is \(y+B\delta\). Every differing bit must be toggled an odd number of times. Toggling its support once is sufficient and uses no inspections. No state-dependent strategy can avoid a required changed cell. ∎

Full reconstruction of the original \(x\) needs exactly \(d\) inspections in every invertible view, since \(NB^{-1}\) has no zero column. It returns \(m\) bits and can require different arithmetic. Equal reconstruction ability therefore does not imply equal costs for other source experiments.

### 5.1 Budget families, with source identities retained

For scalar observations and translations define

\[
\mathcal Q_B(k)=\{(q,c):\operatorname{wt}(qB^{-1})\le k\},
\qquad
\mathcal U_B(w)=\{\delta:\operatorname{wt}(B\delta)\le w\}.
\]

Compile these back to original-source expressions using \(L\) and \(N\). These are families of possible uses, not counts of chosen uses. Source-level comparisons ask inclusion of such families or pointwise comparison of their costs, with construction/storage/compilation allowances retained.

Every invertible \(d\)-bit drawing has exactly \(\sum_{j=0}^k\binom dj\) linear parts of scalar observations readable in at most \(k\) inspections. It has the same count of translations costing at most \(k\) toggles. This follows from the bijections \(q\mapsto qB^{-1}\) and \(\delta\mapsto B\delta\). **A histogram cannot distinguish these drawings.** Which source observation or change occupies each cost class is essential. Affine constants simply double the scalar-query count.

### Theorem 3: incomparable bases and automatically extracted witnesses

If \(R_B(q)\le R_C(q)\) for every \(q\), then \(B\) and \(C\) differ only by a permutation of their rows. The same conclusion follows from \(W_B(\delta)\le W_C(\delta)\) for every \(\delta\).

**Proof for observations.** Every nonzero row of \(C\) is a one-inspection observation in \(C\). It must be a row of \(B\), because the nonzero one-inspection observations in \(B\) are precisely its rows. Both have \(d\) independent rows, so their row sets agree.

**Proof for translations.** Apply the assumed inequality to \(\delta=C^{-1}e_i\). Every column of \(BC^{-1}\) has weight one. Invertibility forces those columns to be distinct coordinate vectors, making \(BC^{-1}\) a permutation matrix. ∎

Consequently, distinct bases modulo cell permutation have strict source-level witnesses in both directions, for both observations and translations. The producer extracts a row absent from the other basis and an inverse-column translation costing more than one there. This is algebraic witness extraction, not a search through drawings or a supplied task menu. It also explains why the result is a portfolio without an arbitrary preference score.

### Theorem 4: transfer with proved, sharp primitive overhead

To run a procedure designed for \(C\) on \(B\), put \(T=CB^{-1}\). A read of \(C\)-cell \(i\) becomes the parity of the \(B\)-cells selected by row \(i\) of \(T\). A toggle of \(C\)-cell \(i\) becomes toggles selected by column \(i\) of \(T^{-1}\). Thus

\[
R_{\mathrm{sim}}\le\rho(T)R_C,
\qquad W_{\mathrm{sim}}\le\kappa(T^{-1})W_C,
\]

where \(\rho\) is maximum row weight and \(\kappa\) maximum column weight. The same original-source state is encoded after each simulated primitive, so branching and intermediate commit boundaries are preserved. For dimension zero the factors are zero and no accesses are needed.

For \(d>0\), these factors are sharp across primitive source experiments:

\[
\sup_{q\ne0}\frac{R_B(q)}{R_C(q)}=\rho(T),
\qquad
\sup_{\delta\ne0}\frac{W_B(\delta)}{W_C(\delta)}=\kappa(T^{-1}).
\]

Indeed, \(qB^{-1}=(qC^{-1})T\), and the support of a sum of rows is no larger than the sum of their supports. A maximum-weight row, selected by a unit vector, attains the ratio. The translation proof is the column version. Support-route storage is at most \(O(d^2)\) address words, with preprocessing and address/control work charged. The multiplied bound need not be optimal for a composite that reuses observations or cancels writes.

### 5.2 Prior answers and arbitrary terminal experiments

If a reader already knows \(Gz=g\), the correct fresh-inspection cost is

\[
R_B(q\mid G)=\min\{|J|:q\in\operatorname{row}(G)+\operatorname{span}\{b_j:j\in J\}\}.
\]

For a tuple replace membership of \(q\) by inclusion of the row space of \(Q\). To prove the lower bound, two states differing in \(\ker G\cap\ker B_J\) have identical known and inspected values. The required observation must annihilate that intersection. The displayed row-span condition is exactly that requirement. Conversely, the row-span expression computes the answer from known and newly inspected values. A known translation updates the known value to \(g+G\delta\).

It is therefore incorrect to sum fresh-query optima as a lower bound for an entire history. The executable reports the costs of its concrete procedure; its instructions currently do not optimize reuse across branches or successive operations.

There is also an exact structural characterization for any terminal source experiment

\[
E:\mathbb F_2^d\to O\times\mathbb F_2^d.
\]

It is realizable with at most \(r\) inspections and \(w\) toggles exactly when a binary decision tree exists such that:

- Every internal node tests one form \(b_i z\).
- Every leaf \(L\) has a fixed output \(o_L\) and a fixed displacement \(\delta_L\).
- On the states reaching that leaf, \(E(z)=(o_L,z+\delta_L)\).
- Every leaf has depth at most \(r\) and \(\operatorname{wt}(B\delta_L)\le w\).

**Proof.** Along a concrete procedure's path, track the parity mask of prior toggles. A current-cell inspection is a test of the initial cell followed by a known XOR, so replace it with an initial-cell test and exchange branches if necessary. The terminal output and net displacement are fixed at a leaf. Its actual toggles are at least the net displacement's weight. Conversely, execute the tree's inspections without writing, then apply the leaf displacement. ∎

For a combined access bound use depth plus displacement weight at each leaf. This characterization permits all finite branching experiments; obtaining a minimum tree can require exponential work and program storage. For external intermediate observations, apply the normal form between commit boundaries, or use the operational simulation theorem. Two cancelling shifts cost zero under terminal semantics and can cost twice their individual write count when both intermediate states must be exposed. These are different experiments.

## 6. Design brief A: graph edge chains

### 6.1 Input, generated drawing and instance

Use the cycle \(C_6\), with consecutive edges \(e_1=12,e_2=23,\ldots,e_5=56,e_6=61\), arbitrary edge-chain coefficients, and vertex boundary \(\partial\). The source instance is

\[
x=(1,0,1,1,0,0).
\]

The input gives the graph incidence, not a request to inspect boundaries or preserve cycles. The uniform policy emits:

| Drawing | Stored values on the instance | Meaning |
|---|---|---|
| Source coordinates | \((1,0,1,1,0,0)\) | \((x_1,x_2,x_3,x_4,x_5,x_6)\) |
| Boundary split | \((1,1,1,0,1\mid1)\) | \((b_1,b_2,b_3,b_4,b_5\mid a)\), where \(b_i=(\partial x)_{v_i}\), \(a=x_1\) |

The last boundary coordinate is determined by \(b_6=b_1+\cdots+b_5\). The omitted source edges are recovered by

\[
x_6=b_1+a,\quad x_j=a+\sum_{i=2}^j b_i\quad(2\le j\le5).
\]

Generated depictions: `figures/cycle6/atoms.svg` and `figures/cycle6/split-0.svg`. The paired incidence panels distinguish the observation stored at each cell from the original-source change induced by toggling it. `figures/cycle6/trial.html` lets the designer inspect or toggle these cells.

![Generated cycle boundary split: stored observations and source changes induced by each toggle.](figures/cycle6/split-0.svg)

### 6.2 Activities and witnesses

| Source activity, selected after synthesis | Source-coordinate cost | Boundary-split cost | Checked result |
|---|---:|---:|---|
| Return \((\partial x)_{v_1}\) | 2 inspections | 1 inspection | 1 |
| Return \((\partial x)_{v_1}+(\partial x)_{v_3}\) | 4 inspections | 2 inspections | 0 |
| Return \(x_5\) | 1 inspection | 5 inspections | 0 |
| Add the entire six-edge cycle | 6 toggles | 1 toggle | \(x'=(0,1,0,0,1,1)\); every boundary value preserved |
| Toggle original edge \(e_1\) | 1 toggle | 3 toggles | \(b_1,b_2,a\) change; other displayed values remain fixed |

For the two-inspection activity, the split reader inspects \(b_1=1\) and \(b_3=1\), then returns their XOR, zero. The source-coordinate reader must inspect \(x_1,x_2,x_3,x_6\). Theorem 2 makes both counts exact. At the same two-inspection budget, the split has this experiment unavailable to the source-coordinate view; the source-coordinate view has \(x_5\), unavailable to the split. These are explicit source-indexed incomparable use families.

The cycle edit is generated by the inverse column of \(a\), not supplied as an edit. Toggling \(a\) while keeping all \(b_i\) fixed toggles every source edge. All transitions are legal because the initial model has no constraints. This particular transition additionally preserves the full boundary because every vertex is incident to two toggled edges.

Both drawings use six live bits. After source loading, the source-coordinate view needs zero parity XORs to build; the split needs five, plus the same six writes. General observation compilation, routes and static incidence records are charged separately.

### 6.3 Unbounded guarantee and failure on trees

For every cycle \(C_n\), \(n\ge3\), the same order-based rule retains the first \(n-1\) boundary rows and completes with \(a=x_1\). The inverse column for \(a\) is the sum of all \(n\) edges. The cycle addition therefore costs \(n\) source-coordinate toggles versus one split toggle, while \(x_{n-1}\) costs one source-coordinate inspection versus \(n-1\) split inspections. A source toggle of \(e_1\) costs one versus three. For \(n\ge4\), the sum of the first and third boundary rows costs four versus two inspections.

To see why the rule retains these rows, a linear combination of them vanishes only if the coefficient at vertex 1 is zero, by inspecting edge \(e_n\); then consecutive edges force every other coefficient zero. Their common kernel consists of the zero chain and the all-edge chain. The row \(x_1\) is nonzero on that kernel, so it completes the basis.

On a tree, a zero-boundary chain must be zero: a leaf forces its incident edge coefficient to zero, and deleting that leaf repeats the argument. Hence the boundary map is injective. The split has no completion control and derives no nonzero boundary-preserving edit. Its boundary coordinates can still change observation costs; it simply cannot offer the cycle operation. The supplied path example makes this failure concrete.

## 7. Design brief B: Boolean polynomials

### 7.1 Structurally different input

Let the source be the four-dimensional vector space of Boolean functions written in unique multilinear form

\[
f(t_1,t_2)=a_0+a_1t_1+a_2t_2+a_{12}t_1t_2.
\]

The structural map is the finite difference

\[
\Delta f(t)=f(t+(1,1))+f(t).
\]

This is finite difference, not a claim that formal differentiation defines a derivation on a Boolean quotient ring. Direct substitution gives

\[
\Delta f=(a_1+a_2+a_{12})+a_{12}t_1+a_{12}t_2.
\]

Use \((a_0,a_1,a_2,a_{12})=(1,1,0,1)\). The same independent-row and coordinate-completion code emits

\[
(p,q,c,\ell)=(a_1+a_2+a_{12},a_{12},a_0,a_1)=(0,1,1,1).
\]

Its inverse is \(a_0=c,a_1=\ell,a_2=p+q+\ell,a_{12}=q\). The raw view displays \((1,1,0,1)\). Generated depictions and the trial are in `figures/boolean2_direction3/`.

The files label coefficient coordinates `a[1]`, `a[t1]`, `a[t2]`, and `a[t1*t2]`; these denote coefficients of the indicated monomials, not the monomials' evaluated values.

### 7.2 Derived activities

The stored value \(p\) is the constant coefficient of the original subject's \(\Delta f\). It costs one inspection in the split and three in coefficient coordinates. Conversely, reading the original coefficient \(a_2\) costs one inspection in coefficient coordinates and three in the split. Both return zero on this instance.

The inverse column of \(\ell\) is \((0,1,1,0)\). The resulting edit is

\[
f\longmapsto f+t_1+t_2.
\]

It changes two original coefficients but one split cell, and preserves every coefficient of \(\Delta f\). On the instance it changes \(1+t_1+t_1t_2\) into \(1+t_2+t_1t_2\). The inverse column of \(c\) gives addition of the constant polynomial 1, another invariant-preserving edit. Conversely, toggling original coefficient \(a_1\) costs one coefficient write and two split writes, to \(p\) and \(\ell\).

The constructor did not contain a rule for polynomial controls. It found \(\ker\Delta\) through the same inverse-column calculation used for graph incidence. The interpretation \(\ker\Delta=\operatorname{span}\{1,t_1+t_2\}\) follows by substituting the computed source directions into the supplied finite difference.

After reading the four source coefficients, the split's direct construction needs two XORs and four writes. The source-coordinate drawing needs no XORs and four writes. Its new one-inspection reading is therefore paid for by construction and changed update routes.

### 7.3 Unbounded function family

For Boolean functions in \(k\) variables and any nonzero direction \(v\), the translation \(t\mapsto t+v\) partitions the \(2^k\) arguments into pairs. On each pair, finite difference returns the same sum at both arguments. Each pair contributes one independent output value, so

\[
\operatorname{rank}\Delta_v=\dim\ker\Delta_v=2^{k-1}.
\]

Every function has a unique multilinear polynomial, proved inductively by writing it as \(g(t_1,\ldots,t_{k-1})+t_kh(t_1,\ldots,t_{k-1})\), where \(g\) is its value at \(t_k=0\) and \(h\) is the difference between its values at \(t_k=1\) and zero. Thus the same rank statement holds in the source coefficient coordinates. The policy derives a basis of \(2^{k-1}\) independent additions preserving \(\Delta_v\), without receiving that edit family. For \(v=0\), the map is zero and contributes no informative stored observation.

## 8. Design brief C: fresh simplicial chains

### 8.1 What was withheld

After the rank-split policy was specified, an independent task supplied the full simplicial 2-skeleton on vertices \(1,2,3,4,5\), its canonical boundary, and one 2-chain. Its input has only simplices encoded by labels, boundary incidence, equations and instance coefficients. It has no intended query, edit, preserved invariant or renderer. The interpretation below was made after applying the unchanged constructor. This is a held-out intended-use exercise, not a statistical generalization claim.

The triangle order and source instance are

\[
(123,124,125,134,135,145,234,235,245,345),
\quad x=(1,0,1,1,0,0,1,0,1,0).
\]

The boundary matrix has an entry one exactly when its edge index is a face of its triangle index. Thus each row has three coefficients. No equations restrict the chain.

### 8.2 Generated alternative and actual values

Greedy row selection retains boundary rows \(12,13,14,23,24,34\). Coordinate completion selects \(123,124,134,234\). The split stores

\[
(y_{12},y_{13},y_{14},y_{23},y_{24},y_{34}\mid a_{123},a_{124},a_{134},a_{234})
=(0,0,1,0,0,0\mid1,0,1,1).
\]

The source-coordinate view stores the ten coefficients above. Each uses ten live bits. Generated depictions and trial: `figures/skeleton5_dimension2/`.

![Generated simplicial boundary split: six boundary observations and four completion controls.](figures/skeleton5_dimension2/split-0.svg)

The six nonanchor coefficients are recovered by

\[
\begin{array}{lll}
x_{125}=y_{12}+a_{123}+a_{124},&
x_{135}=y_{13}+a_{123}+a_{134},&
x_{145}=y_{14}+a_{124}+a_{134},\\
x_{235}=y_{23}+a_{123}+a_{234},&
x_{245}=y_{24}+a_{124}+a_{234},&
x_{345}=y_{34}+a_{134}+a_{234}.
\end{array}
\]

The remaining coefficients equal their anchors. These formulas are produced by matrix inversion.

| Source experiment | Source-coordinate cost | Split cost | Instance outcome |
|---|---:|---:|---|
| Return boundary coefficient at edge 12 | 3 inspections | 1 inspection | \(1+0+1=0\) |
| Return \(x_{125}\) | 1 inspection | 3 inspections | \(0+1+0=1\) |
| Add \(123+125+135+235\) | 4 toggles | 1 toggle | Every boundary coefficient preserved |
| Add the original triangle 123 | 1 toggle | 4 toggles | \(y_{12},y_{13},y_{23},a_{123}\) change |

The inverse column for \(a_{123}\) derives the chain

\[
c_{1235}=e_{123}+e_{125}+e_{135}+e_{235}.
\]

Each affected edge belongs to exactly two of these four triangles, so \(\partial_2c_{1235}=0\). This is the boundary of a tetrahedron. The one-cell edit changes the source instance to

\[
x'=(0,0,0,1,1,0,1,1,1,0),
\]

while both source chains have boundary

\[
(0,0,1,1,0,0,0,0,0,1)
\]

in edge order \(12,13,14,15,23,24,25,34,35,45\). The control was derived; a tetrahedron was not supplied as an edit option.

Construction after loading uses twelve XORs for six three-term parities and ten writes. The source-coordinate alternative uses zero XORs and ten writes. The inverse and support certificates, source loading and incidence drawing are separately charged.

### 8.3 Unbounded theorem for complete skeleta

On the full 2-skeleton on \([n]\), \(n\ge4\), the same lexicographic policy stores

\[
y_{ij}=(\partial_2x)_{ij}\ (i<j<n),
\qquad a_{ijk}=x_{ijk}\ (i<j<k<n).
\]

Its inverse is

\[
x_{ijn}=y_{ij}+\sum_{\substack{k<n\\k\notin\{i,j\}}}a_{\{i,j,k\}},
\qquad x_{ijk}=a_{ijk}\quad(n\notin\{i,j,k\}).
\]

Subscripts with braces denote sorted vertex sets.

**Proof of selection and inverse.** Restrict the retained boundary rows to columns \(ijn\). The resulting matrix is the identity, so the rows are independent. For each \(i<n\), boundary row \(in\) is the sum of rows \(ij\) with \(j<n,j\ne i\): each triangle has zero boundary of its boundary. Those rows all precede \(in\), so greedy selection rejects it. The displayed inverse expresses every remaining coefficient. Coordinate rows avoiding \(n\) are independent modulo the retained boundary rows: restricting to the \(ijn\) columns first forces all boundary-row coefficients zero, and the remaining coordinate rows are independent. An anchor appearing in the expression for \(x_{ijn}\) precedes that coordinate lexicographically, so those nonanchor rows are rejected during completion. This proves the exact greedy result. ∎

It follows that

\[
\operatorname{rank}\partial_2=\binom{n-1}{2},\qquad
\dim\ker\partial_2=\binom{n-1}{3}.
\]

Returning \((\partial_2x)_{12}\) costs \(n-2\) source-coordinate inspections versus one split inspection. Returning \(x_{12n}\) costs one versus \(n-2\). Both directions therefore have unbounded inspection separation. Each completion toggle adds the four-face tetrahedral cycle

\[
e_{ijk}+e_{ijn}+e_{ikn}+e_{jkn}.
\]

The general direct construction costs \(\binom{n-1}{2}(n-3)\) XORs and \(\binom n3\) writes, after source loading.

The same proof works for top-dimensional chains of the full \(s\)-skeleton, \(s\ge1\); take \(n\ge s+2\) for nonzero completion directions and the opposing witnesses. Retain the \(s\)-element boundary indices avoiding \(n\), then the \((s+1)\)-element source indices avoiding \(n\). Opposing query costs are one versus \(n-s\); a completion edit adds the \(s+2\) facets of an \((s+1)\)-simplex. Its write costs are one versus \(s+2\), with a reverse witness from a source simplex avoiding \(n\). The boundary identity and the identity submatrix prove independence; the same inverse determines the remaining coordinates. Taking \(n=2s+2\) makes both kinds of separation unbounded.

### 8.4 Why the same region decision fails on a disk

Cone an \(m\)-gon to a new vertex numbered \(m+1\). Each perimeter edge is incident to exactly one triangle. Consequently \(\partial_2\) is injective: its perimeter coordinates already recover every triangle coefficient. In lexicographic order the perimeter rows are retained, while each spoke row is a sum of its two earlier perimeter rows. The split is a permutation of the source-coordinate view, and has no completion coordinates.

There is no nonzero boundary-preserving chain addition. Adding the whole disk changes all \(m\) triangle bits and all \(m\) perimeter boundary values. Naming that disk does not produce the one-cell boundary-preserving operation derived for a tetrahedral cycle. The precise criterion is a nonzero direction in \(\ker\partial_2\), not whether a region looks like a single part.

## 9. Constraint test: an apparent reading becomes constant

The sixth input is the four-edge cycle with equations \(\partial x=0\). Its only legal source states are \(0000\) and \(1111\): consecutive vertex equations force all four coefficients equal. The normalized dimension is one, and the free original coordinate is \(x_4\). Every boundary row restricts to the zero form, so the split contributes no map-derived observation and agrees with the free-coordinate drawing.

Each boundary query costs zero inspections because its answer is fixed. Toggling the one free coordinate adds the entire cycle and is legal. Toggling an individual original edge is rejected. This check prevents a false benefit from storing a consequence of the source equations and verifies that the implementation distinguishes unconstrained raw coordinates from independent coordinates of a constrained model family.

## 10. Conservative abbreviation and unit-cost access

### 10.1 Names with transparent expansion

Define, for example,

\[
Y_{12}:=x_{123}+x_{124}+x_{125},
\qquad C_{1235}:=e_{123}+e_{125}+e_{135}+e_{235}.
\]

The first is an existing observation; the second is an existing legal translation. Substituting these names for their expansions changes neither function nor transition. A reader still needs three source-coordinate inspections for \(Y_{12}\); an edit still needs four source-coordinate writes for \(C_{1235}\). The split retains its one-inspection and one-toggle procedures.

Every existing proposal transports through this definitional extension. This implementation also leaves its whole generated portfolio unchanged: definitions are expanded by the activity compiler, while candidate construction reads only the fixed list of structural maps. An alias is not silently reclassified as a new structural primitive. The structure fingerprint excludes definitions and the live instance. A different syntax-sensitive policy that promoted each new name into a candidate map would not have this stronger menu invariance; transport alone would still hold.

Expansion/parsing work and definition storage are charged. Reusing a named precompiled route can reduce repeated compilation work, provided the route's construction and storage are counted. It does not change the information-theoretic inspection or physical-write bounds on the unchanged device.

### 10.2 A real cached value

Append a live cell containing \(qz+c\). This is a different display with extra storage, not merely a name. Building that cell from \(B\) requires the inspections for \(qB^{-1}\), its parity computation and one write, unless its value was already computed during a charged build. A translation \(\delta\) requires an additional cache toggle exactly when \(q\delta=1\).

For the five-vertex example, append \(Y_{12}\) to the ten source-coordinate cells. Then that observation costs one inspection instead of three, but the display has eleven live bits. Adding triangle 123 now changes two stored bits instead of one. Adding the tetrahedral cycle \(C_{1235}\) changes four raw triangle cells and does not change the cache. The split still implements that cycle edit with one toggle. This specifies exactly which query advantage changes and which edit advantage survives.

For a general injective, possibly redundant display \(y=Dz\), the exact fresh costs are

\[
R_D(q)=\min\{|J|:q\in\operatorname{span}\{D_{j\bullet}:j\in J\}\},
\]

\[
R_D(Q)=\min\{|J|:\operatorname{row}(Q)\subseteq
\operatorname{span}\{D_{j\bullet}:j\in J\}\},\qquad
W_D(\delta)=\operatorname{wt}(D\delta).
\]

For the read lower bound, take any execution path and its inspected row set \(J\). If the required form is outside that span, there is a displacement annihilating every inspected row but changing the answer; both admissible code states follow that path. The row-span expression gives the matching upper bound. Write optimality follows from the required changed cells. Finding a minimum row subset can be expensive; the square invertible case has the explicit support formula.

During a multi-cell cache update, intermediate physical bits can fail the redundant equations. The model therefore requires consistency at source-edit commit boundaries and prevents concurrent reads of an incomplete update. Requiring every single physical toggle to remain a valid redundant encoding would be a different device and can prevent nonzero updates altogether.

As an exact extreme, cache every nonzero linear observation. There are \(2^d-1\) cells; every nonconstant affine scalar observation needs one inspection. Every nonzero translation changes exactly \(2^{d-1}\) cells, because half the coefficient vectors pair to one with that translation. Construction, storage and maintenance have not disappeared.

### 10.3 A stronger virtual primitive

A unit instruction that returns an arbitrary named composite without reading its constituent cells changes the inspection primitive. A unit instruction that toggles an arbitrarily long named list changes the write primitive if charged as one physical write. The old bounds do not apply to these stronger devices. If only the command name is compressed while physical writes are still charged, a named \(n\)-edge cycle command still costs \(n\) source-coordinate writes. This separates semantic abbreviation, cached access, and a changed device tariff.

## 11. Executable artifacts and independent checks

The mathematical implementation and SVG/HTML generation use Python's standard library. Node.js, when available, additionally checks the trial's JavaScript syntax and event/state behavior using a minimal DOM harness; no real-browser rendering test is claimed. The saved SVG previews were rasterized and visually inspected. `synthesis.py` does not import a graph, polynomial or topology library. `subjects.py` constructs source matrices; `render.py` consumes only certificates. The same synthesis and rendering functions process every supplied input. HTML trials support arbitrary scalar affine observations and derived one-cell edits; tuples and finite programs use the Python interface.

Main files:

- `synthesis.py`: normalization, candidate construction, source-level routes, exact individual-activity costs, transfer certificates and finite-program execution.
- `subjects.py` and `inputs/`: six task-free sources, with parameterized constructors for unbounded families.
- `verify.py`: independent truth-table, decision-tree and shortest-path checks, plus source equation and source-operation checks.
- `verify_renderer.py` and `verify_renderer.js`: SVG structure, JavaScript syntax and minimal-DOM execution checks, including hidden-value/reset behavior and indices beyond 32 bits.
- `certificates/`: generated bases, inverses, source meanings, edit directions, witness experiments and transfer factors.
- `figures/`: actual SVG depictions and self-contained HTML trials.
- `verification.json`, `source-verification.json`, and `renderer-verification.json`: recorded mathematical, source-adapter and rendering checks. JavaScript checks explicitly report a skip if Node is unavailable.

From the extracted package directory:

```bash
python3 reproduce.py
python3 synthesis.py build inputs/cycle6.json --out certificates/cycle6.json --figures figures/cycle6
python3 synthesis.py trial inputs/cycle6.json --view split-0 --query 39
python3 synthesis.py trial inputs/cycle6.json --view split-0 --query 16
python3 synthesis.py trial inputs/cycle6.json --view split-0 --shift 63
python3 synthesis.py trial inputs/skeleton5_dimension2.json --view split-0 --shift 149
```

Masks in these commands use original-source index zero as the least significant bit. Thus 39 selects cycle edges \(1,2,3,6\), 16 selects edge 5, 63 adds all six edges, and 149 adds triangles \(123,125,135,235\). Source-index lists in JSON avoid reliance on this numeric shorthand.

The independent read checker treats every legal source assignment as a row in an explicit truth table. If a requested output is constant on the surviving rows, depth is zero. Otherwise it tries each actual display bit that splits those rows and minimizes one plus the maximum child depth. It does not calculate matrix support weight as its oracle. The independent write checker performs shortest-path search in the physical single-bit-toggle graph. Decoder checking uses enumerated source states and actual observation values. These checks can detect a wrong inverse, a wrong affine constant, an illegal edit, or a mistaken cost formula; they do not merely recompute the producer's elimination steps.

Small exhaustive checks validate the executable. Theorems 1–4 and the family proofs establish the unbounded conclusions. No finite check is presented as proof for all dimensions.

The completed mathematical run checks all 168 invertible three-bit bases, with 1,344 exhaustive scalar-query optima, 10,752 exhaustive vector-query optima and 1,344 exhaustive translation optima. It also checks 10,752 translation state transitions in that exhaustive basis family, 136 finite source-program runs, affine offsets, inconsistent and zero-dimensional models, conservative names, prior answers and cache maintenance. All six actual input files are checked against independently reconstructed source semantics. The ten-coordinate simplicial example uses its complete state table, with a deterministic sample of activity masks; it is not reported as exhaustive over every ten-coordinate experiment.

The source-adapter checks additionally evaluate 37,449 finite-difference identities by direct polynomial point substitution, and compare graph and simplicial incidence with their defining relations. The rendering run checks the six actual certificates plus fixtures: 19 SVGs, 11 HTML files and 11 JavaScript event/state cases. The artifact set itself has twelve SVG depictions and six trials; the larger verification counts include temporary fixtures.

## 12. Explicit choices and guarantee boundaries

| Choice or boundary | Resolution here |
|---|---|
| Which subjects? | Finite affine F2 model families with structural linear maps, with no fixed dimension bound. Other subject classes are outside this theorem. |
| Which activities? | All affine observations, tuples and legal translations; finite branching programs are supported and have a decision-tree characterization. No polynomial-time optimality claim is made for arbitrary branching programs. |
| Which structural maps? | They are supplied as mathematical structure. Their selection is visible, and can bias the proposed cheap activities. No importance ordering is inferred. |
| Which candidates? | A free-coordinate view and one rank split per structural map. They are not claimed to exhaust nonlinear encodings, redundant encodings or all invertible bases. The exact comparison applies to any supplied invertible basis. |
| Which tie breaking? | Source order. Conservative aliases transport and leave this policy's menu unchanged. Arbitrary changes of source coordinates or order can change the portfolio. |
| Which geometry? | Generic incidence marks and addressed cells. The layout depicts the algebra and its controls; it carries no unsupported human-attention or aesthetic optimum. |
| Which resource allowance? | A vector including construction, static/live storage, compilation, inspections, writes, local work, navigation and output. A user may later choose bounds or a workload. |
| Which mutable state? | One active display. Keeping raw state, multiple views or caches incurs their storage and maintenance costs. |
| Which edit semantics? | Legal source translations and explicit commit boundaries; invariant claims are checked before and after each complete source edit. |
| Which abbreviations? | Transparent source definitions preserve meaning and access costs. Cached cells and new atomic device instructions receive their separate accounts. |
| Which proposal is preferable? | The source-indexed spectra and witnesses answer what each makes cheap. Distinct bases need not admit an overall preference before uses or resource priorities are chosen. |

These are explicit parameters and scope limits. None is an unimplemented step needed to produce the stated drawings, activities, comparisons or proofs.

## 13. Relation to the supplied engines

The four linked engines were inspected at commit `6688cc4`. They establish useful starting points, not assumptions needed for the proofs above:

- [`task_display_discovery`](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/6688cc4/tools/engines/task_display_discovery/README.md) takes a subject, selected task and resource model; its documented interfaces include supplied query/update tables and selected design task kinds.
- [`discovered_readings`](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/6688cc4/tools/engines/discovered_readings/README.md) accepts finite algebra operations and contributes quotient and action-reading languages. Its README states that geometry and edit choice remain open.
- [`formula_edits`](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/6688cc4/tools/engines/formula_edits/README.md) already derives directions and invariants without an input edit menu and proves an arbitrary-degree formula theorem. Deriving controls from coordinates alone is therefore not the missing distinction addressed here.
- [`action_views`](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/6688cc4/tools/engines/action_views/README.md) derives related readings and compares specified cache plans after composition/undo workloads and a tariff are supplied.

The added result is one construction across structurally different inputs together with exact, source-indexed potential-use families, lower bounds, sharp simulation overheads, constructive separating experiments, and a naming-versus-access test before a workload is chosen. The package is self-contained and does not modify those repository engines.

## 14. Requirement disposition

| Request | Completed result |
|---|---|
| Choose an effective source class | Section 2, arbitrary finite affine dimension with explicit equations/maps. |
| Supply reusable questions, constructions and changes | All affine observations/tuples/translations and finite branching programs, Section 2.2. |
| No input task shortlist, weights, edit menu or paired methods | Exact initial source schema and the generic rank-split implementation, Sections 2–3. |
| Alternative briefs with actual instance depictions | Sections 6–8 and generated SVG/HTML files. |
| Checkable reader/manipulation and legal transitions | Exact routes, source outcomes, preserved equations and executable traces. |
| Charge build, maintenance, evidence finding and use | Section 4's full resource vector and explicit bounds. |
| Compare before choosing a workload | Source-indexed budget families and Theorems 2–4. |
| Strict advantages or incomparability | Automatically extracted witnesses and explicit one-/two-inspection and write examples. |
| Useful unbounded guarantee | All-dimensional theorems, cycle family, Boolean finite differences and complete skeleta. |
| Structurally different and fresh inputs | Graphs, Boolean polynomials, fresh simplicial 2-chains; tree/disk/constraint controls. |
| Derived higher-level part, with a failure elsewhere | Cycle/tetrahedral/invariant-polynomial additions; injective boundary and constant-map failures. |
| Conservative abbreviation test | Section 10, executable aliases, cached-cell costs and changed-device distinction. |
| More than bounded enumeration or hand routing | Polynomial rank construction, structural proofs and exact transfer theorem. |
| Independent checks | Truth-table decision trees, physical toggle-graph search and direct source semantics. |
| Explicit unresolved choices | Section 12 states the designer parameters and limits without leaving the declared construction incomplete. |
