# Q121 resolved: derive spatial evidence from projected constraints

## 1. Result

There is a uniform discovery procedure for the following effective class. A task is specified by rational linear assembly constraints

\[
R(x,y)\quad\Longleftrightarrow\quad
\exists u\in\mathbb Q^m:\ H(y-x)+Gu\le b,
\qquad x,y\in\mathbb Q^d. \tag{1}
\]

The projected feasible set must be nonempty and full dimensional; this condition is decidable and checked. An instance is any finite list of independently chosen rational records. A subsequent question names two records and asks whether (1) holds, with evidence. Neither a drawing nor an intended spatial test is supplied.

The procedure derives affine coordinates and chooses, separately for each necessary direction, between **directed order, a point between interval endpoints, and overlap of two interval projections**. It constructs each record before the questioned pair is named. Its answer certificate cites endpoint relations in the resulting figure.

Here is the exact optimum. Let

\[
P=\{z\in\mathbb R^d:\exists u\in\mathbb R^m,\ Hz+Gu\le b\},
\]

and let \(\nu(P)\) be the number of lines spanned by the outward normals of its facets. Opposite normals count once. In the affine point-and-interval language defined below,

\[
\boxed{\text{minimum number of elementary spatial observation channels}=\nu(P).} \tag{2}
\]

The construction attains this bound. A finite certificate excludes every smaller budget across **all** constructors admitted by the language and required to work uniformly on all rational pairs. Already two independently chosen records suffice for the obstruction. The theorem is not an enumeration of bounded scenes. It follows from the mathematical constraints and the restrictions of the spatial language.

The resource conclusion has two parts. The spatial index and a symbolic index storing the same endpoint keys have identical certificate comparisons. Against a table that explicitly materializes all ordered pairs, the spatial index has linear rather than quadratic storage for a fixed task, while the table can accelerate discovery of a negative witness. No quadratic lower bound is asserted for compressed symbolic indexes.

The accompanying `Q121-replay.zip` gives the complete compiler, a separate checker, an endpoint-only reader, original inputs, derived scenes, rendered figures, and executable controls. The general proofs are in §§3–6. The replay checks implementations and concrete certificates; it is not a substitute for the unbounded-family theorem.

## 2. Exact source and drawing contracts

### 2.1 What varies, and when

Fix integers \(d\ge1,m\ge0\) and finite rational matrices in (1). Equalities are encoded by two inequalities. Quantification is over rationals. Exact elimination below also proves that rational and real feasibility agree at every rational \(z\).

An instance is

\[
X=((i,x_i):i\in I),\qquad x_i\in\mathbb Q^d,
\]

where the identifiers are distinct and the vectors need not be. There is no bound on \(|I|\), coordinate magnitudes, or rational precision. There are no joint restrictions on the records. Correctness is required for every rational pair, not merely for pairs in one observed instance.

| Stage | Permitted dependence | Work performed |
|---|---|---|
| Design | The matrices, task, language, access contract, and channel budget | Eliminate auxiliaries, prove equivalence, identify necessary directions, select observations and affine constructors |
| Loading | One record's values when evaluating its keys; all keys during the expressly permitted common reflow | Evaluate the common affine formulas, assign identifiers, build the endpoint index, optionally sort keys |
| Reading | The two queried identifiers and the fixed scene | Locate their marks, compare endpoints, return the cited evidence |

Design choices cannot depend on the subsequently loaded data. Affine key construction cannot inspect another record or a pair-answer table. The optional renderer may inspect all already constructed keys to preserve their order; it may not solve source queries or change the order. The query reader uses endpoint order and fixed interpretation metadata. It does not solve (1).

The accepted fragment includes unbounded polyhedra, cones, slabs, bounded polytopes and the whole space. Empty and lower-dimensional projections are detected explicitly; the main optimum theorem does not classify them. The replay reports these as distinct statuses, not as impossibility results about other drawing languages.

### 2.2 Capabilities supplied by the language author

An **observation channel** provides one scalar ruler and one fixed binary test. It is a unit of the instruction language, not an arbitrary rectangular region of a page. Placing several tests in the same physical row does not make them one channel.

For each record \(x\), a constructor may place finitely many identified points at rational affine functions of \(x\), and identified closed intervals with rational affine endpoints. An interval \([\ell(x),r(x)]\) must satisfy \(\ell(x)\le r(x)\) for **every** \(x\in\mathbb Q^d\). The same constructor is used for every identifier. Different roles may use different affine functions; a common projection is not assumed in advance.

A channel selects one of these elementary predicates between marks assigned to the two records:

- one point lies at or to the left of another;
- a point belongs to a closed interval;
- two closed intervals intersect;
- one closed interval is a subset of another;
- two points have equal scalar coordinates.

The predicate, argument direction and referenced mark roles are fixed at design time. Reading may stop after a failed test, but may not adaptively substitute another affine role or predicate. This is the fixed conjunction quantified over by the lower bound.

Directed separation is an endpoint-order comparison. Arbitrary disjunctions, nonlinear constructors, pair-dependent auxiliary marks and an oracle for source feasibility are not primitives. Labels identify records and roles; their contents are not executable proofs or stored answers.

The reader accepts exactly when every selected channel predicate holds. Expanding a channel predicate uses at most two endpoint comparisons. Interval overlap is not a free computation: its implementation checks both cross-endpoint inequalities.

In a page layout, different records may occupy different vertical lanes. The interval predicate concerns their **horizontal projections onto the identified scalar ruler**. It does not assert that bars at distinct vertical coordinates intersect as planar subsets. The ability to compare these projections is an explicit supplied capability.

These choices are the language author's contribution. The source task supplies the constraints. The procedure supplies the affine functions, their interpretations, the useful directions, and the choice of predicate. All optimality and impossibility statements below refer to this declared contract.

## 3. Discovery theorem and construction

### Theorem 1 — complete discovery within the declared language

For every input (1) whose projection \(P\) is nonempty and full dimensional, a terminating exact procedure computes:

1. A finite proof that its derived inequalities are equivalent to (1).
2. A common affine constructor and a scene reader correct for every finite list of rational records and every queried pair.
3. Exactly \(\nu(P)\) observation channels.
4. A verifiable necessity certificate excluding every admitted construction with fewer channels.

Thus a budget \(k\) is feasible exactly when \(k\ge\nu(P)\). The procedure returns one selected construction, not a gallery without a selection rule.

### 3.1 Eliminate the assembly variables

Consider elimination of one variable \(t\). After dividing by positive coefficients, its constraints are upper bounds \(t\le U_i(z)\), lower bounds \(L_j(z)\le t\), and constraints independent of \(t\). Replace the bounds by

\[
L_j(z)\le U_i(z)\quad\text{for every lower–upper pair}. \tag{3}
\]

Necessity is immediate. For sufficiency, if both types exist, choose any point between the largest lower bound and the smallest upper bound. If only one type exists, choose its extremal bound; if neither exists, choose zero. These choices can be rational whenever the input is rational. Repeating this operation eliminates all auxiliaries and gives finitely many inequalities in \(z\).

This is Fourier–Motzkin elimination. The standard projection and facet facts used here are stated in Kaibel's *Basic Polyhedral Theory*, Theorems 14 and 17–18 [R1]. The argument above records the reverse implication needed for evidence, rather than checking only that source solutions satisfy the projected inequalities.

The exact feasibility subroutine also supports strict inequalities. A lower–upper comparison is strict if either original bound is strict. Distinct finite bounds admit their rational midpoint. Equal finite bounds are feasible only when both are closed. An unbounded open side admits a rational point one unit beyond its extremal bound. This supplies terminating feasibility decisions and rational witnesses.

Remove constant tautologies and redundant inequalities. A row \(a\cdot z\le\beta\) is redundant exactly when the remaining rows together with \(a\cdot z>\beta\) are infeasible. Every removal preserves the feasible set. There are finitely many rows, so sequential removal terminates.

For a nonempty full-dimensional projection, the remaining system is

\[
P=\{z:a_j\cdot z\le\beta_j,\quad 1\le j\le f\}, \tag{4}
\]

with one inequality for each facet. Sections 4 and 5 prove the required facet facts directly and give certificates. The full-dimensionality check finds a rational point strictly satisfying every nonconstant projected inequality. The whole space has no retained inequalities.

### 3.2 Derive the directions and their meanings

Scale each rational normal by a positive rational to a primitive integer vector. For grouping only, choose its sign so its first nonzero entry is positive. Rows with normals on the same line form one group. An irredundant description has at most one upper bound and at most one lower bound in a group. Thus every group is exactly one of

\[
a\cdot z\le U,\qquad L\le a\cdot z,\qquad
L\le a\cdot z\le U. \tag{5}
\]

In the last case \(L<U\), since the projection is full dimensional. The compiler chooses the following normal form, in this order:

| Derived bounds | Marks constructed for every record \(x\) | Observation for \((x,y)\) |
|---|---|---|
| \(a\cdot z\le U\) | Point \(p_x=a\cdot x\); threshold \(t_x=a\cdot x+U\) | \(p_y\le t_x\) |
| \(L\le a\cdot z\) | Point \(p_x=a\cdot x\); threshold \(t_x=a\cdot x+L\) | \(t_x\le p_y\) |
| \(-r\le a\cdot z\le r\), \(r>0\) | Interval \(I_x=[a\cdot x-r/2,a\cdot x+r/2]\) | \(I_x\cap I_y\ne\varnothing\) |
| Other finite \(L<U\) | Point \(p_x=a\cdot x\); interval \(J_x=[a\cdot x+L,a\cdot x+U]\) | \(p_y\in J_x\) |

Every equivalence follows by substituting the endpoint formulas. For example,

\[
I_x\cap I_y\ne\varnothing
\iff
a\cdot x-r/2\le a\cdot y+r/2
\ \land\
a\cdot y-r/2\le a\cdot x+r/2
\iff |a\cdot(y-x)|\le r. \tag{6}
\]

The choice is substantive. A symmetric band admits the same interval role for both arguments, and intersection is symmetric in those roles. An asymmetric band uses a directed point-to-interval reading. A one-sided condition needs order. The source, through its derived bounds, determines which interpretation the procedure emits.

The optimization criterion is **minimum channel count**. The table is a deterministic secondary selection rule among constructions attaining that optimum. It is not a claim that the selected glyphs minimize every possible endpoint-storage encoding. An endpoint equal to another stored endpoint can be identified; this does not change the channel theorem.

### 3.3 Why the construction is uniform

Each generated scalar is an affine function of one record, with task-dependent coefficients fixed once. The number of records and queried identifiers do not appear in those formulas. Equations (3), (5) and (6) prove the equivalence for all rational \(x,y\). Loading more records adds instances of the same rule and cannot invalidate it.

Equivalent source constraint systems with the same projected set \(P\) and the same record coordinates yield the same normalized facet groups, bounds and selected normal forms. Their elimination traces may differ. Under an invertible rational coordinate change \(x'=Mx+c\), normal lines transform by \(a\mapsto aM^{-1}\); their number is unchanged. Appropriate sign and scale changes transport the observations. The replay also synthesizes four such changed-coordinate inputs without supplying their output maps.

This is invariance under the specified source equivalences. It is not an unrestricted theorem about every mathematical presentation or every kind of geometric inference.

## 4. Why fewer channels are impossible

The lower bound permits independently chosen affine maps on the two argument roles. Their necessary agreement is derived from correctness.

### Lemma 2 — valid affine intervals are fixed-width translates

Suppose

\[
\ell(x)=v\cdot x+\alpha,\qquad r(x)=w\cdot x+\beta
\]

and \(\ell(x)\le r(x)\) for all \(x\in\mathbb Q^d\). Then \(v=w\) and \(\alpha\le\beta\).

**Proof.** If \(w-v\ne0\), choose rational multiples of \(-(w-v)\). The difference \((w-v)\cdot x+\beta-\alpha\) becomes negative. Thus \(v=w\); substitution gives the constant inequality. ∎

The full-domain premise matters. On a bounded set of records, nonparallel affine endpoints might remain ordered. Such a design is outside this theorem's universal-domain contract.

### Lemma 3 — simultaneous translation forces a common direction

Let

\[
S=\{(x,y):y-x\in P\}.
\]

If \(p\cdot x+q\cdot y\le c\) is valid for every rational pair in \(S\), then \(p+q=0\).

**Proof.** Choose one rational feasible difference \(z_0\). Every pair \((t,t+z_0)\), for rational \(t\), belongs to \(S\). Substitution gives

\[
(p+q)\cdot t+q\cdot z_0\le c\quad\text{for every rational }t.
\]

If \(p+q\ne0\), a sufficiently large positive rational multiple of \(p+q\) contradicts this inequality. ∎

Every atomic inequality in an exact conjunctive reader is valid on \(S\). Constant atomic comparisons must be true because \(S\) is nonempty; discard them. In particular, a trivial coincidence may expand to \(0\le0\) and supplies no boundary. Every remaining comparison reduces to a proper halfspace in \(z=y-x\).

For a point-in-interval or interval-overlap test, Lemma 2 makes each interval's endpoints have equal slopes. Lemma 3 then equates the relevant argument slopes. The two resulting inequalities have opposite normals. Interval subset tests obey the same argument. Point order supplies one halfspace. Nonconstant point coincidence would impose an equality on an open set of differences and therefore cannot be necessary for a full-dimensional \(P\).

Consequently **one admitted channel can supply facet boundaries in at most one unoriented normal line**.

### Lemma 4 — every facet must be supplied

Every finite exact halfspace description of a nonempty full-dimensional polyhedron has a boundary hyperplane equal to the supporting hyperplane of each facet.

**Proof.** Discard constant tautologies. Let \(F\) be a facet. A relatively open patch of \(F\) cannot be covered by finitely many hyperplanes whose intersections with its affine span have smaller dimension. To see this without a measure assumption, choose rational local coordinates on that span: a finite product of nonzero affine polynomials is not identically zero on an open set, so there is a rational point avoiding all their zero sets.

If none of the proposed boundary hyperplanes equals the facet's hyperplane, select such a rational point in the patch. All proposed valid inequalities are strict there. Their finite conjunction then accepts a small rational displacement through the facet to the exterior of \(P\), contradicting exactness. ∎

Lemmas 2–4 imply that \(\nu(P)\) different facet-normal lines require at least \(\nu(P)\) channels. Section 3 constructs exactly that many. This proves (2).

If there are \(p\) pairs of oppositely directed facet normals and \(f\) facets, the same number is \(\nu(P)=f-p\). It is not merely the linear rank of the normals: many distinct normal lines can lie in a low-dimensional vector space.

## 5. Finite, independently checkable certificates

### 5.1 Proving equivalence and necessity

The construction certificate records the source, every auxiliary-elimination stage, the retained inequalities, a strict interior point \(v\), and for each retained inequality \(j\) a rational point \(w_j\) such that

\[
a_j\cdot w_j>\beta_j,
\qquad
a_i\cdot w_j\le\beta_i\quad(i\ne j). \tag{7}
\]

The separate checker verifies every projected stage against all lower–upper combinations, verifies both implications between the projected and retained systems, and checks the rational witnesses. It does not import the synthesis program. Redundancy implications are checked by exact infeasibility of a strict counterexample.

The witnesses prove more than that a chosen deletion was inconvenient. Let

\[
\theta_j=\frac{\beta_j-a_j\cdot v}{a_j\cdot w_j-a_j\cdot v},
\qquad
q_j=(1-\theta_j)v+\theta_jw_j.
\]

Then \(0<\theta_j<1\), \(a_j\cdot q_j=\beta_j\), and every other retained inequality is strict at \(q_j\). A small relatively open patch of that hyperplane therefore belongs to \(P\). Each retained row defines a facet. Distinct primitive normal lines, together with these witnesses and Lemmas 2–4, certify exclusion of **all** smaller admitted designs.

The checker performs a finite exact computation on a certificate independent of the number of future instances. It does not test correctness only up to a chosen rational precision or list length.

### 5.2 What an answer certificate cites

A positive certificate names the queried records and the endpoint comparison for every retained facet. A bounded channel contributes two comparisons. A negative certificate names one violated endpoint comparison, including its direction and the record/endpoint identifiers.

For source verification:

1. Validate the design certificate once.
2. Verify the loaded marks against their common affine rule, once per record.
3. Verify the cited relations in the scene.
4. Substitute the certified affine meanings and apply the proved equivalence with (1).

The positive conclusion is existential feasibility, not the numerical values of the auxiliaries. If the task additionally asks to print \(u\), perform the backward choices from §3.1 and charge their arithmetic and output length. Both the geometric and symbolic designs below have the same access to that additional procedure.

`reader.py` inspects only the scene's named scalar endpoints. It does not inspect the source matrix or evaluate the source feasibility relation. `check.py` separately establishes why those comparisons imply the source conclusion. A missing required comparison produces no positive certificate. A green answer marker is not accepted as evidence.

## 6. Work, access, and rendering

### 6.1 No uncharged observations

Write \(q=\nu(P)\), \(f\) for the number of facets, and \(n\) for the number of records. Then \(q\le f\le2q\), except the whole-space case where both are zero.

All design work is charged: elimination, intermediate inequalities, redundancy decisions, witnesses, generated affine coefficients and their validation. Denote its time by \(D_{\rm time}\) and retained task data by \(D_{\rm space}\). No polynomial bound in the original source length is promised. For multiple instances of the same task, the time cost is

\[
D_{\rm time}+\sum_{\text{instances}}\left(\text{load}+\text{render}+\sum_{\text{queries}}\left(\text{locate}+
\text{search for evidence}+\text{check evidence}+\text{output}\right)\right). \tag{8}
\]

Each output mark has a constant number of scalar fields. Dense affine evaluation uses \(O(ndq)\) rational arithmetic operations, plus source input reading. It emits \(O(nq)\) scalar fields. The exact coordinate bit lengths are included in storage; a rational number is not one infinitely informative cell. If all input rational encodings have at most \(B\) bits and fixed coefficients at most \(C\) bits, a conservative bound for an evaluated key is \(L=O(d(B+C)+\log(d+1))\) bits. Schoolbook exact arithmetic gives a conservative \(O(L^2)\) cost per comparison or arithmetic operation on these bounded intermediates. Actual code uses exact integer fractions.

After source-to-scene validation, the runtime index may discard the source record values. The supplied `*.scene.json` files do this. The separate `*.cert.json` audit artifacts deliberately retain the source vectors and design proof. Retaining everything requires \(D_{\rm space}+O(ndB+nqL+n\log(n+1))\) bits, apart from identifier text and serialization overhead. Keeping such audit data is charged on both sides. The linear-versus-quadratic comparison for a fixed task is unchanged.

An identifier-to-record index and the panel/role offsets are charged. After identifiers are resolved to record handles, direct indexed access takes a bounded number of word accesses per cited endpoint when the keys and addresses fit words. Identifier resolution is a separate, equally charged cost on both sides. Without that index or a permitted highlighting action, a reader must search the displayed labels; a scan can inspect \(O(nq)\) marks. A static drawing does not receive free random access.

An expanded positive certificate uses \(f\) endpoint comparisons. A negative certificate uses one comparison once its index is known; the supplied sequential reader can inspect up to \(f\) comparisons to find it. These are bounds for this reader and certificate schema, not lower bounds on all possible mathematical proofs.

### Theorem 5 — fair symbolic equivalence and materialized-table trade-off

Let **G** store the derived endpoints as geometric marks. Let **S** store precisely the same endpoint keys in an indexed symbolic array. Give both the same access, exact comparisons and certificate schema.

For every G reader execution, S executes the same named comparisons and emits the same endpoint certificate. Conversely, plotting S's certified keys supplies the G execution. The translations preserve input access and rational bit lengths; G additionally pays for rendering. Thus the certificate comparison costs agree, up to explicitly charged layout and location work.

For the table comparison, let **T** retain those same keys and explicitly store one entry for every ordered record pair. Each entry stores an answer and, when negative, one violated-facet index. Positive entries may refer to the common instruction to verify all facets. Certificates and coordinate data may be reused by reference; they are not copied unnecessarily.

In a word model with sufficient word length, for \(q\ge1\), and with T storing one addressable word per pair entry:

| Design | Instance storage | Straightforward loading | Positive evidence | Negative evidence |
|---|---:|---:|---:|---:|
| G or S | \(O(nq)\) words | \(O(ndq)\) arithmetic operations; renderer costs added to G | \(f\) comparisons | At most \(f\) comparisons to find a violation; one in the certificate |
| T plus the same endpoint index | \(\Theta(n^2)+O(nq)\) words | Common loading plus \(O(n^2f)\) comparisons and \(\Theta(n^2)\) entry writes | Still \(f\) comparisons for the same evidence | One table lookup and one comparison |

**Proof.** G/S equivalence follows by retaining each endpoint identifier and exact key. A T entry gives no new mathematical fact beyond its supplied reference: the verifier checks the same inequality. Under the one-word-per-entry contract, its explicit \(n^2\) entries require \(n^2\) cell writes and storage by definition. Evaluating the fixed conjunction for each pair gives the stated upper bound, not a claimed optimal lower bound for table construction. ∎

For a fixed nontrivial task, this is an \(O(n)\) versus \(\Theta(n^2)\) storage separation between these declared designs. It is **not** a lower bound for arbitrary lookup encodings: a compressed lookup program can be S. A table need not occupy \(\Theta(n^2f)\) words because witness indices and common proof instructions can be reused.

Packing entries changes the word count. A fixed-width packed table can encode one positive symbol and f negative-witness indices using \(\lceil\log_2(f+1)\rceil\) bits per pair. Its size is \(n^2\lceil\log_2(f+1)\rceil\) bits; a w-bit memory model divides the materialization-write bound by w. It need not use \(\Theta(n^2)\) word writes. For a concrete unbounded comparison, fix the task \(|y-x|\le1\) and let each independent input be an integer in \(\{0,\ldots,n^2\}\). This family has both positive and negative answers. G/S use \(O(n\log(n+1))\) bits, while even the explicitly packed table uses \(\Omega(n^2)\) bits. Both still provide the same endpoint certificates. This comparison permits packing, but not replacing the materialized table by a compressed program. The replay builds and verifies the two certificate routes at n=8, 16 and 32 and checks their actual endpoint-field and pair-entry counts.

For the whole-space task, no endpoint test is needed. The implementation retains \(O(n)\) identifier metadata to reject questions naming records that were never loaded. Its zero channel count does not mean zero identifier-storage cost.

When only the answer is requested, T can return its bit after one lookup. It need not reconstruct evidence. G/S still have the stated conjunction algorithm, but a richer symbolic algorithm can use another criterion. The spatial dimension lower bound is not thereby a query-time lower bound.

### 6.2 An unbounded family where this language is expensive

Consider the source with \(2d+1\) inequalities

\[
\exists t_1,\ldots,t_d:\quad
t_i\ge z_i,\quad t_i\ge-z_i,\quad\sum_i t_i\le1. \tag{9}
\]

It is equivalent to \(\sum_i|z_i|\le1\): any feasible \(t\) dominates the absolute values, and the absolute values themselves provide a witness when their sum is at most one.

Equivalently,

\[
\sigma\cdot z\le1\qquad(\sigma\in\{-1,1\}^d). \tag{10}
\]

Indeed the largest signed sum is \(\sum_i|z_i|\). Every inequality in (10) is a facet. At \(z=\sigma/d\) its equality holds; for a different sign vector \(\tau\), the value is \((d-2h)/d<1\), where \(h\ge1\) counts differing signs. The point

\[
w_\sigma=\frac{2\sigma}{2d-1}
\]

violates only the inequality indexed by \(\sigma\). Thus there are \(2^d\) facets and \(2^{d-1}\) unoriented normal lines, for every \(d\ge1\).

The compiler needs, and derives, exactly \(2^{d-1}\) channels. A smaller channel budget is impossible in this language. This is an analytic all-dimension result, with finite rational witnesses, not an inference from the replay at dimensions 1–4.

The source itself admits a short arithmetic feasibility test and the witness \(t_i=|z_i|\). Therefore the exponential channel bound is a limitation of the affine conjunctive display language. It does not show that every symbolic proof, every spatial language, or every reader needs exponentially many steps. If the common proof language allows the absolute-value proof, both G and S may use it; the expanded-facet certificate-length comparison then no longer applies. The channel construction lower bound remains valid.

### 6.3 Finite rendering without a false precision claim

Exact affine keys are the semantic scene. For a finite display, collect the distinct keys on a channel,

\[
v_0<v_1<\cdots<v_{h-1},
\]

and replace every key equal to \(v_j\) by rank \(j\). Equal keys must receive the same rank. One common reflow is applied to every record on that channel.

Then every strict or weak endpoint order and every equality is preserved. Hence point membership, interval intersection and interval subset are preserved. Checking adjacent sorted keys proves the order property for all pairs by transitivity. This sorting is query independent and costs \(O(nq\log(n+1))\) exact comparisons. It is explicitly permitted after the recordwise affine construction; it is not claimed to be recordwise final pixel placement.

Lengths need not survive. In particular, equal source interval lengths can become unequal pixel lengths without affecting this reader's conclusions. Color, vertical lane spacing and common translations also have no inferential role. An area proof could not use this reflow without a separate area-preservation argument.

The provided rank renderer gives distinct ranks integer center coordinates separated by at least 24 units and grows its canvas. At the native viewport size these are pixel-sized units; arbitrary thumbnail downsampling can destroy the guarantee. Its serialized endpoint geometry is checked separately. The fixed-width affine SVG is an illustration; it does not promise to preserve arbitrarily small gaps. The precise formal reader compares rank coordinates or exact keys, not uncertain human estimates from antialiased strokes. The SVG checker establishes geometric coordinates and source bindings, not a human-legibility or typography theorem.

If a channel has \(h\) distinct keys but a raster provides fewer than \(h\) distinguishable horizontal positions, some strict distinction must collapse. The all-endpoint order interface cannot be preserved. This is a capacity obstruction for that interface; it is not a claim that every task requires every pair of endpoints to be distinguishable.

For a concrete failure, let two source intervals be \([-1,1]\) and \([1+\epsilon,3+\epsilon]\). They are disjoint. Rounding their endpoints to the nearest integer, with \(0<\epsilon<1/2\), makes them appear to meet at 1. A gap essential to the negative certificate has been erased.

An unbounded rational denominator alone is not an impossibility for a fixed finite set of marks: rank reflow preserves its finite order. If final record images were required to be encoded independently into a fixed finite alphabet, two distinct rational values would receive identical encodings, and a suitable order query would distinguish their meanings. The allowed global order-preserving renderer avoids that particular premise.

Storage and raster area must be separated. There are \(O(nq)\) scalar mark records. The provided layout uses one vertical lane per record and \(O(n)\) horizontal positions per channel; its full raster can therefore occupy \(O(n^2q)\) pixels, ignoring identifier text length. A query-specific selection or viewport may reduce the simultaneously visible portion, with its access work charged equally to the symbolic design. No human-comprehension or human-search advantage is inferred.

## 7. Original inputs and withheld transfer

### 7.1 Nonnegative assembly derives directed order

Supply only

\[
\exists u,v\ge0:\quad z_1=u+v,\quad z_2=v. \tag{11}
\]

The compiler derives

\[
z_2\ge0,\qquad z_1-z_2\ge0.
\]

The two coordinates it constructs are \(x_2\) and \(x_1-x_2\), both read by directed order. The second coordinate was not a supplied spatial role. Conversely, satisfying the two orders gives the explicit assembly \(v=z_2\), \(u=z_1-z_2\).

For \(A=(0,0)\), \(B=(3,1)\), the observed directed displacements are 1 and 2, and the witness is \((u,v)=(2,1)\). Replacing B by \(C=(1,2)\) changes the second displacement to \(-1\): the second directed comparison fails, and no lawful nonnegative assembly exists. For \(E=(2,2)\), the second displacement is zero and feasibility still holds; the comparisons are weak, as the source requires.

Both inequalities are facets, so one admitted channel cannot work uniformly for this task. The result is not a lower bound for determining a stronger numerical value.

### 7.2 Fresh source derives three overlap directions

Use the same compiler and language, but give the new source

\[
\exists u,v,w\in[-1,1]:\quad z_1=u+v,\quad z_2=v+w. \tag{12}
\]

The input file has those equations and bounds only. No interval diagram, normal direction or intended visual proof is supplied.

Elimination derives

\[
|z_1|\le2,\qquad |z_2|\le2,\qquad |z_1-z_2|\le2. \tag{13}
\]

An independent proof of sufficiency is constructive. Choose

\[
v\in[-1,1]\cap[z_1-1,z_1+1]\cap[z_2-1,z_2+1].
\]

Such a point exists exactly when the largest lower endpoint is at most the smallest upper endpoint. Comparing the three lower endpoints with the three upper endpoints reduces to (13) and tautologies. Then set \(u=z_1-v\), \(w=z_2-v\). Necessity follows directly by subtracting the equations and using the bounds on \(u,v,w\).

The procedure consequently constructs intervals of radius 1 centered at

\[
x_1,\qquad x_2,\qquad x_1-x_2. \tag{14}
\]

Each queried pair must have intersecting interval projections in all three directions. The compiler's canonical ordering puts these as \(x_2,x_1-x_2,x_1\); the order of channels has no mathematical role.

For \(A=(0,0)\), \(B=(3/2,1/2)\), all three pairs overlap. One source witness is \((u,v,w)=(1,1/2,0)\). For \(C=(2,-1)\), the first two coordinate differences individually obey their bounds, but \(z_1-z_2=3\). In the derived diagonal channel, A has interval \([-1,1]\) and C has interval \([2,4]\); their separation supplies a negative certificate. Omitting that direction would accept the wrong pair.

Every one of the six inequalities in (13) is necessary. Rational witnesses and strict interior points in `bounded.cert.json` establish all six facets. There are three normal lines, so **every** admitted two-channel design fails, including choices of two directions different from those in (14).

The input requests a budget of two. The output reports that budget infeasible and supplies the deterministically selected three-channel normal form together with the lower-bound certificate. It does not silently treat a larger construction as satisfying the budget.

The two outputs `bounded.svg` and `bounded-rank.svg` preserve the same endpoint evidence while changing metric lengths. They make the distinction between a necessary order relation and an incidental visual length testable.

### 7.3 An asymmetric source changes the spatial interpretation

Supply

\[
\exists u\in[0,2],\ v\in[-1,1]:\quad z_1=u+v,\quad z_2=v. \tag{15}
\]

The compiler derives \(-1\le z_2\le1\) and \(0\le z_1-z_2\le2\). It selects overlap of symmetric intervals for the first direction and membership of a point in a directed interval for the second. Reversing the queried arguments need not preserve the second test. Thus the procedure does not merely change numerical labels in one fixed intended interpretation.

## 8. Separating controls

### 8.1 Ordered matching versus trajectories

Let the ordered lists be \(A=(a_0<a_1)\), \(B=(b_0<b_1)\), and the matching be

\[
E=\{(a_0,b_1),(a_1,b_0)\}.
\]

Place the list entries at \((0,0),(0,1)\) and \((1,0),(1,1)\). The two straight segments intersect at \((1/2,1/2)\). Their input endpoint sets are disjoint: the crossing is not an input vertex and does not imply endpoint incidence. With the declared straight-segment interpretation, it witnesses reversal of the two endpoint orders, namely a matching inversion. The matching \(\{(a_0,b_0),(a_1,b_1)\}\) has neither that inversion nor a crossing in this construction. The abstract endpoint-incidence graphs in both cases are two disjoint edges.

For continuous trajectories \(f,g:[0,1]\to\mathbb R\), the same endpoint-order pattern has a different consequence. If

\[
f(0)<g(0),\qquad f(1)>g(1),
\]

then the continuous difference \(f-g\) changes sign. The intermediate value theorem [R2] gives a time \(t\in(0,1)\) with \(f(t)=g(t)\). The warrant is the two strict endpoint comparisons **plus source continuity and a common time coordinate**. The visual crossing alone does not supply those hypotheses.

The replay uses \(f(t)=0\) and these exact rational piecewise-linear alternatives:

| Trajectory \(g\) | Vertices or formula | Meeting times with \(f\) |
|---|---|---|
| One reversal | \((0,1),(1,-1)\) | \(\{1/2\}\) |
| Three reversals | \((0,1),(1/4,-1),(3/4,1),(1,-1)\) | \(\{1/8,1/2,7/8\}\) |
| Tangency | \((0,1),(1/2,0),(1,1)\) | \(\{1/2\}\) |
| No meeting | Constant 1 | Empty |

The first two have identical endpoints and different meeting counts. The last two have identical endpoints, no endpoint reversal, and different answers about existence. The tangency is a lawful continuous input where the reversal justification fails although coincidence remains true.

If continuity is removed, the function equal to 1 before \(1/2\) and \(-1\) from \(1/2\) onward reverses endpoint order and never equals zero. A vertical line filled in at its jump would introduce points not belonging to its graph.

For the richer task of all meeting times of rational piecewise-linear trajectories, retain every breakpoint and the common time scale. Refine both breakpoint lists, subtract their affine formulas on each interval, and certify either no root, one root, or an entire zero interval. Coverage of the time domain is part of the certificate. A finite meeting count cannot be assumed when two trajectories agree on an interval. A common strictly increasing bijection of \([0,1]\) onto itself preserves simultaneous coincidence; separate reparametrizations need not. Stroke color has no role in these inferences.

The intermediate-value implication is proved from its stated continuity hypothesis; all numerical meeting claims and the discontinuous counterexample are independently checked in `check_controls.py`.

### 8.2 Partition evidence versus a numerical area equality

Let \(R=[0,2]\times[0,2]\). For rational \(0<s<2\), use

\[
\begin{aligned}
A&=[0,1]\times[0,1],&B&=[1,2]\times[0,1],\\
C_s&=[0,s]\times[1,2],&D_s&=[s,2]\times[1,2].
\end{aligned}
\]

The lower pair covers the lower band with disjoint interiors; the upper pair does the same for the upper band. An upper interior is disjoint from a lower interior. Therefore the four rectangles cover R with pairwise disjoint interiors, and boundary segments have zero area. Finite area additivity gives

\[
\operatorname{area}(R)=1+1+s+(2-s)=4.
\]

At \(s=1\), the interior vertical seams align; the two left widths and the two right widths are equal. Move only the upper seam to \(s=3/2\), moving both adjoining upper edges together. The areas become \(1,1,3/2,1/2\). Coverage and disjoint interiors survive, so the area-sum proof survives. The extra width equalities become false. Their seam alignment was incidental to the partition proof.

Now keep \(A,B,C_1\), but replace \(D_1\) by

\[
D_{\mathrm{bad}}=[1/2,3/2]\times[1,2].
\]

All four areas remain 1, so their numerical sum still equals 4. Nevertheless the overlap has area \(1/2\), and the uncovered top-right region has area \(1/2\). The union has area \(7/2\). Thus the numerical area equality remains true while the partition justification is false.

An exact partition checker collects every rectangle boundary coordinate and checks the open grid cells between successive coordinates. Each cell of R must have coverage multiplicity exactly one. Boundary membership is separately checked when exact set equality is requested. The supplied checker verifies these relations rather than inferring them from the numerical sum.

For a rendering failure, translate the top-right unit rectangle left by \(\epsilon=1/(4M)\), for a positive integer M. Its overlap and the missing right strip both have area \(\epsilon\). Rounding coordinates to the nearest multiple of \(1/M\) restores the apparent aligned partition. The raster has erased exactly the distinction the partition certificate needs. A clipped true partition also lacks a complete visible warrant even though its source area identity remains true.

These controls use no wires to distinguish relevant from irrelevant geometry. They distinguish coverage and disjointness, incidental alignment, and a numerical equality that does not certify either condition.

## 9. What is added beyond the supplied baselines

The six baseline references were inspected at the requested commits; their downloaded bytes are recorded by Git blob hashes in the source manifest.

| Baseline | Supplied decision | Decision made here |
|---|---|---|
| Finite reader-driven synthesis [B1] | Finite semantic and reader contracts; finite candidate construction search | A source-derived normal form and exact minimum valid for all rational records and all list lengths |
| Evaluation of final SVG geometry [B2] | Supplied semantic roles and geometric interpretation | Derivation of the roles and affine formulas, followed by source and rendered-coordinate checks |
| Ordered-root proof language [B3] | A fixed root-coordinate proof vocabulary | Selection between directional order, directed interval membership and symmetric overlap from projected constraints |
| Q119 replay [B4] | Finite program synthesis plus structural lattice, parity and regular-language results | A separate structural classification by facet-normal lines, with a necessity theorem for arbitrary affine constructors in the declared language |
| Separate-input point–hyperplane construction [B5] | A fixed sign-reading mechanism and factorization questions | Point/interval predicate selection and a complete channel-budget decision, without prescribing the coordinate maps |
| Implications through exposed-face membership [B6] | A fixed exposed-face interpretation and dimension problem | Elimination from independent assembly constraints and an exact optimum for a different elementary reader language |

The use of a chosen spatial language is not concealed. Affine constructors, full-domain validity, one elementary predicate per channel, and conjunctive reading are what make this discovery problem decidable with an exact structural optimum. Replacing them with arbitrary programs or arbitrary visual observations changes the question. Neither a universal human-readable diagram compiler nor a human comprehension advantage is claimed.

The question must also be held fixed. For the sign of \((x-y)^3\), the identities

\[
(x-y)^3<0\iff x<y,\quad
(x-y)^3=0\iff x=y,\quad
(x-y)^3>0\iff x>y
\]

justify one trichotomous scalar comparison, or at most two weak-order tests. This algebraic reduction is explicit; the implemented compiler accepts linear constraints and does not claim to discover every nonlinear simplification. A lower bound for recovering the cubic's numerical value would concern a stronger task and is not used here.

## 10. Replay, scope of verification, and obligation closure

Extract `Q121-replay.zip` and run:

```sh
python3 replay.py
```

The replay uses only Python's standard library. Core roles are separated:

- `make_inputs.py` produces the original mathematical specifications without display roles.
- `synthesize.py` performs exact elimination, direction discovery, predicate selection and independent-record construction.
- `check.py` verifies projection equivalence, the strict interior, every facet necessity witness, selected directions and every affine mark. It does not import `synthesize.py`.
- `reader.py` emits endpoint evidence using only the scene.
- `render.py` provides the illustrative affine view and the order-preserving integer-rank view.
- `svg_check.py` checks serialized rank-SVG geometry independently.
- `check_controls.py` verifies the matching, trajectory, rectangle and precision controls independently of the main compiler.

The default structural checker and renderer do not enumerate record pairs. `--pairs` and the replay's regression checks deliberately do, and their extra quadratic verification work is kept separate from the loading bounds. Grid checks validate examples; they do not establish the universal theorem. The finite symbolic elimination and facet certificates establish the all-rational claims.

The recorded main replay checks 10 specifications, 134 loaded ordered pairs, 3,052 rational-grid source cases, six deliberately corrupted construction certificates, and four withheld coordinate shears. The comparison replay additionally constructs the materialized-table family at 8, 16 and 32 records and verifies the same endpoint evidence on both routes. The control checker passes 29 exact checks. Four rank SVGs pass final-coordinate verification; moving one serialized endpoint by one unit is rejected. The proofs are mathematical proofs with executable exact certificate checks; this deliverable does not claim a proof-assistant formalization.

| Q121 obligation | Resolution |
|---|---|
| No candidate map, scene or decisive spatial test in the input | Matrices and assembly constraints only; §§2–3 and original JSON sources |
| Uniform construction on an unbounded family | Theorem 1, every rational record and arbitrary finite list length |
| A reason inspectable in the figure | Identified endpoint relations, source-to-scene validation, and the derivation in §§3 and 5 |
| Essential and incidental features distinguished | Rank-reflow invariance; directed/symmetric tasks; trajectory and rectangle controls |
| Renderer and precision accounted for | Exact keys, charged sorting, integer-rank renderer, final-coordinate checks, and explicit collapse examples |
| Preprocessing, search, auxiliary information and certificates charged | Equation (8), symbolic equivalence, materialized-table trade-off and explicit certificate schema |
| Same evidence available to the comparator | G/S/T cite the same endpoint relations and retain the same verification data |
| Answer-only task distinguished | §6.1; no evidence reconstruction required for an answer-table lookup |
| A complete design decision rather than bounded picture enumeration | Minimum-channel theorem and exclusion of every smaller admitted design |
| Transfer with a withheld interpretation | Bounded shared adjustments, asymmetric adjustments, and changed-coordinate replay |
| Useful negative family | The source (9) requires exactly \(2^{d-1}\) channels for every dimension |
| No unsupported empirical interpretation | Formal reader only; raster area, machine access and human comprehension kept distinct |

These discharge the request for the explicitly stated effective class. The excluded source classes and richer languages are scope boundaries, not unfinished claims within the theorem.

## References

### Mathematical source

- **[R1]** Volker Kaibel, *Basic Polyhedral Theory*, arXiv:1001.2161. Theorem 14 gives the facet requirement for exact outer descriptions; Theorems 17–18 give projection and Fourier–Motzkin elimination. [Paper](https://arxiv.org/pdf/1001.2161). The application to the declared display language and its resource contract is proved above.
- **[R2]** OpenStax, *Calculus Volume 1*, §2.4, Intermediate Value Theorem. [Text](https://openstax.org/books/calculus-volume-1/pages/2-4-continuity). Used only for the continuous-trajectory control; the exact piecewise-linear examples have separate executable checks.

### Project baselines at the supplied revisions

- **[B1]** [Finite reader-driven synthesis, revision 03015bd](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/03015bd/tools/engines/task_carrier_synthesis).
- **[B2]** [Final SVG geometry evaluation, revision 03015bd](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/03015bd/tools/rendered_quality).
- **[B3]** [Ordered-root coordinate proofs, revision 03015bd](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/03015bd/tools/engines/root_coordinate_proofs).
- **[B4]** [Q119 replay, revision 4706296](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/4706296/docs/research/responses/pending/Q119-replay.zip).
- **[B5]** [Separate inputs, revision 03015bd](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/03015bd/docs/domain-problems/separate-inputs.md).
- **[B6]** [Implication geometry, revision 03015bd](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/03015bd/docs/domain-problems/implication-geometry.md).
