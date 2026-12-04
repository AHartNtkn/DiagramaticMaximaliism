# Q156 resolved · Derive inspection rules when redraws change the marks

## Result

A repeatable reader need not identify persistent marks. It can recover a native fact by measuring a relation preserved by the rendering laws, sometimes after a controlled change to the native source.

This document gives an effective, sound and complete construction for an unbounded class: finite multisets of positive rational quantities, rendered as unlabelled coloured intervals with arbitrary permutation, subdivision and same-colour fusion, with finitely specified rational source controls. The input supplies local emission and control recipes. The construction derives the measurements, a finite sequence of experiments, a decoder, and a checkable certificate. If the requested linear reading is impossible, it constructs two native sources that remain indistinguishable under every permitted experiment, including adaptive experiments and complete inspection of each drawing.

The two requested controls are resolved separately with their exact stated laws. An independently specified graph task derives an inspection of local degrees from the native binary cycle space. In both the lamp and graph examples, the requested answer is recoverable although complete source-to-mark correspondence is impossible.

The accompanying executable files are `q156_core.py`, `q156_demo.py`, and `q156-mass-spec.json`. The illustration is `Q156-output/Q156-figure.png`; raw, unlabelled SVG drawings, a fresh native input, an algebraic certificate and measured results are in `Q156-output/`. All mathematical claims below have proofs here; implementation claims have runnable checks in the bundle.

## 1. What is supplied, and what must be derived

The starting contract has six parts.

1. **Native sources and task.** Specify the native state set \(S\), including which differences are genuine source differences, and the requested function \(q:S\to Y\). Original pieces of equal total length remain different native sources when their original counts differ.
2. **Rendering process.** Specify which drawings may result from each source, including all permitted choices of layout, splitting, joining, routing, scale and decoration. The laws must generate every drawing claimed to be covered, or separately imply the same measurement equations.
3. **Physical access.** Specify what a reader can discover and measure on the current drawing, at what resolution and cost. No list of current sites or correspondence between drawings is assumed.
4. **Native controls.** Specify which commands change the source, which native names they act on, and their physical costs. A command targeting a native item differs from a command targeting a visible mark.
5. **Repeated-experiment access.** State whether the initial source can be restored or copied. This matters when several different control sequences must begin at the same initial state.
6. **Semantic conventions.** The designer supplies the intended meanings of native names, colour categories, the unit of length and junction marks. These promises can be tested against supplied specifications; their intended meaning cannot be recovered from a symmetry that preserves every physical experiment.

The analyst derives the task-dependent aggregate, the experiments that make it sufficient, the current-drawing search procedure, the decoder and its validity conditions. A per-drawing dictionary from visible intervals to source items is neither input nor output.

### Observation and ambiguity

A protocol chooses observations and source controls from its previous observations. Correctness means that it gives the requested answer for every allowed native source and every allowed sequence of rendering choices. Rendering choices are not assigned a favourable probability distribution.

For a transcript \(t\), let \(K(t)\) be the native sources and interpretation choices that can produce exactly that transcript under the stated laws. The exact answers still possible are

\[
Q(t)=\{q(s):s\in K(t)\}.
\]

This equation specifies what an ambiguity means; enumerating \(K(t)\) is not our main construction. The algebraic and graphical results below compute it, or the relevant part of it, without enumerating sources and layouts.

For nondeterministic renderers, two sources having **one common drawing** is enough to refute a guaranteed passive reader. Their sets of possible drawings need not be equal. Nor is “has a common drawing” generally a transitive relation. The proofs below do not silently replace it by an equivalence relation.

## 2. An unbounded class with a complete construction

### 2.1 Native quantities and finite recipes

Fix \(n\) named native kinds and \(p\) physically distinguishable pigments. A native source is a finite multiset of pairs

\[
(i,\ell),\qquad i\in\{1,\ldots,n\},\quad \ell\in\mathbb Q_{>0}.
\]

Let

\[
x_i=\sum_{(i,\ell)\text{ in the native multiset}}\ell.
\]

Every \(x\in\mathbb Q_{\ge0}^n\) is realizable. The vector \(x\) forgets original piece counts; it is a derived quotient, **not** a bijective recoding of native sources.

For each native kind \(i\), the input gives a finite emission recipe \(E_i\). Its entries \((c,a)\), with \(a>0\) rational, mean: emit a pigment-\(c\) interval of length \(a\ell\) from a native pair \((i,\ell)\). Empty recipes are allowed. Multiple entries of the same pigment are allowed. The process then permits:

- arbitrary permutation of emitted intervals;
- subdivision into positive rational lengths of the same pigment;
- fusion of adjacent intervals of the same pigment;
- arbitrary placement consistent with complete visibility and calibrated length measurement.

Original identities are not printed. A final interval can result from several native items; one native item can result in several final intervals. Every visible seam has the same physical status.

For each native command \(a\), give another finite recipe: one unit of input kind \(i\) produces specified nonnegative rational quantities of output kinds. Summing those recipe entries derives a matrix \(T_a\) satisfying

\[
x\longmapsto T_a x.
\]

The native recipe can split or duplicate quantities; its actual implementation cost must be charged. The desired reading in the theorem is \(q x\), where the task supplies a rational row \(q\).

This class grows in the number of native kinds, quantities, items, control steps and visible intervals. There is no bound on drawing size and no fixed set of inspection locations.

### 2.2 Physical measurement interface

The reader can discover the current finite row or collection of visible intervals, classify each pigment, and measure each interval's calibrated length. In a vector medium these are operations on visible geometric primitives; their coordinates are measurements, not source identifiers. On a printed strip they require a ruler or another calibrated device. Exact arithmetic applies to rational measurements at the declared precision.

Discovery and measurement are distinct costs. If the scanner must sweep a raster with \(A_D\) pixels, include that sweep. If a declared physical scan returns each visible interval once, charge the scan and the returned intervals. A scalar named “total length” does not cost one local inspection merely because the final formula uses one scalar.

For a finite raster with unknown subpixel endpoints, arbitrary exact lengths are outside this contract. Quantized native lengths, an exact vector medium, or a stated error model are additional possible contracts.

## 3. Derive the measurement from redraw laws

### 3.1 Subdivision determines the allowable local weights

Suppose a repeatable additive readback assigns weight \(f_c(\ell)\) to a visible interval of pigment \(c\) and length \(\ell\). A lawful split imposes

\[
f_c(u+v)=f_c(u)+f_c(v),\qquad u,v\in\mathbb Q_{>0}.
\]

Put \(w_c=f_c(1)\). Repeated addition gives \(f_c(m)=m w_c\). Splitting one unit into \(r\) equal intervals gives \(f_c(1/r)=w_c/r\), hence

\[
f_c(m/r)=w_c m/r.
\]

Thus every such local additive invariant is a linear combination of **total calibrated length by pigment**. No regularity hypothesis is needed on the rational domain. The statement for arbitrary real lengths would need a suitable regularity hypothesis.

One can obtain the same result from elementary candidate features. Start with the number and length of intervals of each pigment. Splitting a pigment-\(c\) interval increments its number by one and preserves its total length. The invariance equations force every interval-number coefficient to zero. They leave the length coefficients free. The task will determine which combination to use.

Permutation also removes any fixed positional weighting. A formula that gives different coefficients to “third” and “seventh” cannot be invariant under an unrestricted swap of those positions unless the corresponding difference is irrelevant on the native domain.

### 3.2 Compile the measurement's native meaning

Sum the finite emission recipes to derive

\[
B_{ci}=\sum_{(c,a)\in E_i} a.
\]

Before any source control, the derived physical measurement is

\[
y_c(D)=\sum_{\text{visible pigment-}c\text{ intervals}}\operatorname{length}
       =(Bx)_c.
\]

This identity follows first for emission recipes and then for every permitted split, fusion and permutation. It does not require knowing which current interval came from which native pair.

### 3.3 Why more detailed inspection cannot defeat the quotient

**Lemma 1 — fusion version.** In this class, the full set of possible drawings depends exactly on the pigment totals \(Bx\).

**Proof.** Every lawful drawing preserves those totals. Conversely, group emitted intervals by pigment, fuse each nonempty group to one interval, subdivide it into any desired positive rational partition of that pigment's total, and permute the resulting intervals into any desired displayed order. Therefore any interval drawing with the specified totals can be produced. Equal totals give equal drawing sets; unequal totals are separated by a calibrated length scan. ∎

This is a constructive result about the renderer. It does not assume that equivalent drawings can already be registered.

**Lemma 2 — subdivision-only version.** If fusion is unavailable, two native cases with equal pigment totals still admit a common drawing.

**Proof.** Group emitted intervals by pigment. For one pigment, view each case's ordered interval lengths as a partition of \([0,L_c]\). Subdivide both at the union of their cumulative endpoints. The resulting positive interval lengths agree exactly. Repeat for every pigment and use the same pigment order. ∎

The second lemma proves worst-case impossibility results but not equality of output languages. A one-piece source can have a seam-free rendering that a two-piece source cannot have when original seams must remain visible.

## 4. Derive the experiment and the decoder

### 4.1 Finite closure of all control words

For a chronological word \(w=[a_1,\ldots,a_k]\), define

\[
T_w=T_{a_k}\cdots T_{a_1}.
\]

A scan of pigment \(c\) after executing \(w\) from the initial source gives

\[
r(c,w)x,\qquad r(c,w)=e_c^\mathsf TBT_w.
\]

Compute a row basis as follows.

1. Insert an independent subset of the rows of \(B\). Record the corresponding pigment and the empty word with each row.
2. Put accepted rows in a queue.
3. For every queued row \(r(c,w)\) and every control \(a\), reduce \(r(c,w)T_a\) against the current basis.
4. If independent, insert it and record the chronological word \(a:w\).
5. Stop when the queue is empty.

The word is **prepended**, because executing \(a\) first and then \(w\) produces the row \(r(c,w)T_a\). This distinction matters for noncommuting controls and is checked in the executable.

At most \(n\) independent rows are accepted. Let \(A\) be the matrix of accepted rows and \(\mathcal O=\operatorname{row}(A)\).

**Lemma 3.** The algorithm terminates and

\[
\mathcal O=\operatorname{span}\{e_c^\mathsf TBT_w:c\text{ a pigment},\ w\text{ any finite word}\}.
\]

**Proof.** Every accepted row has the recorded word, so the computed span is a subspace of the right-hand span. When the queue is empty, the computed span includes the rows of \(B\) and is closed under right multiplication by every \(T_a\). Induction on word length gives the reverse inclusion. Linear independence bounds the number of insertions by \(n\). ∎

### 4.2 Exact success-or-impossibility theorem

**Theorem 4.** For the rational native class above, with reset or baseline-copy access, the initial task \(qx\) has a guaranteed reader if and only if

\[
q\in\mathcal O.
\]

The construction returns a finite executable reader in the positive case and a native indistinguishability pair in the negative case. Necessity holds even for adaptive readers with complete access to every current drawing.

**Positive case.** Solve

\[
q=\lambda A.
\]

For each required basis row, restore or copy the initial source, execute its recorded word, discover the resulting intervals, and acquire the indicated pigment total. The measurements form \(y=Ax\). Return \(\lambda y\). The emission and redraw identities prove that this equals \(qx\) for every permitted drawing. Experiments with the same word can reuse a single drawing. Zero decoder coefficients can be omitted.

**Negative case.** Rational linear algebra constructs \(h\) with

\[
Ah=0,\qquad qh=1.
\]

Write \(h=h^+-h^-\), with both parts coordinatewise nonnegative, and choose native sources with totals \(x^+=h^+\) and \(x^-=h^-\). Each is realized by one positive-length native item for each nonzero coordinate. If every kind must be present, add the same strictly positive vector to both.

For every word \(w\), all rows of \(BT_w\) lie in \(\mathcal O\), so

\[
BT_wx^+=BT_wx^-,\qquad qx^+-qx^-=1.
\]

By Lemma 1, both resulting native states permit exactly the same drawings. An adaptive reader receives the same drawing and every physical observation in both executions, so it makes the same next choices. Induction continues for every finite transcript. Any termination gives the same answer on two sources requiring different answers. No guaranteed reader exists. Lemma 2 supplies the same adversarial argument for the subdivision-only version by choosing a common refinement at each redraw. ∎

The negative argument does not need reset. The positive construction can need it: on a single irreversible trajectory, the source after one experiment need not permit another experiment on its initial state.

**An attainable repair for every negative instance.** Add one distinct, calibrated display channel for each native kind. Each native pair \((i,\ell)\) emits an additional length-\(\ell\) interval in channel \(i\); retain the same permitted splits, fusions and permutations within channel types. Channels can use a finite set of readable printed labels if pigment discrimination is insufficient. The derived emission matrix becomes \(B'=[B;I_n]\), so every rational linear task is recoverable from one complete channel scan, without source interventions. This repair adds actual emissions and semantic channel conventions; charge their production, space, label discrimination, discovery and length measurement. It is a realizable display change, not an assertion that unavailable observations were free.

### 4.3 Exactly what remains recoverable

In the fusion class, \(A\,\mathrm{totals}(S)\) is the maximal uniformly recoverable information about a native source. It is itself finitely measurable. Any two native sources with the same value can be kept physically indistinguishable under every permitted control. Consequently, every guaranteed native reading factors through that value. For a general task, this is a semantic factorization criterion; an executable reader also needs a computable decoder. The linear task theorem constructs its decoder effectively.

After a concrete collection of fully measured experiments with words \(w_j\) and pigment totals \(b_j\), the exact compatible total vectors in the fusion class are

\[
\mathcal P_t=\{z\in\mathbb Q_{\ge0}^n:BT_{w_j}z=b_j\text{ for every }j\}.
\]

The exact remaining answers are \(\{qz:z\in\mathcal P_t\}\). Rational linear programming can give the finite endpoints or unbounded directions of this interval of rational answers. Original piece partitions remain undetermined. In the subdivision-only class, visible seams can impose additional instance-specific bounds; §7 gives them explicitly.

### 4.4 Scope of completeness

Completeness uses realizability of every nonnegative rational vector and the proved overlap of rendering languages. It is not inferred from rank alone on an arbitrary native domain.

For a restricted native domain \(X\) and a finite measurement matrix \(M\), the exact criterion for a linear target is

\[
\ker M\cap(X-X)\subseteq\ker q.
\]

For example, the scalar \(x_1+2x_2\) identifies both bits on \(\{0,1\}^2\), although its row span does not include either coordinate row. A rank-based failure on bits is not an impossibility proof. The lamp impossibility below supplies actual Boolean witnesses.

Likewise, rational linear equations do not classify every invariant of every rewrite system. The rewrite \(2R\leftrightarrow2B\) preserves red-count parity as well as total count; a rational linear annihilator sees only the latter. The main theorem avoids that gap through Lemmas 1–2. For arbitrary renderer programs, no completeness claim is made.

## 5. A worked experiment, a changed task, and a harmless re-description

Take native kinds \(a,b,c\). Each emits one teal interval of its own length. The only nontrivial native command doubles kind \(a\). The recipes compile to

\[
B=\begin{bmatrix}1&1&1\end{bmatrix},\qquad
T_a=\operatorname{diag}(2,1,1).
\]

The closure starts with \((1,1,1)\), adds \((2,1,1)\), and then stops: multiplying the latter by \(T_a\) gives \((4,1,1)=3(2,1,1)-2(1,1,1)\). For task \(x_a\), the derived equation is

\[
(1,0,0)=(2,1,1)-(1,1,1),
\]

so the reader measures the total teal length before and after doubling \(a\), and subtracts. All three native kinds can be fused into one interval, then repartitioned differently in the two drawings. Matching fragments has no role.

The fresh executable input has native totals

\[
(x_a,x_b,x_c)=(3/2,1,11/4).
\]

The SVG reader acquires \(21/4\) before and \(27/4\) after; subtraction gives \(3/2\). It reads four visible intervals in total plus two calibration references in the supplied raw drawings.

**Change the task to \(x_b\).** The same control family cannot solve it. Native totals \((0,1,0)\) and \((0,0,1)\) give identical teal totals under every number of doublings of \(a\), but different answers. The remaining recoverable information is precisely \((x_a,x_b+x_c)\), equivalently the two independent rows of \(A\). Adding a native command that doubles \(b\) is an attainable repair; the closure then has rank three and the same subtraction construction recovers \(x_b\).

**Harmless re-description.** Rename and reorder native kinds, and transport the emission recipes, commands and requested kind together. The executable tests this. More formally, for a coordinate permutation \(P\), let

\[
x'=Px,\quad B'=BP^{-1},\quad T'_a=PT_aP^{-1},\quad q'=qP^{-1}.
\]

Then \(\mathcal O'=\mathcal OP^{-1}\), the same physical measurements arise, and the answer is unchanged. Changing only the name in the task while retaining the old actuator assignment changes the task; it is not this re-description.

## 6. Control one: unlabelled lamps

### 6.1 Derive the aggregate and the intervention

The native source is \(x\in\{0,1\}^n\), with independently set named switches. Each renderer chooses an independent permutation of \(n\) unlabelled lamp positions. A current lamp's visible state is an available local observation; discovering its position and reading it are charged.

Unrestricted permutation makes the drawing's guaranteed native information the number of lit lamps. To see this without assuming a supplied statistic, the multiset of observed states is invariant under permutation, and any two bit vectors with the same number of ones have identical sets of unlabelled lamp drawings. On a fixed known \(n\), this multiset is determined by

\[
C_0=\sum_i x_i.
\]

If a command toggles exactly the named set \(S\), the independently arranged next drawing gives

\[
C_S=C_0+|S|-2\sum_{i\in S}x_i.
\]

For \(S=\{1\}\), therefore,

\[
\boxed{x_1=(1+C_0-C_{\{1\}})/2.}
\]

The source law derives the relation to measure: the change in lit count. No inter-drawing lamp identity is inferred.

For the required two-switch control:

| Initial native state | Initial count | Count after toggling first | Recovered first state | Count after toggling both |
| --- | ---: | ---: | ---: | ---: |
| \((0,0)\) | 0 | 1 | 0 | 2 |
| \((0,1)\) | 1 | 2 | 0 | 1 |
| \((1,0)\) | 1 | 0 | 1 | 1 |
| \((1,1)\) | 2 | 1 | 1 | 0 |

### 6.2 Toggling both fails, and the remaining answer is exact

Toggling both gives \(C_{\{1,2\}}=2-C_0\). The native cases \((1,0)\) and \((0,1)\) both give count pair \((1,1)\). Independent permutations can give exactly the same images. Every further toggle-both operation exchanges these two native cases, and every redraw can again agree. This is indistinguishability under all allowed observations and all adaptive sequences of these commands.

The reader still recovers the initial Hamming weight, equivalently the unordered pair of states. At weight zero or two it also knows the first switch. At weight one its exact possible first states are \(\{0,1\}\). A command certified to toggle the first native switch, or a persistent native label on its lamp, repairs this ambiguity.

### 6.3 Successful recovery does not imply correspondence

Start from \((0,1)\) and toggle the first switch. The second native state is \((1,1)\). Either of its two identical lit lamps may be the first switch's lamp. Two different source-to-mark assignments produce the exact same pair of images. Thus a complete interframe correspondence is impossible even though the initial first bit is recovered.

The control address is a supplied semantic promise. The experiment recovers the initial state of the switch actually toggled; it cannot establish that an unverified control label means the designer's intended “first”.

### 6.4 Charge the count acquisitions

Acquiring both exact counts by complete scans uses \(2n\) lamp-state reads, plus discovery of the current lamps, two display acquisitions and one source intervention. The two-switch illustration's counting procedure reads four lamp states.

That is the cost of **acquiring both counts**, not an optimality claim for the requested bit. With already addressable lamps and the trusted singleton-toggle promise, exact worst-case target recovery uses \(2n-1\) state reads. Concatenate the first drawing's bits with the complements of the second drawing's bits. Its length is \(2n\) and its total weight is \(n-1\) or \(n+1\). After \(2n-1\) reads, only one bit is missing, so at most one of those two weights is possible. Conversely, an adversary can give \(n-1\) zeros and \(n-1\) ones in the first \(2n-2\) reads; the remaining pair \(00\) or \(11\) is consistent with opposite answers. Both completions correspond to lawful independent permutations. This proves the matching lower bound in that access model. It does not remove localization or rendering costs.

## 7. Control two: coloured lengths and original pieces

### 7.1 Specify the order of rendering operations

Native sources are finite multisets of positive rational lengths tagged \(A\) or \(B\). For the first precise strip process, the renderer permutes the original pieces and then subdivides each original into adjoining same-colour intervals. Original and artificial seams have the same style. All original boundaries remain visible. Daughter intervals are not subsequently permuted across original boundaries.

The total length of kind \(A\) is

\[
L_A=\sum_{\text{visible }A\text{ intervals}}\ell.
\]

The subdivision equation in §3 derives this measurement. Reordering, adding seams and removing only artificial seams are harmless for this task. Replacing a source length, changing its kind, hiding length behind an overlap, or changing an uncalibrated scale can change or destroy the reading.

The primitive scan first discovers the current intervals and classifies their colours. A reader can sum each \(A\)-interval's length, or measure the total lengths of maximal \(A\)-runs. Finding those runs is itself a scan. Under an interface that returns one interval's colour and length per visit, the direct procedure makes one visit per visible interval, one length acquisition per selected interval, and one calibration acquisition. No unit cost for a whole-row total is assumed.

### 7.2 Identical depiction, different original count

The exact visible row

\[
A(1)\mid A(2)\mid B(1)
\]

is lawful for both native sources

\[
S_1=[A(3),B(1)],\qquad S_2=[A(1),A(2),B(1)].
\]

For \(S_1\), split its \(A(3)\) after length one. For \(S_2\), do not split the two \(A\)-pieces. Every physical observation of the resulting depiction agrees, but the original \(A\)-counts are one and two. Original count is not a guaranteed passive reading.

More generally, Lemma 2 shows that any two native coloured-length multisets with the same two colour totals have a common depiction. Therefore the native functions guaranteed readable from an arbitrary single depiction are exactly functions of \((L_A,L_B)\), with a computable decoder when computation is required. Repeated uncontrolled redraws do not guarantee more: the renderer can keep returning common refinements.

### 7.3 What a particular row still says about count

Let \(m_A\) be the number of visible \(A\)-intervals and \(r_A\) the number of maximal \(A\)-runs. For the process in §7.1, the exact possible original \(A\)-counts are

\[
\{r_A,r_A+1,\ldots,m_A\},
\]

or \(\{0\}\) if \(A\) is absent. Each original must occupy one contiguous group within one run, giving the bounds. Conversely, partition the runs into any number of nonempty consecutive groups between these bounds, and define each original length to be its group's total. This realizes every count claimed.

The wording “may reorder and subdivide” permits another process: repeatedly permute current fragments after subdivision. Then, for present \(A\), the exact count range is \(\{1,\ldots,m_A\}\), since one original can now have daughters in several runs. If same-colour fusion is additionally allowed, any positive original count is compatible with a positive total. These are different renderer contracts with the same total-length answer and different count information. The reader must know which contract applies.

### 7.4 Attainable repairs

**Display repair.** Print one distinct token per original piece. A split transfers that token to exactly one daughter; it does not duplicate or erase it. Count the tokens on kind-\(A\) intervals. Alternatively, visibly distinguish original boundaries from subdivision seams, or provide a controlled “render without artificial subdivision” command. Charge the added marks, their discovery and their inspection. A token need not be a unique item name: one nonduplicated token per original is enough for counting.

**Intervention repair.** Allow \(T_\delta\) to lengthen every original native \(A\)-piece by known \(\delta>0\), exactly once, while preserving native original identities and leaving \(B\) unchanged. Two independently reordered and subdivided drawings then satisfy

\[
\boxed{N_A=(L_A(T_\delta S)-L_A(S))/\delta.}
\]

This follows by summing one \(\delta\) increment for each original \(A\)-piece. It recovers count without matching any fragments. The command must target native originals, not visible fragments. In a sequential implementation, charge \(N_A\) source updates and both complete length acquisitions; a different hardware implementation needs its own measured cost.

The executable applies \(\delta=1/2\) to the two native sources above. Their original \(A\)-total is three. Their new totals are \(7/2\) and four, yielding counts one and two.

### 7.5 Three operations with different native meanings

| Operation | Change in total \(A\)-length | Change in original \(A\)-count |
| --- | ---: | ---: |
| Add an artificial seam to a displayed \(A\)-interval | 0 | 0 |
| Lengthen an existing native \(A\)-piece by one | 1 | 0 |
| Add a new native \(A\)-piece of length one | 1 | 1 |

This distinction is supplied by the native operation and rendering laws. The visual fact “there is one more segment” does not decide which operation happened.

## 8. Independent input: derive a graph reading from local degrees

### 8.1 Native task and physical law

Let the native source be a nonempty finite connected undirected graph. The requested reading is the dimension of its binary cycle space:

\[
\beta(G)=\dim_{\mathbb F_2}\ker\partial_G,
\]

where an edge column of \(\partial_G\) has a one at each endpoint; a loop has zero boundary. This definition is independent of drawing geometry.

The renderer draws vertices as identical disks and edges as wires. It may reroute wires and insert any number of degree-two disks along them. No original-vertex identifiers are printed, and inserted disks have the same style. Each actual junction is marked. A crossing away from a junction is visibly distinguished by the specified bridge/gap or nonjunction convention. The physical interface can discover every disk and inspect its local incident ports. It does not need to trace a port to the disk at the other end of the wire.

Let \(V_D\) be the current number of disks and \(P_D\) the number of local incident ports, counting both ends of a loop. These are primitive census results, not a supplied formula for \(\beta\).

### 8.2 Derive the coefficients from native operations

Seek an affine readback \(aV_D+bP_D+c\). The task definition gives three equations:

| Native construction | Physical increment | Task consequence | Equation |
| --- | --- | --- | --- |
| One isolated vertex as the initial connected graph | \((V,P)=(1,0)\) | Kernel dimension zero | \(a+c=0\) |
| Attach a new leaf by one edge | \((\Delta V,\Delta P)=(1,2)\) | New edge coefficient is zero in every cycle | \(a+2b=0\) |
| Add one edge between already connected vertices | \((0,2)\) | Kernel dimension increases by one | \(2b=1\) |

The unique solution is

\[
\boxed{\beta(G)=P_D/2-V_D+1.}
\]

Here is the task justification for the table. At a new leaf, its incidence row forces the new edge's coefficient to zero, leaving precisely the old kernel. For a new edge between existing vertices, a path already joins those vertices; the sum of its boundary columns is the new edge's boundary. Hence adding that edge column leaves the boundary rank unchanged and increases kernel dimension by one. For a loop the column is already zero and the conclusion is the same. Every finite connected graph can be constructed by attaching the edges of a spanning tree and then adding the remaining edges. Induction therefore proves the formula for the entire native family. The reader does not find a spanning tree.

A renderer subdivision adds one disk and two ports, so the derived expression changes by \(2/2-1=0\). Rerouting preserves local incidences. This proves soundness on every lawful fresh drawing.

The graphical instruction can also be expressed directly through local degrees:

\[
\beta=1+\sum_{\text{current disks }v}\bigl(\deg(v)/2-1\bigr).
\]

On the growing subfamily of graphs with maximum degree three, this reduces to

\[
\beta=1-n_0-n_1/2+n_3/2.
\]

Thus degree-two disks have zero coefficient. They still have to be discovered and classified under a local scan; zero algebraic contribution does not mean zero acquisition cost. To derive these weights directly, the root equation, three possible leaf attachments and closing a path give

\[
c+w_0=0,\quad2w_1-w_0=0,\quad w_2=0,\quad
w_3-w_2+w_1=0,\quad2(w_2-w_1)=1,
\]

whose solution is \(c=1,w_0=-1,w_1=-1/2,w_2=0,w_3=1/2\). No Euler statistic was supplied as an input sensor.

### 8.3 Fresh input and independent native check

The supplied fresh graph is \(K_4\), rendered with nine extra degree-two disks across its six edges. The SVG reader observes

\[
V_D=13,\quad P_D=30,\quad P_D/2-V_D+1=3.
\]

The native checker separately builds the binary incidence columns and computes their rank by elimination. It obtains cycle-space dimension three. A second rendering of the same native graph has \(V_D=10\) and \(P_D=24\), yielding the same result. The reader uses only visible disks and ports, never the source-to-subdivision history or SVG identifiers. The raw SVGs have no source IDs or hidden answer fields.

### 8.4 Complete correspondence remains impossible

Even when the native graph is known to be the three-vertex path \(P_3\), the five-disk path \(P_5\) can be its drawing with the original middle vertex at any of the three internal drawn disks. Subdivide the native first and second edges by the appropriate amounts. The final geometry and every visible mark can be identical in all three cases. Full correspondence is therefore not identifiable. The cycle-space dimension is zero in all three and is recovered by the local census.

If the task changes to the original vertex count, a native one-edge path subdivided once and a native two-edge path drawn without subdivision give identical depictions with different answers. Mark original vertices distinctly, preserve one token per original, or permit a no-subdivision redraw to repair that task.

### 8.5 A source change changes the necessary inspections

Remove the connected-source promise. The native identity becomes

\[
\beta=P_D/2-V_D+C,
\]

where \(C\) is the number of connected parts. The old census determines \(\beta-C\); it need not determine \(\beta\).

For example, a six-cycle and two disjoint triangles both have six degree-two disks and twelve ports. Their cycle-space dimensions are one and two. Under a sensor restricted to local disk collars, place disks at the same locations with identical local port orientations and route the wires differently outside those collars, using nonjunction crossings where needed. Every permitted local observation agrees. For simple two-regular graphs on six vertices, the remaining possibilities are exactly \(\beta=C\in\{1,2\}\).

An attainable repair is to admit wire tracing. Follow ports, construct the observed adjacency relation, compute \(C\), and use the corrected expression. If tracing was already available, this example is failure of the chosen census, not impossibility under the stronger interface. Charge the additional traces. A parity or nonnegativity check on the census does not certify connectedness.

### 8.6 Bends and spurious intersections

A bend without a new vertex mark changes no incidence. A new degree-two disk is a subdivision and changes \((V,E)\) by \((1,1)\), preserving the reading. In contrast, treating an intersection of two edge interiors as a new junction changes \((V,E)\) by \((1,2)\). If the graph was connected, the cycle-space dimension increases by one. If the edges were in different connected parts, the number of connected parts decreases by one and the cycle-space dimension need not increase. Neither case is merely a routing bend.

For a cutting-line diagram, the same discipline is required: an extra geometric intersection can be harmless only when the native task and the declared crossing convention make it harmless. If intersections denote cuts or incidence, a new intersection changes the encoded incidence. No universal rule can erase it while preserving every possible native reading.

## 9. Distinguish unavailable evidence from unidentified intention

The following ambiguities have different remedies.

| Ambiguity | What observations establish | What fixes it |
| --- | --- | --- |
| Toggle-both lamps | The unordered pair of states; not the named first bit at weight one | A native singleton-toggle command or a persistent native label |
| Strip original seams unmarked | Colour totals; count bounds depend on the rendering process | Original tokens, boundary styles, a restricted redraw, or the per-original length intervention |
| Unknown metric scale \(\sigma\) | Physical lengths \(\sigma x\); suitable same-scale ratios | A visible calibrated unit or a verified scale setting |
| Connectedness not promised to a local graph census | \(\beta-C\), not necessarily \(\beta\) | An incidence trace or a trusted connected-source construction |
| Two native naming conventions preserve every physical command and rendering | The conventions' common observable facts | A designer's semantic declaration or an experiment newly tied to the intended name |

The first four are concrete failures of the stated observational interface or its hypotheses. The last can be a symmetry of the entire experiment system. Formally, if a bijection \(\phi:S\to S\) preserves every rendering language and commutes with every named control, then \(s\) and \(\phi(s)\) have the same physical experiment histories. If the competing intended task assigns different answers to them, no observation in that system selects the intended convention. A new legend or certified native action changes the contract and breaks the symmetry; it is not a conclusion extracted from identical evidence.

Unknown scale provides a separate explicit pair: \((x,\sigma)\) and \((kx,\sigma/k)\) have identical physical lengths for every \(k>0\). Exact absolute native length cannot be read until scale is fixed. Repeating the same uncalibrated measurement does not help.

Finite calibration trials can reject a proposed law when they disagree with it. They cannot prove unrestricted future correctness: an alternative renderer can agree on every tested source and alter an untested source. The all-input claims here follow from the finite laws and the proofs, not from treating successful examples as a universal identification theorem.

## 10. Presentations and media

A harmless change of precise native presentation is an effective bijection between its semantic states that preserves the task, transports the controls, and preserves the allowed observation histories through an explicit translation. The algebraic coordinate change in §5 is one example. Reordering a graph's stored vertices or reversing arbitrary stored edge orientations also leaves its binary incidence-kernel task unchanged. Its drawing law and local degree reader need no persistent vertex numbering.

By contrast, replacing a multiset of original pieces by its vector of total lengths is a many-to-one quotient. It is valid as recovered information for a total-length task but is not a harmless source re-description for an original-count task.

The proof can transfer to another medium when the physical primitives realize the same measurable laws. A calibrated printed strip, an exact vector strip and sequential coloured durations with calibrated duration addition can implement the rational additive equations. Their acquisition, positioning and precision costs differ and must be substituted into the cost model. A medium change that loses colour, endpoint precision or junction distinctions can change what is recoverable.

## 11. Costs and comparison under the same access

### 11.1 Symbolic preparation

Let \(p\) be the number of pigments, \(s\) the number of native controls, \(n\) the native dimension, and \(L\) the total length of the finite recipe descriptions. Compilation processes those recipes and allocates the derived matrices. Maintaining an echelon basis makes each candidate-row reduction and row-times-control product use \(O(n^2)\) rational arithmetic operations. At most \(p+sn\) candidates are processed, so synthesis uses

\[
O\bigl(L+(p+sn)n^2+n^3\bigr)
\]

rational operations, including a final solve. Matrix storage is \(O(pn+sn^2+n^2)\). These are arithmetic-operation bounds, not unit-time claims for unbounded rationals. The bit lengths of recipe coefficients, products, sums and elimination results must be charged; the implementation uses exact `Fraction` arithmetic. The independent checker deliberately recomputes span tests and may use \(O((p+sn)n^3)\) rational operations.

If \(r_0=\operatorname{rank}B>0\), recorded words have length at most \(n-r_0\): each step along an accepted row's ancestry adds an independent row beyond the initial \(r_0\). The full basis plan uses at most \(n\) drawings and at most \(n(n-r_0)\) control executions, before grouping equal words or discarding unused rows. If \(B=0\), no row is accepted and only the zero linear task is recoverable.

This algorithm does not minimize the number of experiments, source work or scanning work. A less expensive sufficient subset or a different basis can exist. The bounds are attainable by the constructed plan.

### 11.2 End-to-end physical cost

For selected words \(w_j\) and resulting drawings \(D_j\), account for

\[
\begin{aligned}
C_{\rm total}=C_{\rm compile}+C_{\rm certify}+C_{\rm install}\\
&\quad+\sum_j\left(C_{\rm restore/copy}(S)+\sum_{a\text{ executed in }w_j}C_a(S_{j,a})
+C_{\rm render}(S_j,D_j)+C_{\rm discover}(D_j)+C_{\rm calibrate}(D_j)
+C_{\rm measure}(D_j)\right)+C_{\rm decode}.
\end{aligned}
\]

Omit a restore only when the actual execution does not need it. Charge the actual native state \(S_{j,a}\) at each command: duplication can increase later source work. With \(m_j\) visible intervals, the declared complete scan makes \(m_j\) classification visits and the necessary selected-pigment length measurements. Sums of rational lengths include their arithmetic cost. Unbounded subdivision makes \(m_j\) unbounded even at fixed \(n\), so there is no uniform physical-time bound in native dimension alone.

For graph census, a direct local scan reads \(V_D\) disks and \(P_D\) ports, plus localization; an array of local degree records can implement the same read with its own acquisition cost. Wire tracing, if requested, costs extra traversals and adjacency processing. The fresh graph has 13 disk reads and 30 port reads under the stated fine-grained interface. The symbolic and graphical readers can use the same census.

### 11.3 Baselines

| Method | Preparation and search | Fresh-drawing work | Conclusion under this access |
| --- | --- | --- | --- |
| Enumerate compatible native sources and layouts | Exact for a finite explicitly bounded table; the rational and unbounded-refinement classes here are not finite tables | Must acquire the same admitted observations before eliminating cases | A valid baseline, but finiteness cannot be assumed; our closure works directly on finite laws |
| Register drawings, then select sensors | Must first recover source-to-mark assignments or interframe matches, including split/fusion histories | Pays for discovery, registration and selected measurements | The lamp and path witnesses prove full registration impossible in cases where the target remains recoverable |
| Direct invariant or aggregate measurement | If the correct aggregate and its native meaning are already proved, preparation can be smaller | Same count, length or port acquisition | It ties our online procedure; our contribution here is the derivation and failure certificate, not a claimed universal speedup |
| The construction here | Derive local invariant equations, compile recipes, close control rows, solve the task, check the certificate | Execute recorded native commands and scan the resulting drawings | Complete on the stated rational class; exact controls and separate graph proof extend the examples |
| Symbolic implementation of the same laws | Derive or reuse the same algebraic identities | If receiving only physical observations, pays the same acquisition cost | It can tie the graphical method; direct access to the native source would be a different interface |

For \(n\) switches, literal source enumeration starts with \(2^n\) native assignments, and independent permutations add layout choices. Quotienting those layouts by lit count is already using the invariant derived in §6. No factorial registration lower bound is claimed: observational impossibility is the stronger and relevant obstruction in the successful example.

The existing project reference on diagram quality explicitly works from finite galleries or synchronized site descriptions in its stated synthesis results, and distinguishes finding evidence from checking it. The command-view engine starts with named command tables and derives common quotients. The selection-tracking engine takes transport permutations and sensor emissions as input and identifies their derivation from native equations as separate work. The construction here supplies a different structural input class where emission laws derive measurable totals and native controls derive experiments without mark transport. These comparisons use the linked implementations' stated interfaces, not a claim that they cannot be extended. [R1–R3]

No theorem here measures actual human attention, learning, accuracy or response time. Those would require separate empirical observations.

## 12. Reproduce the producer and check a fresh input

From the extracted bundle directory, run:

```sh
python3 q156_core.py synthesize q156-mass-spec.json --out certificate.json
python3 q156_core.py check q156-mass-spec.json certificate.json
python3 q156_core.py selftest
python3 q156_demo.py selftest
python3 q156_demo.py build --out fresh --seed 1562026
python3 q156_demo.py check fresh
```

Python 3.11 or later suffices for the exact SVG producers, readers and checks, using only the standard library. Pillow creates the optional combined PNG; the raw SVGs and all exact checks remain available without it. `q156_demo.py build` first constructs the mass plan, then selects new native quantities and independent display subdivisions. The graph task is checked from a separately defined binary incidence matrix.

The algebraic checker does not call synthesis. It recompiles native recipes, checks each recorded word's row, proves that the certified span includes the initial rows and is closed under every control, and checks either the decoder identity or the two nonnegative native witnesses. The geometric readers inspect only visible SVG geometry, colours and the visible unit reference. They do not use SVG IDs, hidden attributes or the producer's source ancestry. The fresh-input checker separately confirms that measured pigment totals agree with the source values under the compiled native recipes; merely obtaining the right target answer would not establish that the drawings followed those recipes.

The supplied SVG readers support the explicit, untransformed rectangle/line/circle syntax emitted by this producer. They are not parsers for arbitrary SVG transforms, curves, clipping or raster images. The graph producer implements the displayed separated straight-line drawings of simple graphs and their subdivisions; it does not supply arbitrary routing for the theorem's loops, parallel edges or crossing conventions. Direct zero-length loop segments and duplicate segments are rejected. The strip producer scales the drawing so every coloured interval has at least eight vector-coordinate units of width and keeps its complete calibration line on the canvas. Increasing this scale can increase display space; that cost is not hidden by the rational arithmetic model.

The included execution checks include 53 core algebra/certificate checks, together with:

- the reachable mass task, the changed impossible task and its attainable control repair;
- consistent renaming/reordering of native kinds and harmless recipe subdivision;
- noncommuting control words, including their chronological order;
- rejection of altered decoder, experiment-word and ambiguity certificates;
- 3,586 singleton-toggle target cases for bit vectors of lengths one through eight;
- all 772 connected simple graphs on fixed vertex sets of sizes one through five, comparing the derived census with binary incidence elimination;
- the toggle-both and disconnected-degree-census counterexamples;
- fresh rendered mass, lamp, strip and graph readbacks.

The tested graph counts are counts of labelled adjacency choices on each fixed vertex set, not graph isomorphism classes. These finite checks validate implementation instances. They are not substitutes for the unbounded-family proofs.

### Conditions for using the reader on another drawing

Use a compiled plan when the emission/control recipes and intended task are the same up to a verified semantic re-description, the initial source can be restored as required, and the current drawing satisfies the visibility, colour, junction and calibration contract. The local scans must actually reach every relevant current interval or disk. For the connected graph formula, retain the connectedness promise or verify it by the separately charged trace. If native operations, the task, the metric, or the rendering law change, rederive the plan or establish that the old certificate still applies.

## 13. Resolution of the requested issues

| Requested issue | Resolution |
| --- | --- |
| No supplied cross-drawing correspondence or sites | Current-drawing discovery plus aggregate/degree readback; no identities used |
| Derive the relation instead of assuming it | Subdivision equations derive length; permutation derives lamp count; native graph operations derive degree weights |
| Growing class with changing physical units | Arbitrarily many rational intervals with split/fusion, arbitrary source dimensions, and unbounded graph subdivisions |
| Repeatable fresh-input rule | Finite recorded control words, calibrated scans and verified decoder; supplied SVG producer/checker |
| Exact impossibility witnesses and attainable repairs | Null-direction native pairs, toggle-both pair, original-count strip pair and graph census pair, each with a specified repair |
| Full correspondence impossible despite answer recovery | Successful singleton-toggle experiment and known \(P_3\) drawn as \(P_5\) |
| Task/source changes versus harmless re-description | Changed mass target, original piece/vertex counts, disconnected graphs, and transported native renaming |
| Remaining information after ambiguity | Observable row-space value, exact rational transcript fibre, Hamming weight, strip count ranges and \(\beta-C\) |
| Missing evidence versus indistinguishable intention | Observation failures separated from symmetries of the complete native experiment system |
| Soundness, completeness and costs delimited | Theorem 4, native domain caveat, physical cost formula and baseline comparison |

Within the explicitly stated classes, no requested case is left as a conjecture or as an assumed registration step.

## References

- **R1.** Anthony Hart, [Judging diagram quality](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/7b980d0/docs/domain-problems/diagram-quality.md), commit `7b980d0`. In particular: derivation of visible cues, finding versus justifying evidence, physical observation costs, finite and synchronized-site synthesis.
- **R2.** [Find a shared view of two command models](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/7b980d0/tools/engines/shared_command_views/README.md), commit `7b980d0`. Input command tables, command-preserving common quotients, structural affine branch and separate preparation costs.
- **R3.** [Follow a selected object through partial observations](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/7b980d0/tools/engines/selection_tracking/README.md), commit `7b980d0`. Supplied transport/sensor laws, finite adaptive policies and explicit limits of the supplied graph model.

These references motivate and specify comparison interfaces. The new theorem, counterexamples and costs used to resolve Q156 are proved above and checked by the accompanying code.
