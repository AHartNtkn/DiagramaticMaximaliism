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
| Determine Q51 on Moore's machine family | Every table fails, independently of halting (§11.1) |
| Decide existence and extract on congruence-distributive varieties | Complete using the near-unanimity decision (§9.1) |
| Decide existence when the four-variable near-unanimity domain is equational | Finite input test, exact characterization at each arity at least three, and extraction (§9.3) |
| Decide existence and extract on every one- or two-element input | Complete from the supplied tables, including the least sufficient arity (§9.2) |
| Decide whether unary incidences suffice | Complete finite test on the three-generator free system (§12) |
| Normalize the input signature for the full decision and extraction problems | One binary operation suffices for both problems (§13.2). A binary and a unary operation preserve even the unary bound (§13.1) |
| Decide the cases beyond the two-block separation criterion | Equivalent to the entire Q51 problem even for a binary table with a specified inseparable pair and no near-unanimity term (§13.3) |
| Verify a proposed arity bound | Many-one equivalent to binary verification on finite tables (§13) |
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
