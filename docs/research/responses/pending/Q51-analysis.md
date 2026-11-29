# Q51 — finite incidence languages: exact reduction, constructions, and unresolved endpoint

## Status

**The general decision-and-extraction endpoint is unresolved in this answer.** The requested property is exactly finite-type natural dualizability of a finite algebra. The strongest applicable decision-theoretic source located explicitly poses this finite-vocabulary problem as open. Section 11.1 proves that Moore’s specific machine tables fail the incidence requirement even when the machine halts. Section 12 decides the unary case. Section 13.2 reduces both general obligations to one binary operation and preserves every successful arity bound of at least two. Section 14.1 proves halting-hardness for a presentation by a program for compatible relations and identifies precisely why that presentation differs from finite operation tables. The results below therefore do not constitute a general decision procedure or a proof that no such procedure exists. [1, §9; 2, Theorem 3.4 and Corollary 3.5]

The last explicit open-status statement verified for the exact finite-vocabulary problem is from 2019. Searches for later work did not locate a resolution. Search-engine crawl dates have not been treated as publication dates.

What is established here:

| Obligation | Result |
|---|---|
| Identify the exact mathematical property | Finite-type natural dualizability; equivalence proved below |
| Derive a vocabulary from a successful arity bound | Complete finite enumeration |
| Construct and interpret every finite instance once a vocabulary is supplied | Complete algorithms, implemented in Q51-tools.py |
| Check the two controls | Both have least sufficient arity exactly 3 |
| Determine whether every finite algebra has such a vocabulary | No; an explicit three-element operation table fails every bound |
| Give counterexamples for that negative example within the required finite systems | Explicit finite projective-plane construction for every bound |
| Extract a general decision from bounded counterexample search | Not justified; the quantifiers and stopping issue are specified below |
| Determine Q51 on Moore's machine family | Every table fails, as does every finite generator of the same variety, already via the unary free algebra (§§11.1–11.2a) |
| Determine whether complete instance data through a fixed number of generators decide existence | For every rank, a binary-sufficient table and a table failing every arity have identical states and marks on all systems through that rank (§14.6) |
| Decide whether the pair obstruction of §14.3 occurs anywhere in the finite subpowers | Complete finite test with an effective cutoff. The corresponding diagonal-membership problem without the meet hypothesis is halting-complete (§14.5) |
| Decide Q51 on flat meet tables with one zero-forcing position in each operation and only zero as a named constant | Complete decision by commutation with meet, effective extraction, and finite counterexamples on failure (§14.4) |
| Determine Q51 on the one-exit residual-bound and principal-subcongruence tables | An explicit two-element subalgebra gives a finite counterexample in dimension \(\max(3,k+1)\) for every proposed bound (§14.3) |
| Determine Q51 on Maróti’s tables for near-unanimity on a subset | Every table fails, even in finite measurement algebras whose powers contain it (§11.4) |
| Modified machine tables with an ordinary majority operation | Every table fails. A decidable support test also precludes a halting reduction using the enlarged computational relations (§11.2b) |
| Decide existence and extract on congruence-distributive varieties | Complete using the near-unanimity decision (§9.1) |
| Decide existence when the four-variable near-unanimity domain is equational | Finite input test, exact characterization at each arity at least three, and extraction (§9.3) |
| Decide existence and extract on every one- or two-element input | Complete from the supplied tables, including the least sufficient arity (§9.2) |
| Transfer a uniform bound from products to all systems with a Mal’cev term | Explicit bound on products and their retracts. A finite simplicity test makes coordinate elimination apply to all systems (§11.3) |
| Decide whether unary incidences suffice | Complete finite test on the three-generator free system (§12) |
| Normalize the input signature for the full decision and extraction problems | One binary operation suffices for both problems (§13.2). A binary and a unary operation preserve even the unary bound (§13.1) |
| Decide the cases beyond the two-block separation criterion | Equivalent to the entire Q51 problem even for a binary table with a specified inseparable pair and no near-unanimity term (§13.3) |
| Verify a proposed arity bound | Many-one equivalent to binary verification on finite tables (§13) |
| Extract a vocabulary by changing the measurement algebra | On positive inputs this is equivalent to bounding the size of a binary-sufficient generator of the same finite systems. The smallest such generator for the two-element threshold table of least arity \(d\) has exactly \(2^{\lceil d/2\rceil}\) elements (§14.7) |
| Bound successful arity by carrier size | Impossible even on two elements (§14). Positive and negative tables can agree on every queried relation up to any prescribed arity (§14.1) |
| Decide existence for every finite input, or prove undecidability for these inputs | Unresolved |
| Uniformly extract a vocabulary on every positive input without a supplied witness | Unresolved here; distinct from an existence answer |

## 1. Definitions and the exact semantic condition

Let \(\Sigma\) be the finite operation signature of \(M\). Write \(|M|\) for its underlying finite nonempty set and \(m=\lvert |M|\rvert\). For each symbol \(\sigma\) of arity \(d\), its table specifies a total function
\[
\sigma^M:|M|^d\longrightarrow |M|.
\]
An arity-zero table specifies a constant.

For a permitted system \(A\), define
\[
H_A=\operatorname{Hom}_\Sigma(A,M).
\]
A function \(f:|A|\to |M|\) belongs to \(H_A\) precisely when, for every fundamental operation and every input tuple,
\[
f(\sigma^A(a_1,\ldots,a_d))
  =\sigma^M(f(a_1),\ldots,f(a_d)).
\]
This includes preservation of constants.

A nonempty relation \(R\subseteq |M|^r\), \(r\geq1\), is compatible precisely when it is closed under every operation applied coordinatewise. In particular, a constant with value \(u\) requires
\[
(u,\ldots,u)\in R.
\]

For a finite family \(\mathcal R\) of compatible relations, put
\[
R^{D_{\mathcal R}(A)}
 =\{(f_1,\ldots,f_r)\in H_A^r:
       \forall a\in A,\ (f_1(a),\ldots,f_r(a))\in R\}.
\]
Repeated entries in a tuple of marks are permitted. The satisfying labellings are exactly
\[
E_{\mathcal R}(A)=
\left\{c:H_A\to |M|:
 \forall R\in\mathcal R\
 \forall(f_1,\ldots,f_r)\in R^{D_{\mathcal R}(A)},\
 (c(f_1),\ldots,c(f_r))\in R
\right\}.
\]

The evaluation map is
\[
e_A:A\longrightarrow E_{\mathcal R}(A),
\qquad e_A(a)(f)=f(a).
\]

Three facts follow directly.

1. Every evaluation belongs to \(E_{\mathcal R}(A)\), by the definition of displayed incidence.
2. The map \(e_A\) is injective. If \(A\hookrightarrow M^n\), the restricted coordinate projections belong to \(H_A\) and distinguish any two distinct states.
3. The set \(E_{\mathcal R}(A)\) is a subalgebra of \(M^{H_A}\), and \(e_A\) is a homomorphism. For the first assertion, apply compatibility of each \(R\) to the tuples supplied by satisfying labellings. For the second, use preservation of operations by every \(f\in H_A\).

Consequently, the endpoint is precisely
\[
\exists\text{ finite }\mathcal R\
\forall\text{ finite permitted }A,\quad
e_A(A)=E_{\mathcal R}(A).
\tag{1}
\]
Injectivity already holds, so the substantive requirement is surjectivity.

## 2. The arity formulation, with proof

Define the computable finite family
\[
\mathcal C_k(M)=
\bigcup_{r=1}^{k}
\{R\subseteq |M|^r:R\neq\varnothing,\ R\leq M^r\}.
\]

For \(c:H_A\to |M|\), write \(L_k(A,c)\) for
\[
\forall F\subseteq H_A,\ |F|\leq k,\
\exists a\in A,\
\forall f\in F,\ c(f)=f(a).
\tag{2}
\]
The state \(a\) may depend on \(F\). This is not a requirement that one state has already been chosen for every \(F\).

**Proposition 1.**
\[
c\in E_{\mathcal C_k(M)}(A)
\quad\Longleftrightarrow\quad L_k(A,c).
\]

**Proof.** Given marks \(f_1,\ldots,f_r\), the function
\[
a\longmapsto(f_1(a),\ldots,f_r(a))
\]
is a homomorphism \(A\to M^r\). Its image
\[
R_{\mathbf f}
=\{(f_1(a),\ldots,f_r(a)):a\in A\}
\tag{3}
\]
is therefore a nonempty compatible relation. If \(r\leq k\), it belongs to \(\mathcal C_k(M)\). The tuple of marks \(\mathbf f\) has this incidence. A satisfying labelling must assign a tuple in \(R_{\mathbf f}\), which is exactly a joint evaluation on these marks.

Conversely, if \(\mathbf f\) has an incidence \(R\) of arity at most \(k\), apply (2) to the distinct marks among its entries. Their values agree with one evaluation, so their labelled tuple belongs to \(R\). The empty set of marks causes no problem because \(A\neq\varnothing\). \(\square\)

Let
\[
\operatorname{Good}(M,k)
\iff
\forall\text{ finite permitted }A\
\forall c:H_A\to |M|,\
L_k(A,c)\Longrightarrow c\in e_A(A).
\tag{4}
\]

**Proposition 2.** The requested finite vocabulary exists if and only if
\[
\exists k\geq1\ \operatorname{Good}(M,k).
\tag{5}
\]

**Proof.** If a finite vocabulary works, choose \(k\geq1\) at least its largest arity. Adding every relation in \(\mathcal C_k(M)\) cannot discard evaluations and cannot introduce a new satisfying labelling. Thus \(\mathcal C_k(M)\) works. Conversely, a successful \(k\) supplies the finite vocabulary \(\mathcal C_k(M)\). \(\square\)

For one fixed instance, \(k=|H_A|\) suffices: condition (2) applied to all marks is already global evaluation. This bound depends on \(A\) and does not answer (5).

## 3. Why this is exactly finite-type natural dualizability

Equip \(|M|\) with the discrete topology and relations \(\mathcal R\). The resulting structure is an alter ego of \(M\). For finite \(A\), its natural dual has underlying set \(H_A\), with precisely the relations specified above. Every map between these finite discrete spaces is continuous. Thus (1) is exactly the statement that this finite relational alter ego dualizes \(M\) at the finite level. Willard's Definitions 1.1–1.2 give this same formulation. [3]

The finite systems in the request match the finite algebras in the usual prevariety, subject only to a harmless trivial-power convention. If a finite algebra embeds into an arbitrary power, choose a coordinate distinguishing each pair of distinct states. Finitely many chosen coordinates give an embedding into a finite power. For a one-state algebra, retain one coordinate from an existing positive-power embedding. If a convention also admits the trivial algebra as a zero-th power without any map into \(M\), its hom-set is empty; the unique function from that empty set to \(M\) is its unique evaluation, so it adds no obstruction.

The **Duality Compactness Theorem** states that a finite family of compatible relations dualizing every finite member also dualizes every member, including infinite ones. Its hypotheses apply here because the sought vocabulary is finite. Therefore
\[
\boxed{
\text{Q51's finite vocabulary exists}
\iff
M\text{ admits a natural duality of finite type}.
}
\tag{6}
\]
This is an ordinary duality statement. “Full duality” and “strong duality” impose additional conditions and are not required by the question. [2, Corollary 3.5; 3, Theorem 1.3; 4, Theorem 2.1]

### Allowing compatible partial operations does not change this existence question

Suppose a finite alter ego uses a compatible partial operation
\[
p:D\to M,\qquad D\leq M^r.
\]
Its graph
\[
\Gamma_p=\{(\mathbf x,p(\mathbf x)):\mathbf x\in D\}
\]
is a compatible relation of arity \(r+1\).

If \(f_1,\ldots,f_r\in H_A\) have joint values in \(D\) at every state, then
\[
a\longmapsto p(f_1(a),\ldots,f_r(a))
\]
is another homomorphism \(A\to M\). Thus \(H_A\) is closed under the pointwise partial operation. On this domain, a map \(H_A\to M\) preserves \(p\) exactly when it preserves \(\Gamma_p\). Replacing every partial or total operation by its graph therefore preserves exactly the labellings relevant to Q51.

A nullary operation becomes a unary singleton relation. An empty relation or an operation with empty domain imposes no constraints here: since \(A\neq\varnothing\), no tuple of marks can have pointwise values in an empty relation. These conventions do not change (6).

Graph replacement need not preserve stronger assertions about every structure in the dual category. Only the required maps with domain \(H_A\) are being compared.

### Ordinary dualizability alone is insufficient as an invoked theorem

A theorem allowing infinitely many relations does not supply a finite vocabulary. Pitkethly distinguishes these properties and explains that the known counterexamples to the unrestricted Finite Type Problem have infinitely many fundamental algebra operations. Those examples do not constitute inputs to Q51. The restriction to finite operation signatures was left open in that work. [5, pp.359–361]

## 4. The exact decision problem in the literature

Zádori's Theorem 3.4 identifies (6) with finite generation of all compatible relations under four constructions: diagonal relations, direct products, intersections, and **bijective coordinate projections**. Empty relations, when admitted by a source's convention, can be discarded for Q51. [2]

Moore's 2019 paper proves undecidability for finite relatedness, where arbitrary coordinate projections are allowed. In §9 it separately poses the finite duality-entailment decision problem, using bijective projections. For its machine-to-algebra construction, the nonhalting implication is established; whether halting implies finite duality entailment is explicitly left as a problem. Section 11.1 below answers the machine-specific question by a finite obstruction for each arity. [1, Theorem 9.1 and §9, pp.45–46 of the arXiv version]

There is thus an exact match to an explicitly unresolved problem, not merely a resemblance of terminology. Neither an undecidability theorem for finite bases nor one for finite relatedness can be substituted without a reduction proving the required equivalence on finite operation tables.

The conclusion justified by these sources is limited: **they do not resolve Q51's general decision obligation**, and no later resolution was located. This is not a proof that an algorithm cannot exist.

## 5. An equivalent criterion using distinguished subalgebras

There is a useful way to restrict the systems that must be considered.

Let \(B\leq M^n\) be nonempty and suppose its coordinate restrictions
\[
\pi_1|_B,\ldots,\pi_n|_B
\]
are pairwise distinct and exhaust \(\operatorname{Hom}(B,M)\). Then \(\operatorname{Good}(M,k)\) is equivalent to requiring, for every such \(B\),
\[
B=
\{x\in M^n:
   \forall I\subseteq\{1,\ldots,n\},\ |I|\leq k,\
   \pi_I(x)\in\pi_I(B)\}.
\tag{7}
\]

**Proof.** For a \(B\) of this kind, a tuple \(x\in M^n\) specifies exactly one labelling of all its marks. The right side of (7) says that this labelling is \(k\)-locally an evaluation; membership in \(B\) says it is globally an evaluation.

Conversely, given any permitted \(A\), form
\[
B=e_A(A)\leq M^{H_A}.
\]
Distinct coordinates are distinct functions on \(B\). Every homomorphism \(u:B\to M\) corresponds to \(u\circ e_A\in H_A\), and
\[
u(e_A(a))=(u\circ e_A)(a),
\]
so \(u\) is the coordinate indexed by \(u\circ e_A\). Therefore this \(B\) has the stated property and tests the original condition for \(A\). \(\square\)

The condition that coordinate restrictions be distinct matters when \(k=1\). Repeated coordinates can impose an equality that unary projections alone fail to record.

This is the direct form of the balanced-relation characterization recorded by Willard. It still quantifies over unbounded \(n\), so it is not a finite test. [6, slides 24–25]

## 6. Effective construction and interpretation once a witness is given

The following algorithms terminate on each indicated finite input.

### 6.1 Validate a supplied system using only its tables

First check that \(A\) has the same operation names and arities as \(M\), and that all tables are total. Enumerate all \(m^{|A|}\) functions \(A\to M\), retaining exactly the homomorphisms.

Then \(A\) embeds in a finite positive power of \(M\) exactly when:

- \(H_A\neq\varnothing\); and
- for every distinct \(a,b\in A\), some \(f\in H_A\) has \(f(a)\neq f(b)\).

Necessity follows from coordinate projections. Sufficiency follows because \(e_A:A\to M^{H_A}\) is then an injective homomorphism into a finite positive power. Thus the constructor need not be supplied an embedding.

### 6.2 Derive the vocabulary from \(k\)

For each \(1\leq r\leq k\), enumerate every nonempty subset of \(M^r\). Retain it if it is closed under all fundamental operations applied coordinatewise, including the constant requirements.

This produces exactly \(\mathcal C_k(M)\). There are at most
\[
\sum_{r=1}^{k}(2^{m^r}-1)
\]
candidates. No efficiency assertion is needed for the endpoint.

### 6.3 Construct the incidence tables

For every retained relation \(R\) of arity \(r\), enumerate \(H_A^r\). Include the ordered tuple \((f_1,\ldots,f_r)\) in its incidence table precisely when
\[
\forall a\in A,\ (f_1(a),\ldots,f_r(a))\in R.
\]

A mark can be identified by the full table of its function \(A\to M\). Relation names can be assigned by a fixed enumeration of their finite tables. There are no additional sorts or examples to supply. A page layout can be chosen after these tables are computed.

### 6.4 Encode and decode states

Encoding a state \(a\) returns the tuple
\[
(f(a))_{f\in H_A}.
\]
To decode a proposed labelling, scan the states and retain those satisfying
\[
\forall f\in H_A,\ f(a)=c(f).
\]
There is at most one result because the marks separate states.

If \(k\) is known to satisfy \(\operatorname{Good}(M,k)\), then passing the incidence tests guarantees that this scan succeeds. Without that global guarantee, the constructor still runs, but a locally valid labelling may have no decoded state. The program reports that distinction.

### 6.5 Transport along homomorphisms

For \(h:A\to B\), define
\[
D(h):H_B\to H_A,\qquad D(h)(f)=f\circ h.
\]
If \((f_1,\ldots,f_r)\) has incidence \(R\) over \(B\), its compositions with \(h\) have incidence \(R\) over \(A\). Moreover,
\[
e_B(h(a))(f)
   =f(h(a))
   =e_A(a)(D(h)(f)).
\]
This gives exactly the pullback of marks and transport of evaluations requested in the file.

## 7. What counterexample search does and does not decide

For a fixed \(M\) and \(k\), enumerate positive integers \(n\), every nonempty subalgebra \(A\leq M^n\), and every function \(c:H_A\to M\). Test whether \(c\) is \(k\)-locally an evaluation and is not an evaluation. Every test on a proposed finite witness terminates.

If \(\operatorname{Good}(M,k)\) fails, this search eventually produces a counterexample. If it holds, the search continues without finding one. Passing all systems up to a finite size or power exponent is therefore an inconclusive bounded result.

More formally, there is a decidable predicate \(\operatorname{Bad}(M,k,z)\), where \(z\) codes a finite proposed counterexample, such that
\[
\operatorname{Good}(M,k)\iff
\forall z\ \neg\operatorname{Bad}(M,k,z).
\]
Hence:
\[
\begin{aligned}
\{(M,k):\operatorname{Good}(M,k)\}&\in\Pi^0_1,\\
\{M:\exists k\,\operatorname{Good}(M,k)\}&\in\Sigma^0_2.
\end{aligned}
\tag{8}
\]
These are upper bounds. No completeness or undecidability claim is implied.

A halting oracle \(0'\) can decide whether a fixed-\(k\) counterexample search halts. It can therefore find a valid \(k\) on the promise that one exists. The second Turing jump \(0''\) can decide the existence condition (5). These are oracle upper bounds; they supply no ordinary algorithm and do not prove noncomputability.

One can also enumerate tentative bounds that stabilize to the least valid \(k\) on positive inputs: at each stage choose the least bound not yet refuted by the searches run so far. If every bound fails, every fixed candidate is eventually abandoned. This counterexample search supplies no certificate that its current candidate has stabilized.

### Existence and extraction are different obligations

A solver returning only whether (5) holds does not, merely by virtue of that specification, tell us which candidate \(k\) is valid. Counterexample searches reject wrong candidates but do not certify right ones.

This distinction is not an undecidability proof for extraction in Q51. It identifies an additional theorem or algorithm that would be needed.

For comparison, the distinction persists even for monotone \(\Pi^0_1\) predicates in general. Let
\[
P(e,k)\iff\text{machine }e\text{ does not first halt at a step greater than }k.
\]
Every machine has some valid \(k\): any \(k\) works if it never halts, and \(k\geq t\) works if it first halts at step \(t\). Existence is therefore trivial. A computable selection of a valid \(k\) would decide halting by simulating the machine through that bound. This is only a counterexample to a general inference from decision to selection, not a reduction involving the algebras in Q51.

The Test Algebra Theorem gives a finite test for whether a specified vocabulary entails one specified compatible relation \(s\leq M^r\). Compute \(H_s\), enumerate its vocabulary-preserving labellings \(c\), and test
\[
(c(\pi_1|_s),\ldots,c(\pi_r|_s))\in s.
\]
To see why this single algebra suffices, an \(s\)-incident tuple of marks on any \(A\) gives a homomorphism \(F:A\to s\). Precomposition with \(F\) sends \(H_s\) into \(H_A\) and preserves the vocabulary. Composing a satisfying labelling on \(H_A\) with this map reduces its preservation of \(s\) to the displayed finite test. [4, Theorem 2.2]

If a known finite dualizing vocabulary \(\mathcal R_0\) is supplied, a proposed vocabulary \(\mathcal R\) works exactly when it passes this test for every \(s\in\mathcal R_0\). This is an effective test relative to the supplied duality. Starting only from an unclassified operation table leaves the quantification over all compatible relations of unbounded arity. [4, Lemma 2.4]

## 8. Both controls have least sufficient arity 3

### 8.1 Two elements with no operations

Let \(M=\{0,1\}\) in the empty signature. A finite nonempty system is a finite nonempty set, and
\[
H_A=\{0,1\}^A.
\]
All nonempty relations are compatible.

Use:
\[
\begin{aligned}
R_\wedge&=\{(x,y,z):z=x\wedge y\},\\
R_{\neg}&=\{(x,y):y=1-x\},\\
R_0&=\{0\},\qquad R_1=\{1\}.
\end{aligned}
\]
A satisfying labelling preserves pointwise Boolean meet, complement, and both constants on \(\{0,1\}^A\).

Identify each function with the subset on which it is 1. Since the union of the singleton subsets is \(A\), preservation of finite joins and 1 implies that at least one singleton has label 1. Two distinct singletons cannot both have label 1: their meet is empty, whose label is 0. Let the unique selected singleton be \(\{a_0\}\). Decomposing any subset as a union of singletons gives
\[
c(f)=f(a_0)
\]
for every \(f\). Thus arity 3 suffices.

To see that arity 2 fails, take \(A=\{1,2,3\}\) and put
\[
c(f)=\operatorname{majority}(f(1),f(2),f(3)).
\]
For every mark \(f\), the set
\[
\{a:f(a)=c(f)\}
\]
has at least two members. Any two such subsets of a three-element set intersect, so \(c\) is 2-locally an evaluation. But each singleton indicator has label 0; evaluation at its singleton state would give 1. Hence \(c\) is not evaluation at any state.

By Proposition 1, it passes every compatible unary and binary relation. Therefore the exact least bound is 3.

### 8.2 Addition modulo 2 and zero

Let \(M=(\mathbb F_2,+,0)\). Every permitted system is a finite-dimensional binary vector space, and
\[
H_A=A^*.
\]
Use the compatible relations
\[
R_+=\{(x,y,z):x+y=z\},
\qquad R_0=\{0\}.
\]

A satisfying labelling \(c:A^*\to\mathbb F_2\) satisfies
\[
c(f+g)=c(f)+c(g),\qquad c(0)=0.
\]
Choose a basis \(v_1,\ldots,v_d\) of \(A\) and its dual basis \(f_1,\ldots,f_d\). Set
\[
a=\sum_{i=1}^{d}c(f_i)v_i.
\]
For \(f=\sum_i\lambda_i f_i\),
\[
f(a)=\sum_i\lambda_i c(f_i)=c(f).
\]
Thus \(c=e_A(a)\). This includes the zero-dimensional case, where the sum is empty and \(a=0\).

For the lower bound, let \(A=\mathbb F_2^2\), and label the zero functional by 0 and its three nonzero functionals by 1. Any two distinct nonzero functionals are independent, so they simultaneously take value 1 at a state. A pair involving zero or a repeated functional also has a realizing state. The labelling is therefore 2-local.

If \(f,g\) are distinct nonzero functionals, their sum is the third nonzero functional. At a state with \(f(a)=g(a)=1\),
\[
(f+g)(a)=0,
\]
contradicting its assigned label 1. Thus arity 2 fails and the least bound is 3.

These arguments prove the controls for all finite systems; the executable checks also verify the finite counterexamples and their explicit vocabularies.

## 9. A usable sufficient condition: a near-unanimity term

Suppose \(M\) has a term \(t\) of arity \(d+1\), \(d\geq2\), satisfying
\[
t(y,x,\ldots,x)=t(x,y,x,\ldots,x)=\cdots=t(x,\ldots,x,y)=x.
\tag{9}
\]
Then \(\operatorname{Good}(M,d)\) holds.

Here is a direct proof. Let \(B\leq M^n\), and let \(x\in M^n\) agree with some member of \(B\) on each set of at most \(d\) coordinates. Induct on the number of coordinates to be matched. Once the number exceeds \(d\), choose \(d+1\) distinct coordinates. For each chosen coordinate, the induction hypothesis supplies a tuple in \(B\) matching every coordinate under consideration except possibly that one. Apply \(t\) to the resulting \(d+1\) tuples. At each coordinate, all but at most one input equal the desired value. Equation (9) produces that value. Closure under terms keeps the resulting tuple in \(B\). The induction eventually gives \(x\in B\).

Apply this result to \(B=e_A(A)\leq M^{H_A}\). It proves the claim and supplies the vocabulary \(\mathcal C_d(M)\).

A supplied term can be checked from the operation tables. For a fixed arity, all term functions can also be computed by closing projections under the fundamental operations, retaining a term for each new table. There are only finitely many functions of that arity.

This condition is sufficient, not necessary: the empty-signature control has only projection term functions and nevertheless satisfies the endpoint. Thus it cannot serve as a classification of arbitrary inputs. The proof above is the elementary local-to-global argument underlying the NU Duality Theorem. [2, discussion preceding §4]

### 9.1. Decision and extraction on congruence-distributive varieties

For inputs \(M\) generating a congruence-distributive variety, the Near-Unanimity Obstacle Theorem gives the reverse implication: ordinary dualizability forces a near-unanimity term. A finite vocabulary for Q51 implies ordinary dualizability by §3. Conversely §9 gives a finite vocabulary from any near-unanimity term. Thus on this class Q51 is equivalent to the existence of a near-unanimity term. Maróti proved that the latter question is decidable from finite tables, with no promised arity. On a positive answer enumerate the term functions of successive arities until a witness to (9) appears, then output the vocabulary in §9 and use §6 on instances. This gives both decisions and witness extraction on the class. [Maróti, *The existence of a near-unanimity term in a finite algebra is decidable*](https://doi.org/10.2178/jsl/1245158096)

The class restriction can itself be checked. Compute the ternary term tables and keep those \(p\) satisfying \(p(x,y,x)=x\). Form a finite graph on these tables with a parity bit. At even parity allow a step \(p\to q\) when \(p(x,x,z)=q(x,x,z)\) throughout \(M\). At odd parity require \(p(x,z,z)=q(x,z,z)\). Flip parity after every step. Reachability from the first projection at even parity to the third projection at either parity is exactly the Jónsson term criterion for congruence distributivity. The graph is finite, and identities verified on the generating algebra hold throughout its variety. The singleton algebra also passes directly. [Maróti, introduction](https://math.colorado.edu/~wtaylor/maroti.pdf)

### 9.2. A terminating solver for every two-element operation table

On a two-element carrier, Q51 has a decision and effective extraction for **all** finite input signatures. Davey's account of the Post classification supplies the exhaustive step. The eight nondualisable clones generate congruence-distributive varieties. Every other Boolean clone either contains a near-unanimity term, consists of essentially unary operations, is generated by meet or join with optional constants, or is one of the affine clones with ternary parity as a term. Here an affine function has the form \(b+\sum_{i\in I}x_i\) over \(\mathbb F_2\). The finite-signature algorithms below use this classification only for exhaustiveness. They also give arity bounds for the positive cases. [B. A. Davey, *Duality theory on ten dollars a day*, pp. 108–109](https://curien.galene.org/papers/Algebras-and-orders.pdf)

Identify the two carrier elements with zero and one. First test congruence distributivity and apply §9.1 whenever it holds. Outside this branch run the following finite table tests. Binary and ternary term membership are decided by closing projection tables under the supplied operations. Compatibility of a total operation is tested by commutation with each basic table, including the constants.

* **Meet or join.** If Boolean meet is both a term and compatible, arity three suffices. Indeed \(A\) and \(H_A\) are both closed under pointwise meet. Any 3-local labelling preserves the meet graph on \(H_A\). If some mark reads one under the labelling, the marks reading one form a principal filter with least member \(g\). For each mark \(f\) reading zero, local agreement supplies a state at which \(g=1\) and \(f=0\). The meet of all these states still has \(g=1\), hence every mark in the filter reads one there, and every mark outside the filter reads zero. If there are no zero marks, use any state with \(g=1\). If there are no one marks, meet one realizing state for each zero mark. The mark set is nonempty because a positive-power system has a projection. Interchanging zero and one proves the join test with the same bound.

* **Affine operations.** If every basic table is affine and ternary parity \(x+y+z\) is a term, arity four suffices. The evaluation vectors \(E=e_A(A)\) form a nonempty affine subspace of \(\mathbb F_2^{H_A}\) by closure under ternary parity. The marks are likewise closed under pointwise ternary parity, since it commutes with every affine table. A 4-local \(c\) preserves its graph. For any affine equation \(\sum_{f\in S}z_f=b\) true on \(E\), an odd number of marks on the left combine by ternary parity to one mark, constant \(b\) on \(A\). Unary agreement forces its value at \(c\). For positive even \(|S|\), combine all but the last mark. The resulting pair satisfies the required equation at every state, so binary agreement forces it at \(c\). Empty-support equations true on nonempty \(E\) hold identically. Thus \(c\) satisfies every affine equation of \(E\), which implies \(c\in E\) by finite linear algebra.

* **Essentially unary operations.** If every basic operation depends on at most one argument, arity four suffices. On two elements the only unary operations are identity, complementation and the two constants. An operation table which is constant on a nonempty system has exactly the effect of naming its output. A system therefore has designated states for the named constants and, when complementation is present, a fixed-point-free involution. Close the designated states under that involution. On the remaining states, select one representative for each free orbit, or take each remaining state separately in the absence of the involution. Denote the resulting index set by \(J\). Every choice in \(\{0,1\}^J\) gives exactly one mark: the named readings are prescribed, and on each involution pair the two readings are complementary. Thus the marks form a full Boolean cube in these coordinates. The evaluations on it are the projections, their complements when the involution is present, and the constants given by the designated states.

  Every evaluation preserves Boolean median on the cube. Therefore a 4-local labelling \(c\) preserves median. Write \(\mathbf0,\mathbf1\) for the extreme marks *in the chosen cube coordinates*. If \(c(\mathbf0)=c(\mathbf1)=v\), the identity \(\operatorname{med}(\mathbf0,h,\mathbf1)=h\) forces \(c\) to be constant \(v\). Agreement on the two extremes then supplies a state with this constant evaluation. Otherwise \(c\), after complementing its output if needed, preserves the bounds and preserves meet and join by their median expressions with \(\mathbf0,\mathbf1\). A bounded lattice homomorphism from a finite Boolean cube to two is a projection: precisely one atom maps to one by pairwise disjointness and their join. So \(c\) is a projection or a complemented projection. To check its orientation is available, take two marks differing only in this coordinate. Agreement on that pair supplies exactly the required evaluation. This also covers \(J=\varnothing\) by the equal-extremes case.

The published classification guarantees that one of these branches applies outside the congruence-distributive case: a near-unanimity term would itself imply congruence distributivity. Meet or join with constants passes the respective commutation test. Every listed non-unary affine clone contains ternary parity. A Boolean clone consisting of essentially unary operations has essentially unary basic tables. Padding nullaries as constant unary functions preserves the systems and marks here, since every system is nonempty. Consequently the procedure always terminates. On success enumerate all compatible relations through the obtained bound. Testing smaller arities against this vocabulary by §7 yields the least sufficient arity. On a singleton carrier there is one mark and one state in every permitted system, and arity one suffices.

In particular the two-element table problem solved here and the two-element relation-program problem in §14.1 have different computability behavior despite specifying the same possible algebras up to their term operations.

### 9.3. A four-variable equation test which decides existence and extraction

For \(n\ge3\), let \(D_n\subseteq M^n\) consist of the tuples in which some value occurs at least \(n-1\) times. Write \(\nu_n:D_n\to M\) for that value. Call a set *equational* here if it is the set of simultaneous solutions in \(M\) of equations between terms in the indicated variables, without extra parameters or quantified variables. Whether \(D_4\) is equational is decidable: compute the four-variable term tables, keep every pair equal on \(D_4\), and check that their simultaneous equality set is exactly \(D_4\).

**Theorem.** On every table passing this test, existence of a finite vocabulary is equivalent to existence of a near-unanimity term. More precisely, for each \(k\ge3\), \(\operatorname{Good}(M,k)\) holds exactly when \(M\) has a near-unanimity term of arity \(k+1\). Failure supplies a finite system and a spurious labelling specified directly by \(M,k\).

First, \(D_n\) is equational for every \(n\ge4\). A tuple belongs to it exactly when each choice of four distinct coordinate positions restricts into \(D_4\). For a tuple outside \(D_n\) with exactly two values, each occurs at least twice, so select two of each. For at least three values, select three distinct entries and any fourth position. Either choice gives four entries in which no value occurs three times. Thus conjunction of all the four-position instances of defining equations for \(D_4\) defines \(D_n\).

Let \(A_n\le M^{D_n}\) be generated by the \(n\) coordinate functions on \(D_n\). Its states are the restrictions of the \(n\)-ary terms. Its marks are precisely the points of \(D_n\), acting by evaluation. Indeed the tuple of values of a mark on the generators must satisfy every equation which holds on \(D_n\), since the corresponding restricted terms are the same state. The defining equations then put this tuple in \(D_n\). Conversely every point there yields a mark and the generating coordinates determine that mark uniquely. This is the step that can fail for other tables: extra solutions of the equations would give additional marks that also need labels.

For \(n=k+1\), label the mark indexed by \(x\) with \(\nu_n(x)\). Each of any \(k\) chosen rows has at most one exceptional position, so a common nonexceptional position exists. Its coordinate function is a state realizing those labels. A state realizing *all* the labels is exactly a term extending \(\nu_n\), which is a near-unanimity term of the asserted arity. Section 9 gives the converse for every algebra. For a failed proposed bound \(k=1,2\) on an algebra with no near-unanimity term at any arity, the same witness \(A_4,\nu_4\) passes even the arity-three tests.

Run the unrestricted near-unanimity decision of §9.1 on a table passing the four-variable test. A negative answer rules out every possible incidence arity by the theorem and monotonicity. A positive answer allows enumeration of a witnessing term and gives a vocabulary by §9. Section 7 then decides the smaller bounds as well and computes the minimum. This test requires no assumption about the variety of the input.

**A weaker finite hypothesis also gives explicit witnesses.** Zádori's Lemma 4.1 and Theorem 4.4 use separation of two large constant blocks and obtain the equivalence of ordinary dualisability with a near-unanimity term. Here is the finite-arity version for Q51. For a supplied \(d\ge2\), check that for every distinct \(p,q\) some two \(2d\)-ary terms agree on \(D_{2d}\) and differ at \((p^d,q^d)\), where exponents denote repetition. This is a finite term-table check. Equationality of \(D_4\) implies this test at \(d=2\). [Zádori, §4](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/722F0CE02588302746EAFC93F770BB0A/S0004972700014301a.pdf/natural_duality_via_a_finite_set_of_relations.pdf)

Assume the check passes, let \(m=|M|\ge2\), and put
\[
 n=1+\max\{m(d-1),\;k(m-1)(d-1),\;2d-1\}.
\]
Construct \(A_n\) from \(D_n\) as above, allowing *all* extra marks. A mark's row of readings on the \(n\) generators satisfies all equations true on \(D_n\). It cannot have \(d\) copies each of two different values \(p,q\): substituting the corresponding \(2d\) distinct coordinates into the separating equation would refute that equation on this mark, whereas it holds on every row in \(D_n\). Since \(n>m(d-1)\), exactly one value occurs at least \(d\) times. Label every mark with that value. Each mark has at most \((m-1)(d-1)\) exceptional positions. Any \(k\) marks share a nonexceptional position by the choice of \(n\), and its projection is a common interpolant. At the marks from \(D_n\) the label is exactly \(\nu_n\). Therefore a global state gives an \(n\)-ary near-unanimity term.

This gives a terminating test for a proposed \(k\) under the separation hypothesis. If the \(n\)-ary term tables contain no near-unanimity operation, the displayed labelling is a finite counterexample at \(k\). Otherwise §9 gives a successful \(\mathcal C_{n-1}\), and §7 decides whether \(\mathcal C_k\) entails it. For the unbounded existence question use the near-unanimity decision of §9.1. For unknown \(d\), successive finite checks recognize the cases with such a separator. This argument gives no stopping test for the search for \(d\) on other inputs.

**A family outside the congruence-distributive case.** It also shows why a bounded number of successive relation arities giving no new information cannot by itself certify a vocabulary. For every \(m\ge3\), take a carrier \(M\) of size \(m\) with distinct values 0 and 1. Include all unary maps. Fix a retraction \(r\) onto \(B=M\setminus\{a\}\) for some \(a\), and include the ternary operation
\[
 g(t,x,y)=
 \begin{cases}r(x)&t=0,\\r(y)&t\ne0.\end{cases}
\]
The positive-arity term functions are precisely the essentially unary functions and the nonsurjective functions. Every term containing \(g\) at its root has range in \(B\), and subsequent unary maps cannot increase the range. To see the converse, any function with values in \(B\) is computed by a finite tree testing individual coordinates for equality to particular values. Unary maps implement each test with zero for a match and one otherwise. Combine the children using \(g\), which leaves either selected child value in \(B\) unchanged. Use unary constant maps at leaves. A permutation of outputs handles every proper image.

In particular the two-valued characteristic function of \(D_4\) is a term, so an equation with a constant term defines \(D_4\). There is no near-unanimity term, since on a nontrivial carrier it must be surjective and depend on more than one variable. Thus this finite signature of maximum arity three is negative for Q51. It generates a variety which fails congruence distributivity: every ternary term with \(p(x,y,x)=x\) is surjective, so is an essentially unary term and must be either the first or third projection. These cannot be linked by a Jónsson step of either parity on a nontrivial carrier.

Nevertheless **every** compatible relation of arity less than \(m\) is defined solely by identifications of coordinates. To prove this, list the elements of a nonempty compatible relation \(S\le M^l\) as rows. Prescribe any output on its \(l\) column vectors, consistently on repeated columns. At most \(l<m\) values are prescribed. The assignment extends to a nonsurjective operation on the full input power by reusing any prescribed value elsewhere. It is a term, so applying it to the rows gives the desired element of \(S\). Conversely the identifications always hold. Such relations impose no restrictions on labellings: identified coordinates of an incident tuple are literally the same mark. Consequently even unary incidences entail every compatible relation up through arity \(m-1\), although every candidate bound ultimately fails. This gap can exceed any specified number of consecutive arities.

The first missing relation occurs at arity **exactly \(m\)**. Indeed the relation \(S_m\) of nonsurjective \(m\)-tuples is a system: unary functions cannot enlarge the image of a tuple, and \(g\) has proper range. Its coordinate marks are distinct. Label them by the entries of any bijective \(m\)-tuple and extend the labelling arbitrarily to the other marks. Every test of smaller arity passes. The tuple of coordinate marks is \(S_m\)-incident, whereas its labelling lies outside \(S_m\).

For every \(1\le k<m\) the smallest counterexample system has exactly \(m^m-m!\) states. With fewer than \(m\) distinct marks the joint image of all marks is the entire power by the column argument, so every labelling is realized. In a system with at least \(m\) distinct marks, choose \(m\) of them. The column argument applies to their joint image for every prescribed **nonsurjective** output on these \(m\) distinct columns, since the completing operation can still be chosen nonsurjective. The image thus contains all \(m^m-m!\) members of \(S_m\). The system \(S_m\) itself attains the bound. This rules out a fixed number of additional relation arities as a stopping test and gives a size lower bound for searches even at a fixed unary or binary incidence bound. Both results allow stopping bounds depending on the actual table.

## 10. An explicit finite-table negative answer

Consider the algebra \(S=\{0,a,b\}\) with one binary operation:
\[
\begin{array}{c|ccc}
\cdot&0&a&b\\\hline
0&0&0&0\\
a&0&b&0\\
b&0&0&0
\end{array}
\tag{10}
\]
It is a semigroup: every product of three elements is 0. The following construction proves directly that
\[
\forall k\geq1,\quad \neg\operatorname{Good}(S,k).
\tag{11}
\]

This example also falls under Jackson's theorem that a finite semigroup generating a variety with a proper 3-nilpotent semigroup is inherently nondualizable. The finite construction below establishes the precise finite-instance conclusion needed here without appealing to that stronger theorem. [7, Theorem 5.1]

### 10.1 The finite systems

Fix a prime \(q\geq2\). Let \(P\) be the set of one-dimensional linear subspaces of \(\mathbb F_q^3\), and let lines be its two-dimensional linear subspaces. There are
\[
N=q^2+q+1
\]
points and the same number of lines; each line has \(q+1\) points. These counts follow by dividing the \(q^3-1\) nonzero vectors into classes of size \(q-1\), and similarly counting one-dimensional subspaces of a two-dimensional space. The line count follows by identifying planes with kernels of nonzero linear functionals modulo nonzero scalar multiplication. Two distinct points determine one line, and two distinct lines intersect at one point, by dimension in \(\mathbb F_q^3\).

Use coordinates \(P\cup\{\infty\}\). For each line \(L\), define \(x_L\in S^{P\cup\{\infty\}}\) by
\[
x_L(t)=
\begin{cases}
a&t\in L\cup\{\infty\},\\
0&\text{otherwise}.
\end{cases}
\]
Let \(A_q\) be the subalgebra generated by these \(x_L\).

Its states are exactly:

- the zero tuple \(0\);
- \(x_L\), for each line \(L\);
- \(y_L=x_L^2\), equal to \(b\) on \(L\cup\{\infty\}\) and 0 elsewhere;
- \(d_p\), equal to \(b\) on \(\{p,\infty\}\) and 0 elsewhere, for each point \(p\).

Indeed, if \(L\neq K\), then
\[
x_Lx_K=d_{L\cap K}.
\]
Every \(d_p\) is obtained using two distinct lines through \(p\). Every product involving a \(y_L\), a \(d_p\), or 0 is 0. The displayed tuples are distinct because \(q+1\geq3\). Therefore
\[
|A_q|=1+3N.
\]
This is a finite nonempty subalgebra of a finite positive power of the exact table (10).

### 10.2 Every measurement has at most one exceptional point

Take any homomorphism \(h:A_q\to S\). Since 0 is the only idempotent of \(S\), \(h(0)=0\). Each \(d_p\) is a product, so
\[
h(d_p)\in\{0,b\}.
\]
Put
\[
T_h=\{L:h(x_L)=a\}.
\]

If \(h(d_p)=b\), then every line through \(p\) belongs to \(T_h\): for every distinct pair \(L,K\) through \(p\),
\[
b=h(d_p)=h(x_L)h(x_K),
\]
and the only product equal to \(b\) in \(S\) is \(a\cdot a\).

Suppose \(h(d_p)=h(d_r)=b\) for two distinct points \(p,r\). For any point \(s\) off their line, the distinct lines \(ps\) and \(rs\) belong to \(T_h\). Hence \(h(d_s)=b\). Choose one such point \(s\). For any point \(u\) on the line \(pr\), the distinct lines \(pr\) and \(su\) belong to \(T_h\), so \(h(d_u)=b\) as well.

Consequently, the set
\[
\{p\in P:h(d_p)=b\}
\]
is empty, a singleton, or all of \(P\).

Define the labelling
\[
c_q(h)=
\begin{cases}
b&h(d_p)=b\text{ for every }p\in P,\\
0&\text{otherwise}.
\end{cases}
\tag{12}
\]
For every \(h\), equality \(h(d_p)=c_q(h)\) fails at at most one point.

### 10.3 Arbitrarily high local agreement

Take at most \(k<N\) homomorphisms. The union of their exceptional-point sets has at most \(k\) points. Choose \(p\) outside that union. The single state \(d_p\) realizes all their assigned labels.

Thus \(c_q\) is \(k\)-locally evaluation for every \(k<N\). By Proposition 1 it respects every compatible relation of arity at most \(k\).

### 10.4 Failure of global evaluation

For each point \(p\), the coordinate projection \(\pi_p:A_q\to S\) takes value \(b\) on \(d_p\) and 0 on every other \(d_r\). Therefore
\[
c_q(\pi_p)=0.
\]
The projection at \(\infty\) takes value \(b\) on every \(d_p\), so
\[
c_q(\pi_\infty)=b.
\]

If \(c_q\) were evaluation at a state \(u\), these coordinate measurements would force
\[
u(p)=0\quad(p\in P),\qquad u(\infty)=b.
\]
That tuple is absent from the explicitly listed states of \(A_q\). Therefore \(c_q\) is not evaluation.

Given any \(k\), choose a prime \(q\) with \(q^2+q+1>k\). Trial division finds such a prime. Then \((A_q,c_q)\) is the required finite counterexample. This proves (11) from the operation table alone.

For the Fano plane \(q=2\), \(A_q\) has 22 states. The program enumerates all 689 homomorphisms from this system to \(S\), checks the at-most-one-exception property, and checks that (12) is not evaluation. The proof then guarantees agreement on every set of at most six marks.

The homomorphism count can also be derived. The set \(T_h\) is either empty, one line, the set of all lines through one point, or all lines. If it has two lines, their intersection \(p\) forces all lines through \(p\). Any selected line not through \(p\) creates a second point with value \(b\), hence forces all lines. Conversely, each listed choice, with arbitrary 0 or \(b\) on the remaining generators, respects the displayed multiplication rules. Thus the count for general \(q\) is
\[
2^N+N2^{N-1}+N2^{N-(q+1)}+1,
\]
which gives \(128+448+112+1=689\) at \(q=2\). Values on the products are forced by values on the generators.

## 11. What the machine reduction decides on finite systems

Let \(F_n\) be the subalgebra of \(M^{M^n}\) generated by the \(n\) projections, for \(n\geq1\). Its states are exactly the \(n\)-ary term functions, including constant term functions when present. Its marks are exactly the assignments \(x\in M^n\). Indeed, evaluating a term function at \(x\) is a homomorphism, and any homomorphism is determined by its values on the generating projections. Thus an arbitrary labelling of these marks is a **total** operation \(u:M^n\to M\).

For a fixed \(k\), the following conditions on \(u\) are equivalent.

1. It is locally an evaluation on at most \(k\) marks of \(F_n\).
2. On any at most \(k\) inputs, one term function agrees with \(u\).
3. It preserves every compatible relation of arity at most \(k\).

The first equivalence follows from the description of the states. For the second, stack the chosen inputs as rows of a matrix and take the subalgebra generated by its columns. Its elements are exactly the columns of term values on these rows. Preservation puts the column of outputs in this subalgebra. Conversely, given any compatible relation and any \(n\) of its tuples as columns, an interpolating term returns another tuple in the relation.

Consequently Moore's Theorem 9.1 **does give undecidability** if the system quantifier in Q51 ranges over the \(F_n\) only. A common arity bound on these systems says exactly that the clone of term functions is finitely related. The theorem maps machines effectively to finite tables with this property precisely on halting. In particular its nonhalting instances already refute every arity using permitted finite systems. [Moore, Theorem 9.1 and §9](https://arxiv.org/pdf/1811.05056)

The same arity transfers to any retract \(A\) of \(F_n\). Write \(q:F_n\to A\), \(i:A\to F_n\) with \(qi=1_A\). For a \(k\)-locally evaluational \(c\) on \(H_A\), define \(c'(g)=c(g i)\) on \(H_{F_n}\). A state \(a\) interpolating the restricted marks gives the interpolant \(i(a)\) on the original marks. If \(c'\) is evaluation at \(t\in F_n\), then for each \(f\in H_A\) one has \(c(f)=c'(f q)=f(q(t))\). Thus \(q(t)\) decodes \(c\).

Every finite permitted system is a **quotient** of some \(F_n\), by taking a finite list of generators. A splitting \(i\) would be extra information. On generators of an arbitrary quotient the available assignments form precisely the subset of \(M^n\) satisfying the term equations of the quotient. The labelling is defined only on that subset. For example, Moore's proof of Theorem 8.16 (Claims 8.16.3–4) evaluates a total operation on auxiliary rows. For a quotient, using such a row as a mark requires checking all the defining equations. This is an actual hypothesis in an attempted transfer of the proof.

The three-element table (10) separates the two quantifiers on a single input. Its nonzero product is \(aa=b\), and every triple product is zero. The finite-degree theorem for finite nilpotent semigroups therefore gives a common bound on *all* its \(F_n\). Section 10 proves that no bound works on all its finite systems. In particular a finite system can be a quotient of a finite free system without inheriting its bound. This rules out a general converse based on finite relatedness alone. [Davey, Jackson, Pitkethly and Szabó, Theorem 3.4](https://doi.org/10.1007/s00233-011-9313-y)

### 11.1. Moore's machine tables fail Q51 on both halting outcomes

**Theorem.** For every machine \(T\) in Moore's construction and every \(k\geq1\), there is a finite subalgebra of a positive power of \(\mathbf A(T)\) with a labelling that agrees with a state on every \(k\) marks and has no global state. In particular the halting-side question about *these tables* in Moore's §9 has a negative answer. The following is a proof in this response. The operation definitions and the machine theorem are from Moore. [Moore, §§4–5 and 9](https://arxiv.org/pdf/1811.05056)

Write \((i,c)\) for an element with machine state \(i\) and content \(c\in\{0,\mathtt A,\mathtt B,\bullet,\times\}\). The ordinary contents are \(0,\mathtt A,\mathtt B\). Choose \(n=\max(3,k+1)\). For each binary word \(v\in\{\mathtt A,\mathtt B\}^n\) other than \(\mathtt A^n\), let \(g_v\) have entries \((1,v_j)\). Take the system \(U\) generated by all \(g_v\) in \(\mathbf A(T)^n\). We shall use the \(n\) generators \(e_j\) whose only \(\mathtt B\) is at \(j\) as local interpolants. The other generators constrain the homomorphisms.

**The missing state.** Every member of \(U\) has constant machine state across coordinates, by Moore's Lemma 5.3(1), and has no dot. On inputs without dots, the following list checks how a register letter \(\mathtt A\) can reach the output of each fundamental operation.

| Operation in Moore's §4 | Possible source of output content \(\mathtt A\) on these tuples |
| --- | --- |
| Meet | Both entries must already have that content. |
| Machine step \(M(x,y)\) | Only the equal-input copying case can return that content. The register-changing cases require a dot. |
| Zero-test step \(M'(x)\) | It can copy the input content. |
| Initialization \(I\), halt test \(H\), auxiliary operation \(S\) | None has output content \(\mathtt A\). |
| \(N_0(x,y,z)\) | Only \(z\) can supply the content, since the branch selecting \(y\) requires a dot. |
| \(N_\bullet(u,x,y,z)\) | Only the branch requiring equal non-cross inputs \(x=y\) can supply \(\mathtt A\), from \(x\). |
| \(P(u,v,x,y)\) | The machine states of \(u,v\) select one whole tuple \(x\) or \(y\). |

The same tables show that no operation creates a dot from dot-free inputs. For each application in the table, the positions with output \(\mathtt A\) are contained in those of **one input tuple**, or are empty. By induction, the \(\mathtt A\)-positions of every member of \(U\) lie inside those of a single generator. In particular \(g_{\mathtt A^n}\notin U\).

**What a measurement can see.** Write \(z_E\) for the tuple with machine state 1 and content \(0\) on \(E\subseteq[n]\), \(\times\) elsewhere. Put \(z=z_{[n]}=I(g_v,g_v)\). For any generators \(g_v,g_w\), coordinatewise meet and initialization give
\[
 I(z,g_v\wedge g_w)=z_{\{j:v_j=w_j\}}.
\]
Every \(E\subseteq[n]\) is such an agreement set. For a proper \(E\), take a word and its flip on the complement of \(E\). Of the \(2^n\) choices for the first word, at most two make either word forbidden. For \(E=[n]\), use the same generator twice. Consequently \(U\) contains every \(z_E\), and \(z_E\wedge z_F=z_{E\cap F}\).

Fix a mark \(h:U\to\mathbf A(T)\). A constant mark has the same value on every \(e_j\), so consider a nonconstant one. All \(h(g_v)\) have the same machine state: \(P(g_v,g_w,x,y)=x\) holds for every \(x,y\in U\), and we can choose \(h(x)\ne h(y)\). Since \(S(z_E,z_E,z_E)=z_E\), the range of \(S\) forces \(h(z_E)\) to be either \((1,0)\) or \((1,\times)\). Also \(I(g_v,z)=z\), so none of the \(h(g_v)\) is dotted.

If \(h(z)=(1,\times)\), the equality \(I(z,g_v)=z\) forces cross content for every \(h(g_v)\). Their machine states agree, so they are all equal. Suppose then that \(h(z)=(1,0)\). The same equality forces **ordinary** content for all \(h(g_v)\), leaving at most three possible images. The sets \(E\) with \(h(z_E)=(1,0)\) form a nonempty filter of the Boolean subset lattice, since \(h\) preserves meet on the masks. Write \(J\) for its least member, allowing \(J=\varnothing\). The mask equation gives
\[
 h(g_v)=h(g_w)
 \quad\Longleftrightarrow\quad h(z_{\{j:v_j=w_j\}})=(1,0)
 \quad\Longleftrightarrow\quad v|_J=w|_J .
\]
Indeed, the meet of two equal ordinary images is ordinary, while the meet of distinct ones has cross content. If \(|J|\geq2\), the generators realize all four patterns on two chosen positions of \(J\): a third position can be assigned \(\mathtt B\) to ensure the generator is allowed. This requires at least four images, a contradiction. Thus \(|J|\leq1\). In every case, at most one of the \(h(e_j)\) differs from their common majority value.

**The spurious labelling.** Assign to \(h\) that majority value. Given at most \(k\) marks, their exceptional positions occupy at most \(k<n\) indices, so one \(e_j\) realizes all their labels. On each coordinate projection the majority value is \((1,\mathtt A)\). A simultaneous interpolant would have to be the missing \(g_{\mathtt A^n}\). This proves the theorem. \(\square\)

As a finite check on the measurement argument, at \(n=3\) there are seven generators. On the branch with ordinary images in one machine state, enumerate their \(3^7\) possible colorings. Keep a coloring if equality on pairs depends only on their agreement mask and its Boolean truth value preserves intersection as meet. Exactly 21 colorings survive: three constants and six ordered choices of distinct colors for each of the three possible coordinates. These are necessary conditions on marks. The theorem quantifies over all marks directly.

The distinction in Moore's result is now visible within its own machine family. On halting inputs there is a common bound on finite free systems, while the dot-free systems above defeat every bound for Q51. A reduction from halting to the full question therefore needs a different table construction or a different use of a decision oracle.

### 11.2. Enlarging the measurement algebra in the same signature

The machine obstruction persists if \(\mathbf A(T)\) embeds into a finite positive power of a finite same-signature algebra \(L\) and the designer uses **all maps into \(L\)** as marks. This matters because extra marks can in general detect a spurious labelling. A counterexample involving only the old marks would not justify this conclusion.

Retain the systems \(U\), words \(g_v\), and masks \(z_E\) from §11.1. For a homomorphism \(h:U\to L\) define
\[
 \mathcal F_h=\{E\subseteq[n]:h(z_E)=h(z)\}.
\]
This is a filter for every \(h\). The map \(E\mapsto h(z_E)\) takes intersections to meets in the semilattice **image of the masks** and takes \([n]\) to its top. Thus \(\mathcal F_h\) has a least member \(J_h\). This uses no special form for any element of \(L\).

For \(E=\{j:v_j=w_j\}\), equality of \(h(g_v)\) and \(h(g_w)\) implies \(E\in\mathcal F_h\), by applying \(h\) to the mask equation in §11.1 and to \(I(z,g_v)=z\). For the converse, use Moore's unary term \(z_0(x)\), which outputs \((0,0)\) on ordinary contents and \((0,\times)\) otherwise (Lemma 5.3(4)). Define the term
\[
 p(a,x)=N_0(z_0(a),x,x).
\]
In \(U\), \(p(z,g_v)=g_v\). The tuple \(p(z_E,g_v)\) keeps \(g_v\) on \(E\) and has cross content and machine state 1 elsewhere. Consequently \(p(z_E,g_v)=p(z_E,g_w)\). If \(h(z_E)=h(z)\), applying \(h\) gives \(h(g_v)=h(g_w)\). All computations used these terms only on \(U\), so their values on the rest of \(L\) are immaterial. [Moore, §4 and Lemma 5.3](https://arxiv.org/pdf/1811.05056)

It follows that equality of the images of two generators is exactly agreement on \(J_h\). At least \(2^{|J_h|}-1\) different restrictions occur, because only one word is forbidden. Therefore
\[
 |J_h|\leq b=\lfloor\log_2(|L|+1)\rfloor .
\]
Choose \(n>\max(2b,kb,2)\). All \(h(e_j)\) with \(j\notin J_h\) agree. This defines a majority labelling on the entire set \(\operatorname{Hom}(U,L)\), and any \(k\) marks have a common interpolant outside the union of their \(J_h\)'s.

Finally, fix separating maps \(s_\ell:\mathbf A(T)\to L\) from the given embedding. The system \(U\) embeds into a positive power of \(L\) by flattening. At the marks \(s_\ell\pi_j\) the majority reading is \(s_\ell(1,\mathtt A)\). A global state would therefore have value \((1,\mathtt A)\) in every coordinate, since the \(s_\ell\) separate the machine algebra. Section 11.1 proves that this state is absent. This establishes failure at every finite arity for every such \(L\).

In particular there is no transformation from Moore's machine tables to positive halting instances simply by placing the machine algebra in the finite subpowers of a larger algebra of the same signature. An expansion by new source operations changes the systems and the marks and requires a separate proof.

### 11.2a. Even the one-generator free algebra carries the machine obstruction

Let \(M=\mathbf A(T)\) be any of Moore's machine tables and \(F_1\) its algebra of unary term functions. **Every finite same-signature \(L\) for which \(F_1\) embeds into a finite positive power of \(L\) fails Q51.** In particular this holds for every positive-rank finite free algebra of \(\operatorname{Var}(M)\), and for every finite algebra with exactly the same *one-variable identities* as \(M\). It suffices that \(L\) generate the same variety; \(M\) itself need not be shown to embed into a power of \(L\).

The following computations use Moore's \(z_i\) from Lemma 5.3(4), giving \((i,0)\) on ordinary inputs and \((i,\times)\) elsewhere. Define three unary terms
\[
 \chi=z_1(z_0(x)\wedge z_1(x)),\qquad
 a=P(x,z_1(x),N_0(z_0(x),x,x),\chi),\qquad b=I(\chi,a).
\]
The two inputs of the meet in \(\chi\) have different machine states, so \(\chi\) is constantly \((1,\times)\). Put \(W=\{(1,0),(1,\mathtt A),(1,\mathtt B)\}\). On \(W\), \(a(x)=x\) and \(b(x)=(1,0)\). Outside \(W\) both are \((1,\times)\): the state comparison rejects other states, and \(N_0\) with first argument \((0,\times)\) returns cross content on the remaining inputs of state 1. Thus \(a,b\) in \(F_1\) have the same ordinary support and have distinct ordinary values at \((1,\mathtt A)\). [Moore, §4 and Lemma 5.3](https://arxiv.org/pdf/1811.05056)

In \(F_1^n\), \(n\ge3\), generate \(U\) from the words \(g_v\) in \(a,b\) other than \(a^n\). Here \(v\) is a word in two formal letters. The state \(a^n\) is absent from \(U\). Indeed evaluation at \((1,\mathtt A)\) sends the generating words to dot-free words of state 1 in the two contents \(\mathtt A,0\), each omitting \(\mathtt A\) somewhere. The operation check of §11.1 shows that the \(\mathtt A\)-positions of any resulting tuple lie among the \(\mathtt A\)-positions of one generator. That argument only requires the other letter to be dot-free and different from \(\mathtt A\).

For clarity, identify entries in \(F_1^n\) with values at \((i,x)\), \(i\in[n]\), \(x\in M\). The tuple \(z=I(g_v,g_v)\) is independent of \(v\). For each agreement set \(E=\{i:v_i=w_i\}\), define \(z_E=I(z,g_v\wedge g_w)\). All \(E\) occur by the same two-word construction as in §11.1. These masks have state 1 and have ordinary content \(0\) exactly at
\[
       \{(i,x): x\in W\ \text{and}\ (i\in E\ \text{or}\ a(x)=b(x))\}.
\]
Elsewhere their content is cross. Consequently \(z=z_{[n]}\), \(I(z,g_v)=z\), and meet of masks is intersection of index sets. With \(p(t,y)=N_0(z_0(t),y,y)\) one has
\[
       p(z,g_v)=g_v,\qquad p(z_E,g_v)=p(z_E,g_w).
\]
The second identity keeps equal readings at ordinary mask positions and gives the same cross at every other position. In particular the possible equality \(a(x)=b(x)\) on some assignments causes no spurious distinction.

For every \(h:U\to L\), the sets \(E\) with \(h(z_E)=h(z)\) form a principal filter, with least member \(J_h\). The mask equation gives \(h(z_E)=h(z)\) whenever \(h(g_v)=h(g_w)\); the two identities for \(p\) give the converse. Thus two generator images coincide exactly when the words agree on \(J_h\). At least \(2^{|J_h|}-1\) restrictions occur, giving \(|J_h|\le b_L=\lfloor\log_2(|L|+1)\rfloor\). For \(n>\max(2,kb_L,2b_L)\), assign each mark the common reading on the words having their unique \(b\) at an index outside \(J_h\). This is their majority reading. Any \(k\) marks use at most \(kb_L\) exceptional indices, so have a common realizing word. For an embedding \(F_1\hookrightarrow L^t\) with components \(s_\ell\), the marks \(s_\ell\pi_i\) have majority value \(s_\ell(a)\). They force any global state to be \(a^n\), already excluded. Also \(U\) is a permitted system via this embedding. This proves the theorem at every \(k\).

For the free-algebra consequence, a unary term function embeds in each \(F_r\), \(r\ge1\), by using only the first variable. For the identity consequence, \(F_1\) is the algebra of formal one-variable terms modulo their identities on \(M\). Equality of these identities gives \(F_1\cong F_1(L)\le L^{|L|}\). This rules out using a different finite generator of the machine variety to turn the halting result about free systems into a positive Q51 instance. It also applies to any candidate \(L\) passing the finite embedding test of §6.1 on \(F_1\).

**Finite test using just one evaluation quotient.** Set \(x_*=(1,\mathtt A)\), let \(B\) be the subalgebra of \(M\) it generates, and let \(\epsilon:F_1\to B\) be evaluation at \(x_*\). Compute all homomorphisms \(F_1\to L\). If for each \(u,v\in F_1\) with \(\epsilon(u)\ne\epsilon(v)\) some such homomorphism distinguishes \(u,v\), the same negative conclusion holds. Indeed let \(K\) be the joint image of \(F_1\) under all those homomorphisms. The test says exactly that \(\epsilon\) factors through \(K\to B\). The set of homomorphisms is nonempty on success because \(\epsilon(a)\ne\epsilon(b)\). Repeat the construction with the images of the two generators \(a,b\) in \(K\). All mask identities hold there as homomorphic images of the corresponding identities in \(F_1^n\). The missing state is still absent by applying \(K\to B\) at each coordinate. Since \(K\) embeds in a positive power of \(L\), its coordinates give the separating marks in the final step.

In particular take any finite \(L\) whose generated variety lies between \(\operatorname{Var}(B)\) and \(\operatorname{Var}(M)\), inclusively. The natural generator-preserving quotient \(F_1(M)\to F_1(L)\) exists since every identity of \(M\) holds on \(L\). The assignment of its free generator to \(x_*\) defines \(F_1(L)\to B\) since \(B\in\operatorname{Var}(L)\). Their composite is \(\epsilon\), and \(F_1(L)\le L^{|L|}\). This establishes failure on the whole indicated interval of varieties, independently of the machine's computation.

### 11.2b. Why adding an ordinary majority still fails on halting machines

Here is an effective change of the finite tables for which the nonhalting obstruction survives but the missing states in §§11.1 and 11.2a are present. Add one ternary operation \(J\) to Moore's \(M=\mathbf A(T)\). Its output has the machine state of the first input. If all three inputs are ordinary and have the same machine state, return their majority content when it exists, and the first content if the three differ. In all other cases return cross content. Denote the resulting finite table by \(M^+\).

**Nonhalting theorem.** If \(T\) does not halt with capacity \(n-1\), \(n\ge3\), then compatible incidences through arity \(n-1\) fail on \(M^+\), already on a finite free system. In particular nonhalting implies failure at every arity.

Use Moore's standard \(n\) generators \(\sigma_i\), with state 1, a dot at \(i\) and zero elsewhere, and let \(S_n\) be the subalgebra they generate in the *original* tables. Say a tuple is clean if it has no cross, and synchronized if all its entries have the same machine state. Moore's Lemma 5.11 and Corollary 5.13 imply under the capacity hypothesis that \(S_n\) contains no all-ordinary tuple and no halting vector. It is computational: its tuples are synchronized and have at most one dot. Define \(R_n\) as the union of the clean members of \(S_n\) and **all** synchronized tuples with at most one dot and at least one cross. This enlargement allows the new operation to produce arbitrary ordinary values at some coordinates of a tuple with a cross. [Moore, §§4–6](https://arxiv.org/pdf/1811.05056)

We check closure of \(R_n\). Each original operation preserves synchronization. Meet, \(M,M',H,S\) are cross-absorbing in each argument (Moore's Lemma 5.3). A clean output of one of these operations therefore uses only clean inputs and lies in \(S_n\). An output with a cross has at most one dot: for meet the dot must be common to both entries, for \(M\) it must come from the second input, for \(M'\) it must come from its only input, and \(H,S\) return no dot.

* \(I\) places dots exactly at the dots of its first argument. A clean result with one dot is a generator \(\sigma_i\). A clean result without a dot would require its second input to be all ordinary, impossible in \(R_n\).
* \(N_0\) can output a dot only from its second argument. Clean output requires every entry of the first argument to be \((0,0)\) or \((0,\bullet)\). This would be an all-ordinary tuple or a halting vector in \(R_n\), which contains neither.
* In \(N_\bullet(u,x,y,z)\), a clean output requires \(x,y,z\) to have the same machine state. Away from the at most one dot position of \(u\), a clean output must have \(x=y\) with non-cross content and agrees with both there. At the exceptional position any non-cross output is either the value of \(x\) or that of \(y\), including the case selecting \(z\). Thus a clean output equals a whole clean input \(x\) or \(y\) and belongs to \(S_n\). In an output with a cross, a dot outside the exceptional position requires both \(x\) and \(y\) to have their sole dot there. In that case neither can supply a second dot at the exceptional position. The output always has at most one dot.
* \(P\) chooses one whole input on synchronized tuples. The new \(J\) never outputs a dot and produces a cross wherever any argument has a dot or a cross. Every tuple in \(R_n\) has at least one such coordinate. Hence \(J\) returns a synchronized tuple with a cross.

It follows that \(R_n\) is \(M^+\)-compatible, contains every \(\sigma_i\), and contains no all-ordinary tuple. If the term clone of \(M^+\) were determined by its compatible relations through arity \(n-1\), the finite-domain polymorphism theorem would express \(R_n\) as a coordinate projection of an intersection of permuted products of such relations and equalities. Every factor in this expression is compatible with the original \(M\) as well. Moore's Lemma 6.2 applies to **any** such expression whose output contains all \(\sigma_i\), forcing an all-ordinary tuple in its output. This contradicts the definition of \(R_n\). Thus the arity bound fails on the free systems by §11 and hence fails for Q51. The argument uses the capacity assumption only for the original \(S_n\); it does not assume that \(S_n\) is closed under \(J\). [Moore, Theorem 6.1 and Lemma 6.2](https://arxiv.org/pdf/1811.05056)

**What changes on the halting side.** In the punctured ordinary cube of §11.1, \(J(e_i,e_j,e_\ell)\) for three distinct indices is exactly the all-\(\mathtt A\) tuple. For the unary-term construction of §11.2a, all letters are ordinary with state 1 on \(W\) and all are the same cross off \(W\). The same operation on three single-exception words therefore gives \(a^n\) as a unary-term tuple as well. In those two constructions every state forced by the coordinate marks in the lower-bound argument is now present. The calculation concerns these specific states. The following system tests the halting implication with a further coordinate.

**A finite counterexample to the halting implication.** Append one coordinate \(*\) to the punctured cube. For every word \(v\) in the two ordinary letters \(\mathtt A,\mathtt B\), other than \(\mathtt A^n\), take a generator \(g_v\) with those \(n\) entries at state 1 and entry \((1,\bullet)\) at \(*\). Let \(V\) be the system they generate under *all* the expanded operations. Write \(e_i\) for the word with a single \(\mathtt B\) at \(i\). Take \(n>\max(2,k)\).

All system tuples are synchronized and have no dots in their first \(n\) positions. At \(*\), the subset consisting of all crosses and the single dot \((1,\bullet)\) is closed. Indeed \(M\) needs an ordinary input to produce a dot or produce an ordinary value from a dotted input. \(M'\) cannot move the state-1 dot because the first instruction is an increment, as required in Moore's machine normalization. \(H\) requires a halting-state dot or zero to return an ordinary value, and \(S\) requires \((1,0)\). Meet, \(I,N_0,N_\bullet,P\) on this subset can only return a cross or the stated dot, by their defining cases. The added \(J\) returns a cross there. [Moore, §§2 and 4](https://arxiv.org/pdf/1811.05056)

For any tuple of \(V\) still having the dot at \(*\), its \(\mathtt A\)-positions among the first \(n\) coordinates lie in those of one generator. To induct, meet retaining the dot has dotted inputs and can only reduce their \(\mathtt A\)-positions. The operations \(M,M',H,S,N_0,J\) cannot return the dot at \(*\) on the stated subset. Initialization has no \(\mathtt A\)-positions. The operation \(P\) selects one whole tuple. Finally \(N_\bullet(u,x,y,z)\) returning the dot there must take that value from \(x\) or \(y\), even when its formula returns \(z\), since that branch requires \(z\in\{x,y\}\). At each of the data positions \(u\) is dot-free, so output \(\mathtt A\) requires \(x=y\) with that content. Choose the dotted input among \(x,y\) and apply induction to it. In particular the tuple with \(n\) copies of \((1,\mathtt A)\) and \((1,\bullet)\) at \(*\) is missing.

To see what *all* marks on \(V\) can read, use the original unary term \(\eta(x)=N_0(z_0(x),x,x)\), which sends a dot to the cross of the same state and fixes every nondotted input. The words \(g'_v=\eta(g_v)\) have precisely the original ordinary data and a common cross at \(*\). For a mark \(h:V\to M^+\), all \(h(g_v)\) have one machine state, since \(P(g_v,g_w,x,y)=x\) for every \(x,y\in V\) and one can choose unequal images if \(h\) is nonconstant. Also \(I(g_v,e_1)\) is independent of \(v\): it is ordinary zero at each data position and dotted at \(*\). Since \(I\) returns a dot exactly when its first argument is dotted, either all \(h(g_v)\) are dotted or none are. In the first case the common machine state makes them equal. In the second case \(h(g_v)=h(g'_v)\).

Here is the mask calculation on those latter words. Each \(I(g'_v,g'_v)=z\) has zero content in the data and cross at \(*\). For every agreement set \(E\subseteq[n]\), the word \(z_E=I(z,g'_v\wedge g'_w)\) is zero on \(E\) and cross on the complement and at \(*\). These masks have state 1, satisfy \(S(z_E,z_E,z_E)=z_E\), and meet by intersection. Thus \(h(z_E)\) is \((1,0)\) or \((1,\times)\). If \(h(z)\) is cross, \(I(z,g'_v)=z\) forces all \(h(g'_v)\) to be cross, with the same machine state. If \(h(z)=(1,0)\), the same equality forces all \(h(g'_v)\) to be ordinary. As in §11.1 the mask equation says that equality of those images is exactly agreement on the least member \(J_h\) of the filter \(\{E:h(z_E)=(1,0)\}\). Two selected positions would require four images among the three ordinary values in one state, so \(|J_h|\le1\). Every mark therefore has at most one exceptional reading on the \(e_i\).

Give each mark its majority reading on the \(e_i\). This labelling passes all \(k\)-local checks. The data-coordinate marks force \((1,\mathtt A)\) everywhere in the data, and the last coordinate mark forces \((1,\bullet)\). The induction excludes that state. Hence **every \(M^+\) fails Q51**, including on halting machines. The argument also works with any collection of additional positive-arity operations which preserve synchronization, send dot-free inputs to dot-free outputs, and output a cross on inputs from \(\{(1,\bullet)\}\cup X\), where \(X\) is the set of crosses. For this generalization the mask and measurement calculations only use the original operations, while each added operation is covered by the induction case in which the last coordinate loses its dot. These are sufficient hypotheses for the obstruction; other changes of table would require their own analysis.

**A decidable obstruction to the entire reduction strategy using \(R_n\).** There is a second test which also applies when an added operation preserves a dot on constant dotted input. Write \(V_n^0\) for all synchronized, dot-free \(n\)-tuples with at least one cross. If a finite expansion \(L\) of the machine table preserves \(V_n^0\) for every \(n\ge3\), then it fails Q51. Moreover, that preservation hypothesis is decidable from its tables.

For the obstruction take \(V_n^0\) itself as system, \(n>\max(2,k)\), and put \(e_i=(1,\mathtt A)\) in every position except \(i\), where it is \((1,\times)\). There is no all-\(\mathtt A\) state. For each proper \(E\subsetneq[n]\) there is a mask \(z_E\) at state 1, zero on \(E\) and cross elsewhere. A mark \(h:V_n^0\to L\) sends these masks to \((1,0)\) or \((1,\times)\), by their fixed-point identity for \(S\). Every state-1 input has an image in one common machine state, by \(P\) as in §11.1. If all masks map to cross, the identities
\[
       I(z_{E_i},e_i)=I(e_i,z_{E_i})=z_{E_i},
          \qquad E_i=[n]\setminus\{i\},
\]
rule out both ordinary and dotted content for \(h(e_i)\). Thus their images all coincide.

Otherwise the proper sets whose masks map to zero are closed under intersection and upward among proper sets. Let \(J_h\) be the least one. Form the \(2^{|J_h|}\) words which use the two ordinary register letters on \(J_h\) and cross elsewhere. Their images are all ordinary because \(I(z_{J_h},w)=z_{J_h}\). Distinct words must have distinct images: applying \(I(z_{J_h},w\wedge w')\) gives the mask of a strict subset of \(J_h\) when \(w\ne w'\), while equal images would map that mask to \((1,0)\). Since the images share one state, there are only three ordinary possibilities and \(|J_h|\le1\). For each \(i\notin J_h\) the masks \(z_{E_i}\) and \(z_{J_h}\) have the same image. Now \(p(z_{E_i},e_i)=e_i\), whereas \(p(z_{J_h},e_i)\) is the same word for every such \(i\), with \(\mathtt A\) just on \(J_h\). Hence \(h(e_i)\) has at most one exception. Majority labelling again gives local agreement at \(k\), and the coordinate marks refute global agreement. Unlike the earlier punctured cubes, this system contains no word with full ordinary support in *any* register colouring.

For the finite test, fix a positive-arity table \(f\) of arity \(r\) and an input list of machine states. Enumerate all dot-free scalar rows with those states. Check the following conditions.

1. The output is always dot-free and its machine state is constant on this enumeration.
2. There is some argument position which is ordinary on **every** enumerated row with ordinary output.

If both hold at every state list, applying \(f\) to \(r\) tuples of \(V_n^0\) gives a synchronized dot-free result whose ordinary support is contained in that of the argument selected by test 2. Conversely, a dot or two differing output states can be witnessed by one or two rows, appending the all-cross input row at the same states so that each argument has a cross. Failure of test 2 gives for each argument a row with a cross there and ordinary output. Taking these \(r\) rows makes the output all ordinary. Repetition pads any witness to every dimension at least \(\max(3,r)\). Thus preservation at unboundedly many dimensions suffices, and testing all basic tables decides it. A nullary table preserves the family exactly when its value is cross. The ordinary-majority expansion passes the test: \(J\) requires all arguments ordinary for ordinary output. For the original operations the dot-free cases give respectively a necessary ordinary argument for each ordinary output: meet needs both arguments, the two machine steps copy an ordinary input, initialization needs its second input, the halt test its only input, and the auxiliary operation \(S\) its first input. On such tuples \(N_0\) can only select its third input for ordinary output, \(N_\bullet\) requires equality of its second and third inputs, and \(P\) selects one argument according to the machine states.

In fact there is **no** computable family of expansions of these tables for which \(R_n\) is compatible in unbounded dimensions on every nonhalting machine and every halting machine yields a positive Q51 table. To prove this, even the dot-free scalar condition follows from preservation of \(R_n\) in unbounded dimensions. For any dot-free scalar input row to an added operation, take that row twice and append a row of crosses of the same respective input states. Pad by repeating the last row up to an available \(n\ge3\). Each argument tuple is synchronized and has a cross and no dots, so belongs to \(R_n\). If the scalar output under test were dotted, the output tuple would have at least two dots, which \(R_n\) forbids. For a nullary operation a constant dotted tuple likewise has too many dots. Hence on these machines the operations preserve dot-free inputs. Since \(V_n^0\subset R_n\), preservation of \(R_n\) now forces dot-free outputs on \(V_n^0\) to be synchronized and to have a cross. The finite test for \(V_n^0\) therefore accepts on every nonhalting machine, and it must reject on every positive Q51 table by the obstruction. Running it on the computed expansion would decide halting. This argument concerns the enlarged relations \(R_n\). Other witnesses, including the original computational subalgebras \(S_n\), need separate analysis.

### 11.3. When projection of a finite system gives a product or a unique extension

A finite relational basis for the term clone describes compatible relations by primitive positive formulas. A projection in such a formula can have several witnesses for the same visible tuple, whereas §4 permits bijective projections. Results about classes where ordinary and unique existential quantification agree address precisely this distinction. In particular, Lagerkvist and Nordh prove a sufficient condition using coordinates that are either determined by the others or completely unrestricted, and apply it to the prime-order affine heap. Here is a direct finite-table criterion for Q51 which allows different unary subalgebras as coordinate ranges and gives an explicit incidence bound without needing a relational basis for the term clone. [Lagerkvist and Nordh, Lemma 14 and Theorem 15](https://drops.dagstuhl.de/storage/00lipics/lipics-vol138-mfcs2019/LIPIcs.MFCS.2019.36/LIPIcs.MFCS.2019.36.pdf)

Suppose \(M\) has a Mal'cev term \(m\), meaning \(m(x,y,y)=m(y,y,x)=x\). Let \(s\) be the number of distinct non-singleton subalgebras of \(M\), including \(M\) if nontrivial. Put \(K=\max(4,s+2)\).

**Product bound for arbitrary finite Mal'cev algebras.** Arity \(K\) suffices on every finite nonempty product \(T=\prod_{i=1}^n B_i\) of subalgebras \(B_i\le M\), and on every retract of such a product. Take a \(K\)-local labelling \(c\) of the marks of \(T\). The coordinate marks into \(M\) prescribe \(a_i=c(\pi_i)\in B_i\). We show that \(a=(a_i)_i\) realizes \(c\).

For each distinct non-singleton factor appearing, choose one reference coordinate of that type. For \(I\subseteq[n]\), let \(r_I:T\to T\) keep coordinates in \(I\). Reset each other non-singleton coordinate to its reference coordinate value, and leave singleton coordinates at their sole value. These are homomorphisms: coordinate copying takes place between identical subalgebras, and the sole value of a singleton subalgebra is preserved by all basic operations, including any constants. For any mark \(h:T\to M\), define \(h_I=h r_I\). Both \(h_\varnothing\) and \(h_{\{i\}}\) depend on at most \(s+1\) coordinates. For each of these marks, a local interpolant for it together with the relevant coordinate marks must match \(a\) at those coordinates. Its labelling is therefore its value at \(a\).

If \(i\notin I\), then pointwise on \(T\)
\[
 h_{I\cup\{i\}}=m(h_I,h_\varnothing,h_{\{i\}}).
\]
Before applying \(h\), this holds in each factor by the two Mal'cev identities. All four functions are marks. Agreement on those four marks forces the same identity on their labels, whether or not \(m\) is itself a compatible operation into \(M\). Induction from \(I=\varnothing\) now gives \(c(h)=h(a)\). The proof for a retract uses the two maps and the pullback argument of §11, which applies to any system on which arity \(K\) suffices.

**A finite test that makes the bound apply to every system.** Suppose in addition every non-singleton subalgebra of \(M\) is simple, meaning it has only the equality and universal congruences. Take a system \(U\le M^n\) and view it as a subdirect relation \(U\le A\times B\), where \(A\) is its projection on the first \(n-1\) coordinates and \(B\le M\) its last coordinate range. For \(n>1\) define \(b\sim b'\) on \(B\) when some fibre of \(U\to A\) contains both. The following rectangularity property holds:
\[
 (a,b),(a',b),(a',b')\in U\quad\Longrightarrow\quad(a,b')\in U .
\]
Apply \(m\) coordinatewise to the three displayed inputs. Thus intersecting fibres coincide, and \(\sim\) is the equivalence whose classes are those fibres. This equivalence is compatible: apply each basic operation to pairs in common fibres, using the same list of first coordinates on the two sides. Hence it is a congruence on \(B\).

If \(\sim\) is equality, projection \(U\to A\) is bijective, hence is an isomorphism of the given algebras. If \(\sim\) is universal, \(U=A\times B\). These alternatives include singleton \(B\). By induction on \(n\), each permitted system is isomorphic to a product of unary subalgebras, starting with its first coordinate range. Conversely, if any \(B\le M\) has a nontrivial proper congruence \(\theta\), the system \(\theta\le M^2\) exhibits a projection with a multivalued fibre and without independent choice over all of \(B\). Thus simplicity is exactly the condition for this particular elimination of an arbitrary coordinate to always have one of the two stated forms.

Both hypotheses are decidable: enumerate ternary term tables to test for \(m\), then enumerate unary subalgebras and all equivalence relations on each and test compatibility. On passing inputs, output \(\mathcal C_K(M)\), and use §7 if the least sufficient arity is requested. For example, every finite-table expansion having the heap \(x-y+z\) of a group of prime order as a term passes. A nonempty heap subalgebra is a coset of a subgroup, as one sees by taking a chosen element as origin; only singleton and full cosets occur. A heap congruence corresponds to a subgroup by translation of its identity class, so the full group is simple. Further operations can only restrict the subalgebras and congruences. Here \(s=1\), giving arity four for every such expansion, including non-affine additional operations. The term test and the subalgebra argument apply on carriers of any size. For a general Mal'cev input, the product bound still holds, but a proper nontrivial fibre congruence prevents this proof from reducing all systems to products.

### 11.4. The undecidable near-unanimity problem on a subset gives only negative Q51 tables in Maróti's construction

Maróti's Theorem 2.2 starts with genuine finite tables. For its machine algebra, a term satisfying the near-unanimity identities on the carrier with two specified elements excluded exists exactly on halting. Section 9 uses a near-unanimity term on the *whole* carrier. In fact **all of Maróti's machine algebras fail Q51**, including the halting ones. The following finite-system obstruction proves this, and applies after changing the measurement algebra in the same signature. [Maróti, Theorem 2.2, Definition 2.7 and Lemma 2.9](https://www.math.u-szeged.hu/~mmaroti/pdf/2007%20On%20the%20%28un%29decidability%20of%20a%20near-unanimity%20term.pdf)

**A finite certificate.** Let \(D\) be a finite algebra. Suppose that \(U\subsetneq V\le D\) are nonempty subalgebras and that for each positive-arity basic operation on \(V\) there is an argument position at which membership in \(U\) forces the output into \(U\). Any named constant belongs to \(U\). Choose \(w\in U\) and three distinct \(a,b,c\in V\setminus U\). Assume a ternary term \(m\) has the following table on \(\{w,a,b,c\}\): an input containing \(w\) has output \(w\); on the three other letters, \(m\) gives the repeated value if one exists and \(w\) if all differ. These hypotheses can be tested by enumerating subsets, positions, elements and ternary term tables. Then every finite same-signature \(L\) admitting an embedding \(D\hookrightarrow L^t\) for some positive \(t\) fails Q51.

For each \(n\ge3\) use the system
\[
       A_n=\{x\in V^n:x_i\in U\text{ for some }i\}.
\]
For a basic operation apply the forcing-position hypothesis to the argument tuple in that position and to a coordinate where it lies in \(U\). This proves closure, including for constants. The word \(a^n\) is absent. For \(E\subsetneq[n]\) let \(z_E\) have \(a\) on \(E\) and \(w\) elsewhere. The term \(H(x,y)=m(x,x,y)\) gives \(H(z_E,z_F)=z_{E\cap F}\). The designated interpolants are \(e_i=z_{[n]\setminus\{i\}}\).

Fix any mark \(h:A_n\to L\). The set \(Y=\{h(z_E):E\subsetneq[n]\}\) is a meet semilattice under \(H\), since it is a homomorphic image of the intersection semilattice. For \(s\in Y\), the sets \(E\) with \(s\le h(z_E)\) form a nonempty filter among proper subsets. Its least member \(J_s\) exists by finite intersection. In fact \(h(z_{J_s})=s\): choose \(E\) mapping to \(s\) and use \(J_s\subseteq E\).

To bound \(|J_s|\), let \(v\) range over words in \(a,b\) on \(J_s\), extended by \(w\) outside. All such words are states since \(J_s\) is proper. Let \(q\) have \(c\) on \(J_s\) and \(w\) elsewhere. For two words \(v,v'\) let \(E\) be their agreement positions *inside* \(J_s\). The identity
\[
           H(z_{J_s},m(v,v',q))=z_E
\]
holds coordinatewise. On distinct letters the inner term sees all three colours. On equal letters it returns that letter, and the outer term returns \(a\). If \(h(v)=h(v')\), substituting \(v\) for \(v'\) inside the term shows \(h(z_E)=h(z_{J_s})=s\). Minimality of \(J_s\) forces \(E=J_s\). Consequently all \(2^{|J_s|}\) words have different images in \(L\).

The union \(J_h=\bigcup_{s\in Y}J_s\) has size at most \(B=|L|\lfloor\log_2 |L|\rfloor\). Whenever \(i\notin J_h\), \(h(e_i)\) dominates every member of \(Y\), so all these \(h(e_i)\) are the same. Take \(n>\max(2,2B,kB)\) and label every mark by its majority reading on \(e_1,\ldots,e_n\). Every \(k\) marks have a common interpolant outside the union of their exception sets. The embedding \(D\hookrightarrow L^t\) makes \(A_n\) a permitted system for \(L\). Composing its coordinate restrictions with the component maps of the embedding gives marks whose majority values are those of \(a\) in each coordinate. They force the absent word \(a^n\). This yields a counterexample for every \(k\).

**Application to the published tables.** Use \(D=V=\mathbf A(\mathcal M)\) and \(U=\{w\}\) in Maróti's notation. Every basic operation has a \(w\)-absorbing argument: all arguments work for \(I,F_i,G_i,H_i\), and the last argument works for the four-argument operation \(M\). There are no constants. Take three distinct elements in the state-register set \(S\times\{0,A,B,1\}\), which excludes the special values \(p,r,w\). The term \(m(x,y,z)=M(x,x,y,z)\) has exactly the required four-element table. Its last three arguments give the ordinary majority case on those letters, and return \(w\) if one is \(w\) or all three differ. No machine step is used in the certificate. Thus even a promise that the input has this explicit obstruction leaves Maróti's separate subset near-unanimity problem undecidable. Its positive halting implication provides no positive Q51 inputs.

## 12. A complete unary decision from ternary term tables

For each carrier element \(v\), form the ternary table
\[
s_v(x,y,z)=\begin{cases}y&x=v,\\z&x\ne v.\end{cases}
\]
The name \(v\) specifies a test table externally. No constant for \(v\) is added to the signature.

**Theorem.** Unary incidences suffice for \(M\) exactly when each \(s_v\) belongs to \(F_3\). In particular the single finite system \(F_3\) detects every failure of the unary bound.

**Proof.** On any one input, \(s_v\) agrees with either the second or the third projection. It is therefore a unary-locally evaluational labelling of the marks of \(F_3\). If the bound works even on this one system, evaluation globalizes this labelling to a ternary term function.

Conversely, suppose the selector tables are terms. Fix a finite system \(A\) and a labelling \(c\) passing the unary tests. For each mark \(f\) choose \(a_f\in A\) with \(f(a_f)=c(f)\). List the states of \(A\) as \(b_1,\ldots,b_n\). A mark is identified by its vector of readings on this list. Build a finite decision tree that inspects the vector one coordinate at a time and at its leaf returns \(a_f\) for the identified mark. Unused leaves may return an arbitrary state. At a node inspecting \(b_j\), implement a branch on the value \(v\) by applying the term \(s_v\) in \(A\) to \(b_j\) and the two child states. A sequence of these binary tests implements the branches for all carrier values. Every mark preserves the terms, so its reading of the root state equals its reading of its own leaf, namely \(c(f)\). This proves the claim. \(\square\)

Computing \(F_3\) is finite closure on tables, so membership of all these selectors is decidable. Failure returns the missing selector as a spurious labelling of an explicit system. Success returns all unary subalgebras as the vocabulary. In clone terminology this case is semi-primality (for a nontrivial carrier). Indeed a total operation preserving unary subalgebras has its value at each input in the subalgebra generated by that input. It is unary-locally a term on its free system and hence globally a term by the theorem. The converse follows since each selector preserves every subalgebra. [Kurz, Poiger and Teheux, definition of semi-primality](https://www.sciencedirect.com/science/article/pii/S0022404923002074)

## 13. Binary tests on powers and extraction of the least arity

**Power law.** For the ordinary coordinatewise direct power, all \(d\geq1\), and all \(r\geq2\),
\[
\operatorname{Good}(M^d,r)\quad\Longleftrightarrow\quad\operatorname{Good}(M,dr).
\]

**Proof.** The permitted finite systems for the two models coincide. Flattening embeds any subpower of \(M^d\) in a power of \(M\), and the diagonal embedding in the other direction sends every subpower of \(M\) into a power of \(M^d\). For the same system \(A\), the new marks are ordered blocks \(H_A^d\) of old marks. Each state reads a block componentwise.

Let \(C:H_A^d\to M^d\) be \(r\)-locally an evaluation. Define \(c(f)\) as the first component of \(C(f,\ldots,f)\). For any block with entry \(f\) at position \(j\), interpolate that block and the constant block of \(f\) by a single state. Its reading forces position \(j\) to equal \(c(f)\). This uses \(r\geq2\), also covering identical blocks by the one-block test. Thus \(C\) is the componentwise extension of \(c\). Group any at most \(dr\) old marks into at most \(r\) blocks, padding by repetitions. Local evaluation of \(C\) yields local evaluation of \(c\) on that set. The empty set needs no test. Conversely, any \(dr\)-locally evaluational \(c\) extends componentwise to an \(r\)-locally evaluational \(C\). Either labelling is a global evaluation precisely when the other is, by restriction to constant blocks. \(\square\)

There are two computational consequences.

- **Verification of a specified arity reduces to a binary test on one finite table.** Given \(M,k\), take \(d=\lceil k/2\rceil\). Use the finite test of §7 to determine whether \(\mathcal C_k(M)\) entails every member of \(\mathcal C_{2d}(M)\). If it fails, the test itself supplies a finite counterexample to \(k\). If it passes, \(k\) and \(2d\) accept the same labellings on every system, so the remaining question is exactly \(\operatorname{Good}(M^d,2)\). To express this as a many-one reduction, send a failed preliminary test to the two-element empty-signature table, a fixed binary *no* instance by §8. The reverse reduction uses \(k=2\).
- **Extraction and fixed-bound verification are equivalent on the promise of existence.** A verifier on that promise lets one search for the first successful \(k\). Conversely, an extractor on that promise gives a finite successful vocabulary \(V\). The finite entailment test of §7 then decides any proposed \(k\) by testing \(\mathcal C_k(M)\) against each member of \(V\). In particular any effective extraction of *some* successful vocabulary computes the *least* successful arity. For binary verification on the powers in the first reduction the existence promise is preserved by the power law and monotonicity.

Without a promise, existence itself is equivalent to \(\exists d\geq1\ \operatorname{Good}(M^d,2)\). This gives a concrete family on which binary verification would suffice for positive search. A terminating negative decision still requires control of every exponent.

### 13.1. Reducing the general question to one binary and one unary operation

There is a uniform transformation of finite tables \(M\mapsto B\) with a fixed two-operation signature such that
\[
                 \operatorname{Good}(B,k)=\operatorname{Good}(M,k)
                 \qquad(k\geq1).
\]
This also reduces vocabulary extraction: a vocabulary for either algebra yields one for the other at the same arity bound. In particular, a decision-and-extraction algorithm for this restricted input signature would solve Q51 in full.

**The tables.** Number the source operations \(f_0,\ldots,f_{s-1}\), with respective arities \(a_j\). Let \(d\) be the maximum of \(2,s\) and all \(a_j\). The new carrier is \(M^d\), with indices \(0,\ldots,d-1\). Write \(\rho\) for left cyclic shift and \(w(x,y)=(x_0,y_1,\ldots,y_{d-1})\). The one binary operation is
\[
                b(x,y)=\rho(w(x,y)).
\]
The unary operation \(u\) evaluates all the original tables in their assigned slots:
\[
 u(x)_j=
 \begin{cases}
 f_j(x_0,\ldots,x_{a_j-1}) & j<s,\\
 x_0 & j\geq s.
 \end{cases}
\]
A nullary \(f_j\) writes its value regardless of \(x\). These formulas compute both total tables, including for the empty source signature.

**All finite systems.** Take any nonempty \(U\le B^m\), \(m\geq1\), and transpose coordinates to regard its elements as \(d\) columns in \(M^m\). The terms \(b(x,x)\) and \(\rho^{d-1}b(x,y)\) give \(\rho(x)\) and \(w(x,y)\), respectively. Conjugating \(w\) by shifts lets one replace any chosen column of one element by the same column of another. Shift makes the column projections of \(U\) all the same set \(T\). Independent replacements now give \(U=T^d\). For each \(j<s\), supply any \(a_j\) columns from \(T\) in the argument positions and read column \(j\) of \(u\). It belongs to \(T\). If \(a_j=0\), this puts the constant column in \(T\) as well. Hence \(T\le M^m\). Conversely every nonempty \(T\le M^m\) gives precisely such a system \(T^d\le B^m\).

**All measurements.** Let \(h:T^d\to B\) preserve the two new operations. For \(t\in T\), the diagonal block \(\Delta t=(t,\ldots,t)\) is fixed by \(\rho\), so \(h(\Delta t)=\Delta f(t)\) for a unique function \(f:T\to M\). The block \((t_0,\ldots,t_{d-1})\) can be assembled from the \(\Delta t_j\) by the column replacements just constructed. Preservation of those terms gives
\[
       h(t_0,\ldots,t_{d-1})=(f(t_0),\ldots,f(t_{d-1})).
\]
Comparing column \(j\) in \(hu=uh\) says exactly that \(f\) preserves \(f_j\), including the constants. Conversely any source measurement gives this block map. The same argument for maps into another system identifies composition with composition of the corresponding source maps. With abstract finite system tables one can recover \(T\) as the fixed points of \(\rho\), represented by diagonal blocks. Assemble diagonal arguments in the input slots of \(u\), read the desired output slot and repeat it in every position using shifts and replacements. This computes each source operation on those fixed points. Unused input slots may be filled with any fixed point.

**Local tests and global states.** Under the mark bijection, a \(B\)-labelling is a list of \(d\) labellings of \(\operatorname{Hom}(T,M)\). A set of marks has a common interpolant in \(T^d\) exactly when each of the \(d\) labellings has an interpolant on that set in \(T\): the interpolating states are the independently chosen columns. This applies both to sets of at most \(k\) marks and to the full mark set. A counterexample over \(M\) lifts by repeating its labelling in every column. A counterexample over \(B\) has a column which is already a counterexample over \(M\). This proves the claimed equivalence. Given a successful vocabulary, take its maximum arity (at least one by convention) and enumerate all compatible relations through that arity for the other algebra as in §6.

This operation encoding differs from the ordinary direct power in §13. In the ordinary power a measurement is a block of independently chosen measurements. Here preservation of \(b\) forces all columns of a measurement to use the *same* map. Composing the two reductions in order, first forming the ordinary power for the binary verification test and then encoding its source operations, reduces verification of an arbitrary proposed bound to binary verification for a fixed binary–unary source signature.

### 13.2. One binary operation suffices for the general decision and extraction problems

For any finite input algebra there is a computable finite groupoid \(G\) (one total binary operation) with exactly the same successful arity bounds \(k\ge2\). Thus both existence and extraction reduce to groupoids. To obtain the least arity of the original input, check arity one separately by §12.

Use §13.1 to obtain \(R=(D;b,u)\) with one binary and one unary operation. Take the eight tags \(C=\mathbb Z/8\mathbb Z\). Write \(\sigma(t)=t+1\), let \(\pi\) exchange 0 and 1, and let \(e\) send 2 to 1 and fix every other tag. The groupoid has carrier \(D\times C\) and operation
\[
 (x,t)*(y,s)=\bigl(d_{t,s}(x,y),\tau(t,s)\bigr).
\]
The tag table has four specified diagonals, with all tag arithmetic modulo eight:
\[
 \tau(t,t)=\sigma(t),\quad \tau(t,t+1)=0,\quad
 \tau(t,t+2)=\sigma(\pi(t)),\quad \tau(t,t+3)=\sigma^3(e(t)).
\]
Set the remaining entries of row zero to \(\tau(0,s)=\pi(s)\) and every still unspecified entry to zero. The four specified entries in row zero already agree with \(\pi(s)\). The data operation is first projection except at three pairs:
\[
 d_{1,5}(x,y)=b(x,y),\qquad d_{1,6}(x,y)=u(x),\qquad d_{2,7}(x,y)=y.
\]

**Terms that handle tags.** Squaring rotates the tag by \(\sigma\) and keeps the data. Write \(\hat\sigma\) for this unary term. In \(z*\hat\sigma^i(z)\), for offsets \(i=1,2,3\), the data remains unchanged and the tag becomes respectively \(0,\sigma(\pi(t)),\sigma^3(e(t))\). Thus there are data-preserving unary terms for any constant tag, for \(\pi\), and for \(e\). There is one for every unary tag function. The cycle and the adjacent transposition generate all permutations, and their conjugates of \(e\) can send any one tag to any other while fixing the rest. Given any function, first collapse each fibre onto one representative, then permute the representatives to their target values.

Write \(P_0(z)\) for pinning the tag to zero. Applying the data-preserving \(\pi\) to \(P_0(z)*w\) gives data from \(z\) and tag from \(w\), by the definition of row zero. Denote this term by \(L(z,w)\). On the tag carrier alone, \(\tau\) generates the full clone. Its terms include every unary function. Its row zero is bijective and depends on the second variable. Its values at \((0,2)\) and \((2,2)\) differ, so it also depends on the first. Słupecki's completeness criterion applies to this surjective, essentially binary operation and the unary functions. [Statement (S1), p. 443](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/CC7C4E632ACE61CC1A3BEAEA5224A6F2/S1446788700029979a.pdf/simple_surjective_algebras_having_no_proper_subalgebras.pdf)

**Systems.** Consider any nonempty \(U\le G^I\) on a nonempty finite coordinate set \(I\). Its data and tag projections are sets \(P,S\), and the term \(L\) gives \(U=P\times S\). Define coordinates to be in the same block if no element of \(S\) distinguishes them. Write \(J\) for the set of blocks. Then \(S\) consists of all tag assignments constant on each block. Indeed, list every element of \(S\) as a row. The columns distinguish the blocks, and every assignment on the resulting distinct columns extends to a total function on \(C^{|S|}\). Its term under \(\tau\) produces the required row in \(S\). Thus \(S\cong C^J\).

Constant input tags \((1,5)\) and \((1,6)\) show that \(P\) is closed under \(b,u\). Fix the second input tag to 7 and use first tag 1 on a chosen union of blocks and 2 on the rest. The resulting data comes from the first input on the chosen union and from the second input elsewhere. These independent replacements give \(P=\prod_{j\in J}T_j\), where \(T_j\le R^{I_j}\) is its projection on block \(I_j\). Conversely every such partition and collection of nonempty systems gives a subgroupoid of \(G^I\). Within a block the two input tags are constant, and each data operation preserves that block's system.

**Measurements.** Preservation of \(L\) forces every mark to have the form \(h(p,s)=(g(p),v(s))\). Indeed \(L((p,s'),(p',s))=(p,s)\), so the output data is independent of \(s\) and the output tag independent of \(p\). The map \(v:C^J\to C\) preserves \(\tau\), hence all operations on \(C\). It is a coordinate projection. To see this, list the elements of \(C^J\) as rows. If the vector of \(v\)-values differed from every column, a total operation on the column vectors could take value zero on all columns and one on the \(v\)-vector. Preservation would force \(v\) of the constant-zero row to be one, contrary to preservation of the constant unary tag map. The selected block \(j\) is unique.

Splice \(p\) on \(j\) with \(p'\) off \(j\) using the tags \(1,2\) against 7. The splice has image \(g(p)\), since the first input tag read by \(v\) is 1. If \(p_j=p'_j\), the splice equals \(p'\) and the two data images agree. Consequently \(g\) factors through block \(j\). The fixed tag pairs for \(b,u\) show that its factor \(g_j:T_j\to R\) preserves both operations. Conversely each such source mark gives a groupoid mark \((p,s)\mapsto(g_j(p_j),s_j)\), as is verified in each entry of the data table. The full mark set is the disjoint union of the source mark sets on the blocks.

**Local and global readings.** Two marks on the same block always read the same tag at a state. For \(k\ge2\), a \(k\)-locally evaluational labelling therefore prescribes a common tag on that block. Every block has a mark from a coordinate restriction. The data labelling on its marks is \(k\)-locally evaluational in \(T_j\). Conversely these conditions suffice. For any set of at most \(k\) marks, choose a realizing state independently on each block for its portion of the marks and use the prescribed tags. The same argument on the full mark set characterizes global agreement. Hence \(\operatorname{Good}(R,k)\) implies \(\operatorname{Good}(G,k)\). For the reverse use one block with an arbitrary source system \(T\) and give every mark tag zero. A source counterexample remains a groupoid counterexample.

From a successful groupoid vocabulary of maximum arity \(k\) (take \(k=1\) for an empty vocabulary), enumerate the original compatible relations through \(\max(2,k)\). Apply §7 to minimize this bound if desired. The reverse reduction is inclusion of inputs. Composing this construction after the ordinary-power test of §13 also reduces verification of *any specified arity* to verification of arity two for one groupoid. The groupoid has \(8|D|\) elements and requires only the two finite tables of \(R\).

### 13.3. The unrestricted problem survives failure of every two-block separation test

The scope left by §9.3 is as hard as the original input problem. From any table \(M\), one can effectively construct a table \(P\) with a *specified* pair of distinct elements \(p,q\) such that for every \(d\ge2\), all terms agreeing on \(D_{2d}(P)\) agree at \((p^d,q^d)\). The table has no near-unanimity term of any arity. Nevertheless
\[
       \operatorname{Good}(P,k)\ \Longleftrightarrow\ \operatorname{Good}(M,k)
       \qquad(k\ge2).
\]
Thus even knowing such a pair and the failure of near-unanimity in advance leaves the entire decision and extraction problem.

**Construction.** Use a four-element set \(C\) with empty signature. Binary incidences suffice for \(C\): it is the ordinary square of the two-element empty-signature algebra, so §13 and the first control give \(\operatorname{Good}(C,2)\). On the source, express any nullary constant as a constant unary table. This has the same closure and homomorphism conditions on all nonempty systems. On \(P=M\times C\), include one operation for each resulting positive-arity \(f\),
\[
  ((x_1,t_1),\ldots,(x_l,t_l))
   \longmapsto \bigl(f(x_1,\ldots,x_l),t_1\bigr),
\]
and the binary operation \(((x,t),(y,s))\mapsto(x,s)\).

**Systems and marks.** The last operation forces any nonempty subalgebra of \(P^I\) to be \(T\times S\), where \(T\le M^I\) and \(S\) is a nonempty subset of \(C^I\). Conversely every such product is closed. Preservation of the last operation likewise forces each mark to be \((x,t)\mapsto(h(x),g(t))\). The other operations require exactly that \(h:T\to M\) be a source mark. The function \(g:S\to C\) is arbitrary since its component operations are projections. Both mark sets are nonempty.

For \(k\ge2\), local agreement forces the first component of the label on \((h,g)\) to be independent of \(g\), by checking any two marks with the same \(h\). It forces the second component to be independent of \(h\) in the same way. Each component labelling is \(k\)-local on its own mark set: keep any mark in the other factor fixed. Conversely, local interpolants in the factors combine to one in \(T\times S\), and the same reasoning applies to global interpolants. Thus success on \(M\) implies success on \(P\), using success on \(C\). A failing source labelling on \(T\) lifts by taking any singleton \(S\) in the same power and using evaluation there for the second component. This proves the equivalence and transfers a successful arity bound in either direction.

**The specified pair.** Choose any \(a\in M\) and distinct tags \(0,1\in C\). Set \(p=(a,0)\), \(q=(a,1)\). Every positive-arity term on \(P\) acts by a source term on the first component and a projection on the second, by induction. Two terms agreeing on \(D_{2d}(P)\) select the same tag position: a row with a single exceptional tag separates any two different positions. Their source outputs coincide at the constant row of \(a\)'s by agreement on the constant input \(p\). Hence the outputs agree at \((p^d,q^d)\), for every \(d\). No projection on a nontrivial tag carrier satisfies the near-unanimity identities. This proves the two promised properties.

These promises can also be imposed on the single binary table of §13.2. In the matrix encoding of §13.1 choose the pair formed by filling all data slots with \(p\), respectively \(q\). On diagonal-block inputs, each output slot of any term is a term of \(P\) in the original input variables: this holds inductively since the binary table only selects slots and the unary table applies source operations to slots. All sources at this point have positive arity. In §13.2 give the two resulting blocks the same additional tag, say zero. On inputs with all these tags zero, every subterm has a fixed tag independent of the data. Its data is therefore a term of the preceding matrix algebra, by the definition of the three exceptional data tables. The map from \(P\) into the final carrier obtained by diagonal blocks and this fixed tag sends each near-unanimity row to a near-unanimity row. If two groupoid terms agree on such rows, their output tags on this slice coincide and their output-slot terms agree on \(D_{2d}(P)\). The specified pair in \(P\) forces those same terms to agree on its balanced row. This proves inseparability for the displayed pair in the groupoid as well. A near-unanimity term in the groupoid would, on the same inputs, give a near-unanimity term of \(P\) in any output slot. Thus the full problem reduces even to binary tables carrying both promises. This identifies where a general algorithm would still have to work; it gives no undecidability conclusion.

## 14. No bound depending only on carrier size

For each \(d\geq2\), the following **two-element** table signature has least sufficient arity exactly \(d\). Include Boolean meet and the \((d+1)\)-ary threshold operation \(t\) which returns one exactly when at least \(d\) arguments are one. This is a near-unanimity operation, giving the upper bound \(d\) by §9.

Take as states the proper subsets of \([d]\), inside the \(d\)-th power. Meet is intersection. When \(d+1\) proper subsets are supplied to \(t\), the inputs have at least \(d+1\) omissions in total. Some coordinate is omitted twice, so the output is proper. Thus this is a permitted system.

The marks are the two constant maps and the membership tests at individual coordinates. To prove exhaustiveness, the sets mapped to one by a meet homomorphism form an upward-closed, intersection-closed family within this finite meet semilattice. If nonempty, it is the principal filter of a proper subset \(U\). The empty filter and \(U=\varnothing\) give the constants, and singleton \(U\) gives a coordinate. If \(i,j\in U\) are distinct, apply \(t\) to \(U\setminus\{i\},U\setminus\{j\}\) and \(d-1\) copies of \(U\). The output is \(U\) whereas the threshold of their filter readings is zero. This excludes all remaining filters.

Label constants by their constant value and every membership test by one. Any set of at most \(d-1\) marks is realized by the proper subset consisting of the coordinates it tests. No state realizes the full labelling. Together with the upper bound this proves exactness, even at \(d=2\). The table arity grows with \(d\), as the input specification permits. Thus the carrier cardinality alone cannot bound a successful vocabulary's arity. A computable bound using the entire input is a different question.

### 14.1. A negative table indistinguishable from positive ones by any finite prefix of compatible relations

Let \(N\) have carrier \(\{0,1\}\) and the one operation \(p(x,y,z)=x\wedge(y\vee z)\). Write \(M_d\) for the positive algebra of §14. For every \(d\ge2\),
\[
                 \mathcal C_d(N)=\mathcal C_d(M_d),
                 \qquad \neg\exists k\ \operatorname{Good}(N,k).
\]
Thus even adaptive finite inspection of the compatible-relation tables, with an unbounded requested arity at each step, cannot certify a negative existence answer for this particular \(N\).

To see the failure of a vocabulary, take all proper subsets of \([n]\), \(n\ge2\), a system closed under \(p\) since the output lies inside its first argument. Meet is the term \(p(x,y,y)\), so every measurement once again has a principal filter of ones or the empty filter. If that filter has least member \(U\) with distinct \(i,j\in U\), the operation \(p(U,U\setminus\{i\},U\setminus\{j\})=U\) violates preservation. The two constant maps and the \(n\) membership tests are exactly the marks. Labelling as in §14 gives local agreement on \(n-1\) marks and no global state.

For equality of the relation tables, \(p\) is a term of \(M_d\): meet \(x\) with \(t(x,\ldots,x,y,z)\), using \(d-1\) copies of \(x\) inside the threshold. Thus every \(M_d\)-compatible relation is \(N\)-compatible. Conversely, consider any \(r\le d\) rows on which to interpolate the threshold by an \(N\)-term. Each row with threshold output one has at most one zero. At most \(d\) argument positions in total are zero in such a row, so there is a position \(i\) which is one on every positive row. The monotone Boolean function \(x_i\wedge t(\mathbf x)\) is an \(N\)-term. Indeed, take the disjunction over all \(d\)-element subsets of arguments of the conjunction of that subset. Conjoin each disjunct with \(x_i\) by the meet term, and combine the guarded disjuncts using \(p(x_i,-,-)\). This term equals the threshold on the chosen rows. Applied to columns of any \(N\)-compatible relation of arity \(r\), it shows that the threshold preserves that relation. Meet already belongs to both clones. This proves the equality.

**Exact input distinction.** Consider the alternative presentation in which a program correctly decides, for each proposed finite relation, whether it is compatible, and is promised to describe *some* finite-signature algebra on the stated finite carrier. Existence for this input is halting-hard even with carrier \(\{0,1\}\). For a machine \(e\) and a query of arity \(r\), simulate \(e\) for \(r\) steps. If a halt at step \(t\) is observed, test compatibility using the finite tables of \(M_{\max(2,t)}\). Otherwise use \(N\). Every query terminates. In a later-halting case the early answers are correct for the eventual algebra by the equality just proved. Hence the program describes \(N\) on nonhalting and \(M_{\max(2,t)}\) on halting. This reduces halting to the alternative presentation; it does not produce the finite operation tables that Q51 requires.

One can pinpoint the missing information in that reduction. Given such a relation program, a finite carrier of size \(m\), and a **known upper bound \(s\ge1\)** on the arities in some generating operation signature, one can recover finite operation tables for Q51. Enumerate all \(s\)-ary operations on the carrier, retaining those that preserve every compatible relation of arity at most \(m^s\), using the program. These retained operations are exactly the \(s\)-ary term functions: use the table algebra \(F_s\le M^{m^s}\) of §11, whose projection columns generate it. Preservation sends these columns to the candidate's truth table in \(F_s\). Conversely terms preserve all compatible relations. Every positive-arity generator of arity at most \(s\) occurs by padding with dummy arguments and then identifying variables. Any nullary generator is represented by its constant \(s\)-ary table, which enforces the same closure and homomorphism condition on the nonempty systems used here. Thus the resulting finite list realizes the same Q51 input up to equivalence. Finite tables supply such a bound directly.

For this family the gap in generator arity is explicit. Every \(M_d\)-term preserves the relation of proper subsets of \([d]\) from §14. For a term function \(g\) of arity \(1\le l\le d\), this forces some argument to be one on every input where \(g\) is one. Otherwise choose, for each of the \(l\) argument positions, a positive input zero in that position. Repeat rows to obtain \(d\) positive inputs. Each argument column is a proper subset of \([d]\), while the output column is the full set, a contradiction. All \(M_d\)-terms are monotone and send the all-one and all-zero assignments to one and zero respectively. The guarded disjunction construction therefore expresses \(g\) in \(N\) (use its monotone disjunctive normal form). But the threshold \(t\) has no argument one on every positive row, whereas every \(N\)-term does, by induction on the first argument of \(p\). Hence the clone of \(M_d\) cannot be generated in arity at most \(d\). The displayed \((d+1)\)-ary generator and meet attain the lower bound. A computable bound on the source arity in the machine-index construction would decide halting simply by simulating to that bound. Section 13.1's fixed-signature encoding requires the actual operations as input and does not provide that missing bound for a relation program.

### 14.2. What the residual-bound reduction would still have to prove

McKenzie gives a different computable family of finite tables \(B(T)\), for machines with two designated halting states. Halting in \(\mu_{-1}\) gives a residually large generated variety. Halting in \(\mu_0\) gives a finite upper bound on the cardinalities of its subdirectly irreducible algebras. Clark, Davey, Pitkethly and Rifqui explain that the tables are flat semilattice-based and that the first conclusion implies inherent nondualisability. Thus the first outcome implies a negative Q51 answer. If every \(\mu_0\) outcome admitted a finite successful vocabulary, a Q51 decider on \(B(T)\) would separate the two halting outcomes. Such a recursive separator is impossible: on input a program index \(i\), construct a machine which simulates program \(i\) on \(i\) and takes the corresponding designated exit on binary output. A total separator would give a total binary function agreeing with every such defined diagonal output. A program returning the complement of that total function disagrees at its own index. Divergent machines need no prescribed Q51 answer in this argument. [McKenzie's construction](https://www.cambridge.org/core/journals/journal-of-symbolic-logic/article/abs/recursive-inseparability-for-residual-bounds-of-finite-algebras/A7D767490F1CA19B804D268C08E7BACF), [Clark et al., introduction](https://doi.org/10.1007/s00012-010-0080-5)

**The positive implication requires information about the particular tables.** In fact \(N\) and every \(M_d\) of §14.1 have a flat meet term and the *same* maximum cardinality of a subdirectly irreducible algebra in their generated varieties, namely two. To prove this, all of them have the term \(p\) from §14.1. The following five terms witness Jónsson's congruence-distributivity criterion:
\[
 x,\qquad p(x,y,z),\qquad x\wedge z,\qquad p(z,x,y),\qquad z.
\]
Every term gives \(x\) at \((x,y,x)\). Consecutive pairs at indices \(0,2\) agree at \((x,x,z)\), with respective values \(x,x\wedge z\). Pairs at indices \(1,3\) agree at \((x,z,z)\), with values \(x\wedge z,z\). Jónsson's lemma therefore places each subdirectly irreducible in the homomorphic images of subalgebras of ultrapowers of the generating algebra. Each ultrapower of a fixed two-element algebra is isomorphic to it, since exactly one of the two value classes of any representative belongs to the ultrafilter. The generator itself is simple and attains size two. One may include meet as a fundamental operation in \(N\), since \(p(x,y,y)\) already defines it. Its two-element semilattice is flat. [Jónsson's theorem and lemma](https://doi.org/10.7146/math.scand.a-10850)

Consequently even an exact common residual bound of two, a flat meet, and agreement through any prescribed finite prefix of compatible relations allow both Q51 answers. This strengthens the promise in the program-input reduction of §14.1. For actual tables \(B(T)\) the remaining implication is specifically finite-type dualisability on the \(\mu_0\) branch. Neither the residual-bound theorem nor the counterexample \(N\) determines that implication.

### 14.3. A necessary term on a pair and the one-exit residual-bound tables

There is an additional consequence of a successful arity bound that can be checked on a single pair. Let a finite algebra \(D\) embed in a finite positive power of the measurement algebra \(L\). Suppose a ternary term \(p\), restricted to two distinct values \(o,a\in D\), acts as \(x\wedge(y\vee z)\) in the order \(o<a\). Other terms may take the pair outside itself. Set \(b=\lfloor\log_2(|L|+1)\rfloor\). If \(\operatorname{Good}(L,k)\) holds, then for **every** \(n\ge2\) with \(n>kb\), there is an \(n\)-ary term \(t\) of \(D\) such that
\[
            t(a,\ldots,a,\underset{i}{o},a,\ldots,a)=a
                 \qquad(1\le i\le n).
\]
In particular, failure of this finite term-table test at any such dimension refutes the proposed bound. This conclusion concerns the indicated rows only.

**Proof.** In \(D^n\) write \(z_E\) for the word equal to \(a\) on \(E\subseteq[n]\) and \(o\) elsewhere. Generate \(A_n\) from the \(n\) words \(e_i=z_{[n]\setminus\{i\}}\). It contains every proper mask \(z_E\), by intersecting the generators using \(p(x,y,y)\). An \(n\)-ary term with the required values exists exactly when \(a^n\in A_n\).

For a mark \(h:A_n\to L\) put \(J=\{i:h(z_{\{i\}})\ne h(z_\varnothing)\}\). On proper masks the kernel of \(h\) is exactly agreement on \(J\). Indeed, taking the meet with a singleton detects any difference on \(J\). For the converse take a proper \(E\) with \(i\in E\setminus J\). Applying \(p\) to the masks for \(E,E\setminus\{i\},\{i\}\) gives \(z_E\). Replacing the last mask by \(z_\varnothing\) gives \(z_{E\setminus\{i\}}\) with the same image under \(h\). Iteration proves the claim. The proper masks realize at least \(2^{|J|}-1\) distinct restrictions on \(J\), hence \(|J|\le b\).

Label each \(h\) by the common value of \(h(e_i)\) for \(i\notin J\). Any \(k\) marks have a common interpolant \(e_i\) since their sets \(J\) cover at most \(kb<n\) indices. Write the embedding as \((s_1,\ldots,s_d):D\hookrightarrow L^d\). At each mark \(s_j\pi_i\) the label is \(s_j(a)\): its set \(J\) is \(\{i\}\) if \(s_j(o)\ne s_j(a)\), and is empty otherwise. The embedding makes \(A_n\) a permitted system for \(L\). A global interpolant must have value \(a\) in each coordinate by separation. This proves the implication.

If the signature also has a meet term inducing \(o<a\) on the pair and giving a flat meet semilattice on \(L\), then \(|J|\le1\) for \(n\ge3\). Two distinct singleton images above \(h(z_\varnothing)\) would have meet \(h(z_\varnothing)\) and common upper bound \(h(z_{\{i,j\}})\), contradicting flatness. Hence every \(n\ge3\) with \(n>k\) suffices in this case.

**Application.** Consider McKenzie's one-exit algebra \(\mathbf A(\mathcal T)\) for the finite residual bound problem and Moore's expansion \(\mathbf A'(\mathcal T)\) for definable principal subcongruences. The displayed operations give the following restriction table for *every* machine. Take \(o=0\) and \(a\) any unbarred member of the nonempty halting-symbol set \(V_0\). On \(\{0,a\}\), meet has its Boolean value. Multiplication, \(T,I\), the transition operations and their barred auxiliaries vanish, since their nonzero cases require head symbols. The constant is zero. The terms \(J,J'\) give binary meet of the first two arguments and ternary meet respectively, and \(K\), when present, gives ternary meet. The tables \(S_1,S_2\) vanish, since neither head symbols nor a barred pair is available. Finally \(S_0(u,x,y,z)\) gives \(u\wedge x\wedge(y\vee z)\) on this pair. In particular \(p(x,y,z)=S_0(x,x,y,z)\) has the required table. [Moore, §2, operation definitions and Theorem 2.1](https://arxiv.org/pdf/1301.5588)

These restrictions keep every output in the pair. Each positive-arity operation has a position where zero forces zero. Thus the proper masks are closed, \(A_n\) consists exactly of those masks, and \(a^n\) is absent at every dimension. In the machine algebra itself \(n=\max(3,k+1)\) already gives a counterexample. The general bound above proves failure for every finite same-signature measurement algebra whose finite powers contain this pair as the stated subalgebra. This settles Q51 on both one-exit families, including machines for which the generated variety has finite residual bound. For the distinct two-exit algebra \(B(\mathcal T)\) of §14.2, the operation restrictions on a proposed pair still need verification from that construction. The one-exit calculation alone gives no implication on its \(\mu_0\) branch.

### 14.4. A decision and vocabulary for flat tables with a zero-forcing argument

Let \(D\) have a flat meet term \(\wedge\) with bottom \(0\). Thus two distinct nonzero elements meet to zero. Assume every nullary operation names zero and each positive-arity basic operation \(g\) has at least one argument \(j\) for which \(x_j=0\) implies \(g(\mathbf x)=0\). The position may depend on \(g\). Then **Q51 holds exactly when every basic operation preserves meet**. Both the hypothesis and commutation are finite tests, including search through binary term tables for the meet. No monotonicity assumption is needed.

If all operations commute with meet, the Semilattice-Based Duality Theorem gives a duality using meet and compatible relations of arity \(|D|+1\). The meet graph is compatible and has arity three. Hence all compatible relations through \(\max(3,|D|+1)\) give an effective vocabulary. The same paper's Theorem 5.1 gives a converse for a flat algebra whose bottom absorbs in *every* argument of every nonconstant operation. The finite-system proof below needs one forcing argument per operation and permits failure of monotonicity. On a singleton the conclusion is immediate. [Davey, Jackson, Pitkethly and Talukder, Theorems 3.3 and 5.1](https://doi.org/10.1007/s00012-007-2061-x)

**Proof of necessity.** Let an \(r\)-ary operation \(f\) fail to commute with meet. We prove failure for every finite same-signature measurement algebra \(L\) with \(D\hookrightarrow L^d\), including \(L=D\). There are two possibilities.

1. If \(f\) is monotone, choose rows \(u,v\in D^r\) witnessing noncommutation. Monotonicity gives \(f(u\wedge v)<f(u)\wedge f(v)\). Flatness forces \(f(u)=f(v)=a\ne0\) and \(f(u\wedge v)=0\).
2. If \(f\) fails monotonicity, choose \(u\le v\) with \(a=f(u)\nleq f(v)\). Then \(a\ne0\) and \(a\wedge f(v)=0\).

For any \(n\ge2\), take all words in \(D^n\) with at least one zero as \(A_n\). A forcing argument of each operation supplies a zero coordinate of its output, and the named constants lie in \(A_n\). Thus \(A_n\) is a system. Let \(z_E\) denote the proper mask with \(a\) on \(E\subsetneq[n]\) and zero elsewhere, and put \(e_i=z_{[n]\setminus\{i\}}\).

For a mark \(h:A_n\to L\), the image \(Y\) of the proper masks is a finite meet semilattice under the meet term. For \(s\in Y\) the proper sets \(E\) with \(h(z_E)\ge s\) form a nonempty filter with least member \(J\). Its image is \(s\), by comparison with any preimage of \(s\). We bound \(|J|\) by encoding each \(S\subseteq J\) as an ordered bundle \(W_S\) of \(r\) states. Inside \(J\) their row of readings is \(v\) on \(S\) and \(u\) elsewhere. All entries outside \(J\) are zero, so each state belongs to \(A_n\). Write \(h(W_S)\) for the tuple of their images.

In case 1, applying \(f\) to any bundle gives \(z_J\). If \(h(W_S)=h(W_T)\), the componentwise meet of the bundles has that same image tuple, by idempotence of meet on the image of \(A_n\). Applying \(f\) to this meet gives \(z_{J\setminus(S\triangle T)}\), since rows agree exactly on that subset inside \(J\). Its image is \(s\), forcing \(S=T\) by minimality of \(J\).

In case 2, the meet of bundles \(W_S,W_T\) is \(W_{S\cap T}\) because \(u\le v\). If their images agree and \(i\in S\triangle T\), taking the meet with \(W_{\{i\}}\) gives equal images for \(W_{\{i\}}\) and \(W_\varnothing\). Apply \(f\) and meet its output with \(z_J\). The resulting words are \(z_{J\setminus\{i\}}\) and \(z_J\), respectively. Their equal images contradict minimality of \(J\). Thus the encoding is injective in this case also.

In either case \(2^{|J|}\le |L|^r\). For each mark the union of these least sets over \(s\in Y\) therefore has size at most \(B=|L|\lfloor\log_2(|L|^r)\rfloor\). For any \(i\) outside the union, \(h(e_i)\) lies above every \(s\in Y\), so its value is independent of \(i\). Take \(n>\max(1,kB)\) and give each mark that value. Any \(k\) marks share an interpolant \(e_i\). At each mark given by a coordinate followed by a component of the embedding, the label is the reading of \(a\): for that mark the union of the least sets is contained in the single coordinate index (also when the component identifies \(a\) and zero). A global interpolant would therefore be \(a^n\), which has no zero. This proves the negative decision for every \(k\).

**Consequence for the two-exit reduction.** On McKenzie's \(B(\mathcal T)\) the test that every operation preserves its specified flat meet is recursive and implies a positive Q51 answer without a forcing-argument hypothesis. It fails on every \(\mu_{-1}\) exit by §14.2. It must also fail on infinitely many \(\mu_0\) exits: otherwise adding the finitely many exceptions to the recursive test would separate the exits. If all \(\mu_0\) tables meet the zero-forcing hypotheses above, infinitely many of those tables therefore fail Q51. For a direct reduction with all \(\mu_0\) outputs positive, infinitely many must instead violate the zero-forcing hypotheses *and* fail meet preservation. The missing operation definitions for the two-exit construction would allow this specific issue to be checked.

### 14.5. Deciding the obstruction of §14.3 across all finite subpowers

Given the operation tables of \(M\), it is decidable whether **some pair in some finite subpower** satisfies the term hypothesis of §14.3 and omits its required diagonal in arbitrarily large dimensions. When such a pair exists, it certifies failure of Q51. Otherwise one can compute a common dimension beyond which every pair satisfying that hypothesis passes the diagonal test. This removes both unbounded searches for this particular obstruction.

**Diagonal membership algorithm.** More generally let \(D\) be any finite table algebra, take \(\varnothing\ne U\subseteq B\subseteq D\), and choose \(a\in D\). Let \(P_n\) consist of all words in \(B^n\) having an entry in \(U\). Compute whether \(a^n\in\langle P_n\rangle_{D^n}\) for some \(n\ge1\). The successful dimensions form an upper set, since duplicating a row preserves membership of the input columns in \(P_n\) and takes a constant output to the same constant output in the next dimension.

Consider term trees in which distinct variable leaves use distinct variables. For such a tree record its range \(R\) on \(B\)-valued inputs and the set \(\mathcal F\) of ranges obtained by restricting one leaf at a time to \(U\). A variable starts with \((B,\{U\})\) and a nullary value \(c\) starts with \((\{c\},\varnothing)\). At a node labelled by an \(r\)-ary basic operation \(g\), take the direct image \(R=g(R_1,\ldots,R_r)\) of the product of the child ranges. For its family take all sets
\[
       g(R_1,\ldots,R_{j-1},F,R_{j+1},\ldots,R_r),
       \qquad 1\le j\le r,\quad F\in\mathcal F_j .
\]
Child variables are disjoint, so these are the exact ranges. Repeated sets can be stored once. Close the starting records under these rules. There are at most \(2^{|D|}\,2^{2^{|D|}}\) records, and each reachable record has a realizing tree by construction.

Accept precisely if a reachable record satisfies \(a\in R\) and \(a\in F\) for every \(F\in\mathcal F\). To see necessity, express \(a^n\) by a term on generator columns. Give each occurrence of a variable a fresh name and use its original column. For each variable leaf some row has its value in \(U\), with output \(a\). This gives the acceptance conditions. Conversely, for each variable leaf of an accepting tree take a row witnessing output \(a\) when that leaf lies in \(U\). Stack these rows, one per leaf. Every argument column belongs to \(P_n\) and the output column is \(a^n\). A tree with no variable leaves and output \(a\) works in dimension one. Thus the procedure decides existence, and on success the first successful dimension is computable by finite subalgebra closure in successive dimensions.

**From one pair to every pair.** In §14.3 take \(B=\{o,a\}\) and \(U=\{o\}\). The binary term \(p(x,y,y)\) acts as meet on that pair. Hence the words with exactly one \(o\) generate every word in \(P_n\), by intersecting the masks, and both generating sets have the same closure. Even a binary term acting as meet just on this pair suffices for the diagonal-membership algorithm. The ternary table in §14.3 supplies the additional bound on what measurements detect.

For a pair of tuples in \(M^d\), keep one coordinate for each ordered scalar pair \((o_i,a_i)\) occurring. Deletion of duplicate coordinates and their restoration give inverse isomorphisms on the subalgebra generated by the pair, since every term is evaluated coordinatewise. The restricted ternary table and every diagonal-membership test depend only on this subalgebra. An ambient subalgebra containing the pair supplies the same term values. It therefore suffices to enumerate the nonempty subsets of \(M^2\) containing an off-diagonal pair. Each gives a canonical pair of tuples with at most \(|M|^2\) coordinates. Generate the subalgebra on its two tuples, test the eight prescribed ternary entries by finite term-table closure, and apply the diagonal-membership algorithm to each qualifying pair. A permanently missing diagonal gives the counterexamples of §14.3 with \(L=M\). If every qualifying pair succeeds, take the maximum of their first successful dimensions, or one for an empty list.

For the labellings actually constructed in §14.3 this cutoff has a direct interpretation. Once the full mask \(z_{[n]}=a^n\) is present, for each mark \(h\) and every \(i\notin J\) the equation
\[
 p(z_{[n]},e_i,z_{\{i\}})=z_{[n]}
\]
has the same image as its version with \(z_\varnothing\) in the third position. The latter gives \(e_i\). Hence the labelling used there, whenever defined with \(i\notin J\), is evaluation at \(a^n\). Other labellings and systems remain part of Q51. For example the three-element semigroup of §10 fails Q51 and has no qualifying pair in any finite power. A term in its multiplication is a word. Length at least three gives constant zero, and the square of an element equals the element only at zero. A length-two term therefore cannot be idempotent on two distinct tuples. A projection cannot give the required ternary table.

**Testing the two-exit tables without assuming a zero-forcing position.** For a flat algebra with a defect row of either kind in §14.4, run the algorithm on \(B=D\), \(U=\{0\}\) and the defect output \(a\). If it rejects, use \(\langle P_n\rangle\) as the system in that proof. Every bundle used there belongs to \(P_n\), and the proper masks have the same meet as before. In case 1 meet the output of \(f\) with \(z_J\) before reading it, to ensure zero outside \(J\) even if \(f(0,\ldots,0)\ne0\). Case 2 already uses this meet. The bounds on all marks still follow and rejection guarantees that the forced diagonal is absent. This is a finite negative test on the actual tables even when the set of words containing zero is not closed. Acceptance for an output proves eventual presence of that diagonal. It leaves the other labellings unclassified.

**Why the meet hypothesis matters.** On arbitrary finite tables with two distinguished elements, deciding whether the words with *exactly one* exceptional entry generate the target diagonal in some dimension \(n\ge3\) is halting-complete. For Maróti's algebra \(C\) and subset \(S=C\setminus\{r,w\}\) of §11.4, use the finite table algebra generated in \(C^{S^2}\) by the two projections \(a(x,y)=x\) and \(o(x,y)=y\). A term sends all the one-exception generators to the diagonal in the sense \(t(e_1,\ldots,e_n)=a^n\) precisely when \(t(x,\ldots,x,y,x,\ldots,x)=x\) in every position for every \(x,y\in S\). The coordinates with \(x=y\) enforce the diagonal identities as well. Maróti's Theorem 2.2 and its machine construction give the reduction, and enumeration of dimensions gives semidecidability. Thus a reduction that simultaneously produces the meet term on every designated pair cannot use this diagonal-membership test alone to distinguish halting. With the term, the preceding finite algorithm decides it. Without the term, existence of these diagonals alone supplies no criterion for all measurement labellings. [Maróti, Theorems 2.2 and 2.17](https://www.math.u-szeged.hu/~mmaroti/pdf/2007%20On%20the%20%28un%29decidability%20of%20a%20near-unanimity%20term.pdf)

**The machine test stays halting-complete on certified Q51-negative inputs.** The algebra generated by the two projections in this reduction can be smaller than the full power. The negative result for the original machine algebra in §11.4 does not automatically descend to it. The following choice of machines certifies failure on the two-generated input itself.

Prepend an increment of register A in a fresh initial state \(s\), followed in a fresh state \(j\) by a decrement of A whose two exits both lead to the old initial state \(q\). This restores both starting register values and preserves halting. In the algebra of the two projections form these unary terms of the first projection \(x\):
\[
 v=F_s(I(x),x),\qquad u=M(v,v,I(x),I(x)),\qquad z=G_j(v,x),\qquad b=I^3(x).
\]
On coordinates whose first entry is \(p\), the first three terms have the respective values \((j,0),(s,0),(q,0)\). On the other coordinates the first entry is an ordinary letter, \(I(x)=r\), and all three terms give \(w\). The term \(b\) is everywhere \(w\). Thus \(u,v,z\) are three different elements and \(m(x,y,z)=M(x,x,y,z)\) on \(\{b,u,v,z\}\) has exactly the table of §11.4. The singleton \(\{b\}\) has a forcing position for every basic operation of the two-generated algebra, inherited coordinatewise. Section 11.4 now gives finite counterexamples at every proposed arity for that algebra, for either outcome of the run. [Maróti, Definition 2.7](https://www.math.u-szeged.hu/~mmaroti/pdf/2007%20On%20the%20%28un%29decidability%20of%20a%20near-unanimity%20term.pdf)

The exact-one-exception membership problem is already halting-complete when a witnessing term is allowed **at most two occurrences per variable**. Maróti's positive construction has this property, and any such witness on the two projection tuples still implies halting by the preceding reduction. With at most *one* occurrence per variable the membership problem is decidable on arbitrary finite tables. For a term with distinct variable leaves record its default output on the all-\(a\) assignment, the set of outputs from changing one leaf to \(o\), and its number of leaves capped at three. Start a variable with \((a,\{o\},1)\) and a constant \(c\) with \((c,\varnothing,0)\). At a node compute its default from the children's defaults and take the union of the outputs obtained by varying one child over its recorded set while keeping all other children at default. Add the leaf counts with saturation at three. Finite closure calculates all records because child variables can be renamed disjointly. For at least three leaves, require every changed output to equal \(a\). For fewer leaves the same requirement holds and the default must equal \(a\), since at least one dummy argument is needed to reach arity three. These conditions are necessary and sufficient, also for closed terms. This identifies where the halting simulation enters the term search while leaving Q51 fixed throughout the reduction. [Maróti, Lemma 2.13, Claim 2, and Theorem 2.17](https://www.math.u-szeged.hu/~mmaroti/pdf/2007%20On%20the%20%28un%29decidability%20of%20a%20near-unanimity%20term.pdf)

### 14.6. Complete information on systems with a fixed number of generators cannot determine Q51

For any prescribed \(m\ge2\) there are a positive and a negative table algebra on the **same carrier in the same signature** with the following properties.

* In every power, the systems generated by up to \(m\) elements coincide as concrete algebras. Their marks, evaluation maps and local agreement predicates at every arity coincide.
* For both tables even an unbounded list of generators gives identical state closures whenever each scalar coordinate of the list uses at most \(m\) nonzero values. In particular all one-exception tests on pairs of tuples in arbitrary powers agree in every dimension. This second assertion concerns the generated states.

Take \(m+1\) distinct atoms and a bottom element zero, with flat meet and named zero. Add one operation \(f\) of arity \(m+1\). On the positive table \(f\) is constantly zero. On the negative table it returns a fixed atom \(c\) when its arguments enumerate all the atoms and zero otherwise. The positive table is meet-compatible, so §14.4 supplies its vocabulary. On the negative table every argument is zero-forcing. Two permutations of the atoms differing by a transposition both have output \(c\), while their coordinatewise meet has a zero entry and gives output zero. Section 14.4 therefore supplies finite counterexamples for every arity.

At any scalar coordinate using at most \(m\) nonzero values, adjoining zero leaves a set closed under both tables. The operations agree on that set, since it omits an atom. Coordinatewise term evaluation proves equality of the claimed closures and of their operation tables. In an \(m\)-generated system, a mark into either carrier has image generated by the readings of the generators. Those readings also omit an atom, so each such mark preserves the other target's operations. This proves equality of the homomorphism sets on the common systems, and evaluation and local agreement follow directly.

One can even require **binary** incidences to suffice globally for the positive table in this comparison. Replace both measurement algebras by their ordinary \(d\)-th powers with \(2d\ge\max(3,m+3)\). Section 13 transfers the positive bound to two and preserves failure of every bound on the negative side. Flattening coordinates gives the same comparison on generating lists, and a mark into a power is a tuple of marks into the factor. Thus a decision based solely on any fixed generating rank, even with these complete instance data, misses a difference between binary sufficiency and failure of every finite vocabulary. The finite input tables themselves distinguish the examples.

### 14.7. How large a binary-sufficient measurement algebra must be

Write \(\mathcal K(M)\) for the permitted finite systems. Throughout this section a change of generator keeps the operation signature and the class of systems fixed. Equality \(\mathcal K(D)=\mathcal K(M)\) is decidable from two tables. It amounts to embeddings of each algebra into a finite positive power of the other. Enumerate the homomorphisms in each direction and check that they form a nonempty separating family. Nonemptiness matters for a one-element domain. Independence of the generator for ordinary dualisability is classical. The following direct argument tracks the arity needed for Q51. [Pitkethly, *Dualisability and algebraic constructions*, Theorem 1.1](https://www.acta.hu/download.phtml?id=2679)

**Transfer of an arity.** Suppose \(\mathcal K(D)=\mathcal K(M)\), \(e=(e_1,\ldots,e_b):D\hookrightarrow M^b\), and \(\operatorname{Good}(D,k)\). Then
\[
               \operatorname{Good}(M,\max(bk,b+1)).
\]
Fix a permitted \(A\) and a labelling \(c\) of its \(M\)-marks that passes the indicated bound. For each \(D\)-mark \(f\), the tuple \((c(e_j f))_{j=1}^b\) lies in \(e(D)\), by interpolation on those \(b\) marks. Decode it by \(e^{-1}\) to a label \(c_D(f)\). Any \(k\) such labels have a common interpolant using at most \(bk\) original marks. Thus one state \(a\) realizes all of \(c_D\). For an \(M\)-mark \(h\) and any homomorphism \(u:M\to D\), interpolate \(h,e_1uh,\ldots,e_buh\) together. The interpolant shows \(e(u(c(h)))=(c(e_juh))_j=e(u(h(a)))\). The maps \(u\) separate points of \(M\), so \(c(h)=h(a)\) for every \(h\).

One can always take \(b\le\max(1,|D|-1)\). For \(|D|>1\), start with the indiscrete partition and add a map \(D\to M\) distinguishing two points still in the same block. Each step increases the number of blocks. For a singleton take any map from the given embedding. In particular a successful bound on \(D\) gives a bound uniform over **all** finite measurement algebras generating \(\mathcal K(D)\).

**An equivalent extraction problem.** On positive inputs let \(k(M)\) be the least sufficient arity and \(s_2(M)\) the smallest cardinality of a finite \(D\) generating \(\mathcal K(M)\) for which binary incidences suffice. Section 13 and the transfer just proved give
\[
       s_2(M)\le |M|^{\lceil k(M)/2\rceil},
       \qquad k(M)\le 2\max(1,s_2(M)-1).
\]
The first bound uses the ordinary power of the indicated exponent. The second uses \(k=2\) in the transfer from a smallest binary-sufficient \(D\). Thus **computing any upper bound on \(s_2(M)\) on positive inputs is equivalent to vocabulary extraction on those inputs**. A size bound alone gives a vocabulary for the original mark set by §6. The construction does not require the replacement algebra as input.

In fact extraction also computes \(s_2(M)\) exactly and returns a smallest generator. Given a successful arity on \(M\), enumerate finite tables \(D\) in the given signature in increasing size through the first bound, filtering by equality of system classes. Transfer the supplied arity from \(M\) to each surviving \(D\). This produces a finite successful vocabulary on \(D\), against which §7 decides binary sufficiency. The first success attains the minimum. Without the original arity or a size bound, the existence of a suitable \(D\) leaves the search unbounded and each candidate's binary sufficiency still to decide.

**Sharp size bound even when arbitrary generators are allowed.** Let \(T_d\) be the two-element meet and threshold algebra of §14, \(d\ge2\). For every \(r\ge2\), the smallest cardinality of any finite \(D\) with \(\mathcal K(D)=\mathcal K(T_d)\) and \(\operatorname{Good}(D,r)\) is
\[
                              2^{\lceil d/r\rceil}.
\]
The power \(T_d^{\lceil d/r\rceil}\) attains it by §13. For the lower bound suppose \(m=|D|<2^{\lceil d/r\rceil}\) and fix an embedding \(i:D\hookrightarrow T_d^t\). Use as \(A\) the proper subsets of \([d]\) from §14. For any \(h:A\to D\), each coordinate of \(ih\) is either constant or one of the \(d\) membership tests, by the classification of **all** marks there. Write \(S_h\) for the set of distinct tested positions. If \(S_h=[d]\), then \(ih\) separates the \(2^d-1\) states of \(A\), impossible since \(m<2^{\lceil d/r\rceil}\le 2^d-1\). For a proper \(S_h\), every Boolean pattern on \(S_h\) is realized by a subset of \(S_h\), hence \(|h(A)|=2^{|S_h|}\). In particular \(|S_h|\le\lfloor\log_2 m\rfloor<\lceil d/r\rceil\).

Label \(h\) by \(h(S_h)\), its value when every tested position is present. For any at most \(r\) marks, the union of their tested positions has size at most \(r(\lceil d/r\rceil-1)<d\). That union is a single state realizing all their labels. On the other hand \(T_d\) embeds into a power of \(D\), so some component \(v:T_d\to D\) is injective on the two-element carrier. For each membership test \(\pi_j\), the mark \(v\pi_j\) tests exactly position \(j\) in the chosen embedding \(i\). Indeed some coordinate of \(iv\) distinguishes zero and one, and a nonconstant meet endomorphism of \(T_d\) is the identity. The label of \(v\pi_j\) is consequently \(v(1)\). A global interpolant would contain every \(j\), whereas every state is proper. This disproves \(\operatorname{Good}(D,r)\) and proves the minimum.

In particular the binary-generator search can require exponentially many carrier elements in the least sufficient arity of the original two-element model. The argument allows every finite same-signature table with the same systems. Changing how a generator packages the measurements cannot improve the minimum on this family. A computable bound depending on the **full input tables** for all positive inputs would settle the extraction obligation, and remains to be found or ruled out.

**The two controls give different minima.** In the empty signature a change from two values to three preserves exactly the finite nonempty sets as systems. On a system \(A\), a measurement into three values partitions \(A\) into at most three nonempty fibres. A binary-local labelling chooses a nonempty fibre of each measurement, and any two chosen fibres meet. The indicators of subsets choose exactly one side of every bipartition. Let \(\mathcal U\) consist of the chosen sides, including \(A\). If \(P,Q\in\mathcal U\), use the measurement with fibres \(P\cap Q,\ P\setminus Q,\ A\setminus P\), omitting empty parts. Its chosen fibre must meet both \(P\) and \(Q\), forcing the choice \(P\cap Q\). The indicator of \(P\cap Q\) must then choose that same side. Hence \(\mathcal U\) is closed under intersections and excludes the empty set. On finite \(A\) its intersection contains a point \(a\). Every chosen fibre of any measurement belongs to \(\mathcal U\), by comparing with that fibre's indicator. Thus \(a\) realizes the labelling. Section 8 excludes two values, and one value cannot separate a two-state system. Here \(s_2=3\). For addition modulo two with zero, every possible replacement is a finite binary vector space, so its size is a power of two. Size two fails by the plane in §8 and size four works by §13. Here \(s_2=4\).

**Which inputs admit a unary-sufficient generator is decidable.** Every nontrivial unary-sufficient \(D\) is simple. Indeed if \(x\ne y\) are congruent, the selector \(s_x\) from §12 sends \((x,u,v)\) to \(u\) and \((y,u,v)\) to \(v\). Compatibility with this term makes any \(u,v\) congruent. If \(D\) embeds into a power of \(M\), some component is nonconstant, and simplicity makes that component injective. Thus a unary-sufficient generator for \(\mathcal K(M)\), if one exists, already occurs up to isomorphism as a subalgebra of \(M\). The singleton case also embeds by projecting its positive-power embedding. Enumerate the subalgebras \(D\le M\), test \(\mathcal K(D)=\mathcal K(M)\), and apply §12 to each survivor. A success gives \(\operatorname{Good}(M,2)\) by the transfer with \(b=k=1\).

Consequently on the promise that \(M\) admits a finite vocabulary, the **minimum sufficient arity over all finite generators** is computable without knowing any sufficient arity on \(M\). It is one when the subalgebra test succeeds and two otherwise, by §13. Producing a generator attaining that minimum, even without its vocabulary, is effectively equivalent to Q51 extraction on the promise. Given such a generator use the transfer, and given an extracted arity use either the subalgebra test or the finite binary-generator search above. This isolates the distinction between reporting the optimum arity after a change of measurements and actually supplying measurements from which the original diagram can be constructed.

## 15. Deliverable scope and remaining obligation

The [companion program](Q51-tools.py) implements the instance constructor, bounded-arity relation enumeration, and counterexample searches of §§6–10. Its verification command is:

~~~sh
python3 Q51-tools.py selftest
~~~

The checks passed. They exhaust all 256 labellings for the three-state Boolean control and all 16 labellings for the binary vector plane, compare the accepted labellings with the evaluation sets, and verify all 689 measurements of the 22-state Fano system. They also check constants, positive-power membership, malformed input, and the distinction between a counterexample and an inconclusive bounded search.

The program does not implement an existence decider. In particular, a search that finds no counterexample through a supplied finite power bound returns an inconclusive result.

The unresolved mathematical obligation is exactly to decide
\[
\boxed{
M\longmapsto
\left[\exists k\
\forall n\geq1\ \forall\text{ nonempty }A\leq M^n\
\forall c:\operatorname{Hom}(A,M)\to M,\
L_k(A,c)\Rightarrow c\in e_A(A)\right],
}
\]
with \(n\) ranging over all positive integers, or to give a correct undecidability reduction to these finite operation tables. A positive general algorithm must also supply a valid \(k\) or an explicit finite vocabulary, or separately justify effective extraction.

No result above closes that obligation. It remains explicitly open in this analysis.

## References

1. Matthew Moore, **Finite degree clones are undecidable**, Theoretical Computer Science 796 (2019), 237–271. See especially §9, Theorem 9.1 and the finite duality-entailment problems on pp.45–46 of the author manuscript. [Author manuscript](https://arxiv.org/pdf/1811.05056), [DOI](https://doi.org/10.1016/j.tcs.2019.09.014).

2. László Zádori, **Natural duality via a finite set of relations**, Bulletin of the Australian Mathematical Society 51 (1995), 469–478. See Theorems 3.1 and 3.4 and Corollary 3.5. [Official PDF](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/722F0CE02588302746EAFC93F770BB0A/S0004972700014301a.pdf/natural_duality_via_a_finite_set_of_relations.pdf).

3. Ross Willard, **New tools for proving dualizability**, in *Dualities, Interpretability and Ordered Structures* (Lisbon, 1997), 1999, pp.69–74. See Definitions 1.1–1.2 and Theorem 1.3. [Author PDF](https://www.math.uwaterloo.ca/~rdwillar/documents/Publications/lisbon.pdf).

4. Maria João Gouveia and Miroslav Haviar, **Transferral of entailment in duality theory II: strong dualisability**, Czechoslovak Mathematical Journal 61 (2011), 401–417. See Theorems 2.1–2.2 and Lemmas 2.3–2.4. [Official PDF](https://dml.cz/bitstream/handle/10338.dmlcz/141543/CzechMathJ_61-2011-2_10.pdf).

5. Jane G. Pitkethly, **The Finite Type Problem for unary algebras**, Acta Scientiarum Mathematicarum 76 (2010), 359–370. See the introduction and Claim 1.1. [Official PDF](https://acta.hu/download.phtml?id=3105).

6. Ross Willard, **Four Unsolved Problems in Congruence Permutable Varieties**, Nashville lecture, June 2007. See slides 24–26 for partial term functions and the balanced-relation characterization. [Author slides](https://www.math.uwaterloo.ca/~rdwillar/documents/Slides/willard_nashville_2007_slides.pdf).

7. Marcel Jackson, **Natural dualities, nilpotence and projective planes**, Algebra Universalis 74 (2015), 65–85. See Theorem 5.1. [Author manuscript](https://arxiv.org/pdf/1406.3455), [DOI](https://doi.org/10.1007/s00012-015-0340-5).
