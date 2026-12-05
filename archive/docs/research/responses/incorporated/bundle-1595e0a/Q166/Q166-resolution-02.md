# Q166 · Deriving the observations needed for model-wide inference

## Resolution

The missing step is a compilation from the native question to observations that preserve its truth, followed by a separate check that the available access can produce those observations. Truth determination and native witness production are different obligations.

This report gives one formula compiler with two proved structural adapters:

- For full powerset lattices, a formula of quantifier rank \(q\) produces Boolean membership regions and cardinality thresholds up to \(2^q\).
- For vector spaces over a specified finite field, it produces linear relations among the selected vectors and an ambient dimension excess truncated at \(q\).

Neither sufficient observation predicates nor an answer predicate is supplied in the input. The compiler derives these finite descriptions from the source structure and formula, removes distinctions irrelevant to the question, synthesizes guards, and constructs native models separating any surviving ambiguity. Native certificate producers then implement the required distinctions using the actual access contract.

The powerset atom control, a different ambient universal powerset question, and a vector-space spanning question are instances of the same construction. The result also characterizes exactly what finite traces of arbitrary native-element witnesses can certify. This explains both the failure of an unfinished search and cases where a known class bound makes such a search a total decision procedure without an exhaustion signal.

## 1. Input, authority and access

The input consists of a source specification, a native first-order formula \(\varphi(x_1,\ldots,x_k)\), current assertions \(\Gamma\), and an access contract. Formula atoms compare native terms; Boolean connectives and quantifiers have their native meanings. No predicates named `atom`, `rank`, `span`, `cardinality`, or `sufficient observation` are required in the question language.

For the powerset source, the intended models are the **full** lattices \(\mathcal P(U)\) of finite sets \(U\), with union, intersection, bottom and top, or certified native encodings of these algebras. Such an encoding is a bijection onto the declared legal native values and preserves the operations and bounds. The vector source consists of all finite-dimensional \(\mathbb F_p\)-vector spaces for a specified prime \(p\), with zero, addition and scalar multiplication. These are exact structural class specifications. A finite example or an equational generator is not authority for changing either class to the full first-order theory of that example. An optional exact universe size \(|U|=N\) is an additional class assumption, not a fact inferred from waiting for witnesses.

A current assertion is used as an assumption only when the source, supplied evidence, or access contract authorizes it. A generated conclusion with answer \(b\in\{\mathsf{false},\mathsf{true}\}\) and synthesized guard \(G\) means

\[
\forall M\text{ in the stated class}\;\forall x\in M^k,
\quad M,x\models\Gamma\land G
\Longrightarrow \bigl(M,x\models\varphi\iff b=\mathsf{true}\bigr).
\tag{1}
\]

Thus a positive guard proves \(\varphi\), a negative guard proves \(\neg\varphi\), and an empty guard gives an unconditional conclusion under \(\Gamma\). The guard and its answer are compiler outputs; obtaining a certificate of the guard is the reader's access obligation.

The contracts distinguished below concern actual native facilities:

| Facility | What a reader obtains |
|---|---|
| Named-element access | Opaque selected handles, native operations on them, and equality answers |
| Arbitrary-element supply | Additional native handles that can be tested; a fair supply eventually returns every native element, with no completion assertion |
| Complete native enumeration | A list and an authorized end certificate asserting that every native element was listed |
| Powerset point access | Native point identifiers, membership tests, a singleton constructor, and a specified means to obtain points |
| Vector coordinates | A native coordinate presentation, hence a justified complete coordinate basis and exact field operations |
| Direct answer oracle | A trusted truth answer to the requested question; witness output is a separate capability |

Named handles have no additional numerical or geometric semantics. A visible bit width, a specified enumeration order, a cardinality field, or a complete successor bound would be additional access and must be included. Reading one such fact can invalidate an indistinguishability argument formulated for opaque handles.

The runtime examples use finite native data. More general implementations require explicit effective operations and decidable equality; neither is automatic for an arbitrary computably described subset of an infinite universe.

Powerset questions may also use semantic complement and difference. This does not grant those constructors to the reader: the generated certificate programs below use union, intersection, bounds and equality unless an additional facility is explicitly authorized.

## 2. The common finite extension-type compiler

### Structural interface

For each number \(k\) of selected values and each nonnegative rank \(q\), a source adapter constructs a finite set \(T(k,q)\). Every selected tuple has a type in this set. The adapter provides:

1. Truncation from higher to lower ranks.
2. Evaluation of native atomic term comparisons from rank-zero types.
3. For \(q>0\), a finite extension set
   \(\operatorname{Ext}(\tau)\subseteq T(k+1,q-1)\).
4. A native selected model realizing each admissible type.

The essential extension condition is uniform: **in every model realizing \(\tau\), the types obtained by adjoining one native element are exactly \(\operatorname{Ext}(\tau)\)**. A type cannot merely describe extensions available in one convenient model.

### Theorem 1: formula-derived observations

Under these hypotheses, every native formula of quantifier rank at most \(q\) compiles to an exact Boolean function on \(T(k,q)\). Current assertions filter the admissible types. Equal type values imply equal answers; opposite answers in one accessible observation class yield native separating models.

**Proof.** Atomic truth is supplied at rank zero and transported by truncation. Negation, conjunction and disjunction act on the compiled truth values. For \(\exists y\,\psi(x,y)\), take the disjunction of the compiled values of \(\psi\) over \(\operatorname{Ext}(\tau)\); for \(\forall y\), take their conjunction. The uniform extension condition proves both directions for every realization of \(\tau\). Structural induction proves the claim. A filtered type has a native realizer, so any contrary truth value gives an actual legal countermodel. ∎

This theorem does not assume that type coordinates are accessible. It first establishes which distinctions are sufficient for the mathematical question. The access analysis below establishes which of those distinctions can be obtained.

The adapter generates coordinates and threshold tests from \(k,q\) and the structural source. For the resulting finite set of feasible types, the compiler can enumerate subsets of these generated tests and retain those on whose fibers the task is constant. It can likewise enumerate feasible signed conjunctions, retain those forcing a specified answer, and remove any conjunction with a sufficient proper sub-conjunction. These are exact inclusion-minimal guards in the derived vocabulary. Their correctness is a finite truth-table check justified by Theorem 1; they are not identities supplied by the designer.

Minimizing a test set or a syntactic conjunction is not a claim to minimize every possible native program or human interpretation cost. Acquisition costs belong to the access contract.

## 3. Powersets: derive cardinality distinctions from quantifiers

For a tuple of sets \(x_1,\ldots,x_k\), define one membership region for each bit vector \(\epsilon\in\{0,1\}^k\):

\[
R_\epsilon=P_\epsilon\setminus N_\epsilon,\qquad
P_\epsilon=\bigcap_{\epsilon_i=1}x_i,
\quad N_\epsilon=\bigcup_{\epsilon_i=0}x_i.
\tag{2}
\]

An empty intersection is top; an empty union is bottom. The regions partition the underlying point set. Their definition does not grant the reader a native complement operation or a handle for every region.

For rank \(q\), put \(t=2^q\) and record

\[
c_\epsilon=\min(|R_\epsilon|,t).
\tag{3}
\]

The value \(t\) means “at least \(t\),” not equality with \(t\).

### Lemma 2: exact powerset extension types

The vectors (3) satisfy the interface of Theorem 1.

**Atomic case.** A powerset term acts pointwise as a Boolean expression in the membership bits. Equality of two terms holds exactly when every region on which these Boolean expressions disagree is empty. Thus rank-zero types, with cutoff one, decide every term comparison. Region emptiness itself is the native test

\[
R_\epsilon=\varnothing\iff P_\epsilon\leq N_\epsilon
\iff P_\epsilon\cap N_\epsilon=P_\epsilon.
\tag{4}
\]

**Extension case.** Let the parent cutoff be \(2t\). A new set \(y\) splits each old region into two parts. If its parent count is \(n=\min(|R|,2t)\), the possible child counts \(u,v\in\{0,\ldots,t\}\) are exactly those satisfying

\[
u+v\leq n,
\qquad (u<t\text{ and }v<t)\Longrightarrow u+v=n.
\tag{5}
\]

If neither child is saturated, their sizes are exact and must add to the parent size. If a child is saturated, it can absorb the remaining points. When the parent is saturated, its actual size is at least \(2t\); every pair allowed by (5) can be realized at every such size. Regions can be split independently because the native lattice is the full powerset. Their chosen pieces assemble into one native set \(y\). This proves the required uniform condition.

Every type has a canonical finite realizer: use exactly \(c_\epsilon\) points in region \(\epsilon\), taking the cutoff value literally in this representative. It has at most \(2^{k+q}\) points. The inductive proof shows why this finite representative suffices for rank \(q\), despite larger intended models. ∎

Thus the formula itself determines a finite bound on the cardinality distinctions needed for truth. Different tasks can discard different coordinates or thresholds after compilation. Merely noticing that a formula has a quantifier does not establish that additional ambient observations are necessary.

### Exact universe sizes require a stronger access abstraction

If the class explicitly fixes \(|U|=N\), the implementation uses exact region counts: nonnegative vectors summing to \(N\). Extensions use exact splits \(u+v=n\). Thresholds through \(N\) suffice; the implementation additionally retains the universally false threshold \(N+1\) as a boundary test. Guard selection discards it when it conveys no information.

This refinement matters for certificate synthesis even when a smaller truncated type already decides the formula. For example, when \(N=10\), nine certified points outside a nonempty \(a\) force \(|a|=1\). A rank-one truth type capped at two would lose that certificate. Logical sufficiency for evaluating a question and sufficiency for analyzing every available finite certificate must not be conflated.

## 4. What arbitrary native witnesses can establish

A finite transcript of native operations and equality tests on the named inputs and additional supplied elements is an existential quantifier-free diagram. Operation outputs can be replaced by their defining terms. Negated comparisons remain explicit disequalities.

### Theorem 3: exact finite-trace information for powersets

Fix the named tuple and complete the term comparisons on any finite tuple of supplied sets. Let \(h_\epsilon\) be the number of nonempty augmented membership regions lying in the original region \(R_\epsilon\). The resulting native diagram imposes exactly

\[
|R_\epsilon|=0\quad(h_\epsilon=0),
\qquad |R_\epsilon|\geq h_\epsilon\quad(h_\epsilon>0).
\tag{6}
\]

**Proof.** The augmented nonempty regions are disjoint, so each requires a point. Conversely, any old region with at least \(h_\epsilon\) points can be partitioned into the specified number of nonempty pieces. Assign each piece the recorded membership bits of the extra sets and combine pieces with the same bits. The resulting extra native sets reproduce exactly the augmented zero/nonzero region pattern, hence every term comparison. This works independently in all old regions. ∎

A partial diagram conveys no more than its completed diagram. Consequently an arbitrary number of witnessed native elements still supplies only lower cardinality bounds with the original zero pattern fixed. An unfinished search provides no upper bound.

For the unrestricted finite-powerset class, let \(q\) bound the ranks of the task and current formal assertions. Counts beyond \(2^q\) do not affect either. Every finite witness certificate can therefore be replaced by one using at most \(q\) extra native sets: use their \(q\) membership bits to divide each old region into \(\min(|R_\epsilon|,2^q)\) nonempty pieces. The same extra sets perform these divisions simultaneously in all regions.

There is an exact finite certificate criterion. Order truncated profiles by increasing positive coordinates while leaving zero coordinates zero. A realized profile \(\tau\) admits a finite native-witness certificate for answer \(b\) exactly when the task has answer \(b\) on every feasible profile above \(\tau\).

For sufficiency, the preceding \(q\)-set diagram witnesses all relevant lower bounds. For necessity, any compatible larger profile can be realized by enlarging the occupied augmented regions of the current transcript. It preserves every observed native comparison and can be chosen to satisfy the current formal assertions. Thus a contrary answer in that upward set defeats every finite certificate at \(\tau\).

With exact \(N\), use exact counts in this criterion. At most
\(\lceil\log_2\max(1,N)\rceil\) extra sets can split the universe into \(N\) nonempty membership regions. The known total then forces each such region to have one point. Therefore a fair arbitrary-element supply permits eventual decision of every first-order task in the fixed-\(N\) class, without an end signal. This does not bound how long the supplier may postpone the useful elements.

### Generic lower-bound witnesses without complement access

The compiler translates a generated threshold \(|P\setminus N|\geq j\) into a native chain obligation. Put \(L=P\cap N\). For \(j\geq1\), the threshold is equivalent to a strict chain with \(j\) steps:

\[
L<z_1<\cdots<z_{j-1}<P.
\tag{7}
\]

Each strict step contributes a nonempty, disjoint difference, proving the lower bound. Conversely, choose \(j\) distinct points of \(P\setminus N\); adjoining the first \(j-1\) singletons to \(L\), and taking \(P\) as the final value, gives the chain. Every order and strictness check in (7) uses only native intersection and equality. No complement handle is assumed.

A fair supplier can be searched for these finite chains. Their rendered marks denote actual supplied or constructed native values. For \(j=2\), the intermediate value is a proper nonempty part when \(L=0\). The proof does not authorize drawing individual native points that the access has not produced.

## 5. The atom control, generated observations and changed class

The native question is

\[
\operatorname{Atom}(a):\quad
a\ne0\ \land\ \forall y\,
\bigl(y\leq a\Rightarrow(y=0\lor y=a)\bigr).
\tag{8}
\]

This formula is input; a cardinality test is not. Its rank-one compilation gives \(|a|=1\): a zero-size \(a\) fails the first conjunct, a one-point \(a\) has no proper nonempty subset, and a region with at least two points has such a subset by the uniform splitting rule.

Let \(a,b,c\) be nonempty disjoint sets whose union is top. In \(\mathcal P\{A,B,C\}\), name the three singletons. In \(\mathcal P\{1,2,3,4\}\), name the blocks \(\{1,2\},\{3\},\{4\}\). The map sending a union of singleton names to the corresponding union of blocks is an injective bounded-lattice homomorphism. It reflects equality, so every named-term comparison agrees, including comparisons not yet asked. Formula (8) is true in the first model and false in the second.

The compiler derives exactly the missing distinction: the selected region has one point or at least two. Its canonical type realizers give these three-point and four-point countermodels; no separating pair needs to be supplied.

The distinction changes a subsequent visible move. A certified atom mark licenses merging any subsequently inspected \(z\) with \(a\) after checking \(0<z\leq a\). Named-term agreement alone does not license this merge: \(z=\{1\}\) in the larger model passes those checks and differs from \(a=\{1,2\}\).

Named access can still certify that \(a\) is an atom **in the sublattice generated by the named blocks**. That sublattice consists of their eight unions in both models. This local assertion has a different quantifier domain from (8), and its scope must be printed.

### Why a fair unfinished search cannot positively certify atomhood here

Any finite native-element transcript from the smaller model can be copied through the block embedding into the larger model. A fair supplier in the larger model may return these same values first and return its additional values later. Therefore a finite prefix in which no proper part was found cannot distinguish the two answers. The obstruction concerns every finite prefix, not an assertion that their complete fair enumerations are identical.

If a proper part is supplied, the finite native checks \(0<y<a\) refute atomhood. The generated threshold guard (7) discovers exactly this evidence. Under arbitrary, nonfair partial supply even such a witness need never arrive; under fair supply it eventually arrives in a finite non-atomic powerset instance.

### A class change that alters the permitted inference

Now add the source assumption \(|U|=4\), retaining the same nonempty disjoint partition \(a,b,c\). The exact count types are

\[
(|a|,|b|,|c|)\in\{(2,1,1),(1,2,1),(1,1,2)\}.
\]

The generic guard calculation produces:

\[
\begin{array}{rcl}
|a|\geq2&\Longrightarrow&\neg\operatorname{Atom}(a),\\
|b|\geq2\ \lor\ |c|\geq2&\Longrightarrow&\operatorname{Atom}(a).
\end{array}
\tag{9}
\]

The positive rule follows because the other two blocks remain nonempty and the total is four. Each antecedent has a native chain witness \(0<y<a\), \(0<y<b\), or \(0<y<c\). Exactly one block splits, so a fair native-element supply now decides the question in every legal instance without `END`.

This is not a hand-coded atom procedure: (9) is obtained by checking the compiled answer against the exact-count lower-bound cones. In the unrestricted class, a split of \(b\) does not prove atomhood of \(a\): the five-point profile \((2,2,1)\) agrees with that evidence and refutes the conclusion. An unchanged four-point specimen and its existing marks therefore support different licensed inferences when the class assumption is withdrawn.

### Class-preserving re-description

Re-encode the three-point powerset as the eight unions of the blocks \(\{1,2\},\{3\},\{4\}\). This map is a bijection onto the declared native values and preserves both operations and bounds. The independent native coordinates are the **three blocks**. The first named value remains an atom.

Counting four physical points in this encoding would violate the source adapter's full-powerset premise. A native singleton constructor must produce one coordinate block, not an arbitrary singleton of the physical four-point set. If the declared native values are instead changed to all sixteen physical subsets, \(\{1\}\) becomes a legal proper part and the answer changes. This distinguishes a faithful re-description from an actual enlargement of the ambient model.

## 6. Producing upper bounds, complete readings and marks

### Point and singleton access

Suppose a contract provides native points, membership, singleton construction and exact native set equality. For a derived region \(R=P\setminus N\), retain distinct points \(p_1,\ldots,p_r\in R\) and let \(F\) be the union of their native singletons. The check

\[
P\leq N\cup F
\tag{10}
\]

proves \(R\subseteq F\). Together with the membership and distinctness checks, it proves \(|R|=r\). Without membership, the same inclusion still proves the upper bound \(|R|\leq r\).

A general threshold producer starts with \(F=0\), tests (10), and, if it fails, obtains a point in \(P\setminus(N\cup F)\). It adds that point's singleton and repeats until coverage is proved or the required cutoff is reached. A total point chooser for nonempty Boolean regions makes each such acquisition effective. A fair point supply also suffices: test incoming points and retain the first new one in the required region. Failed coverage guarantees that such a point exists.

The producer is parameterized by the region and cutoff generated from the formula. It works for every formula accepted by the adapter. It retains at most the cutoff number of distinct points per region; a fair supplier can require arbitrarily many intervening returns. No enumeration of all native subsets is required.

For atomhood, one obtained point \(p\in a\) and the native equality \(a=\{p\}\) certify the positive answer. If this equality fails, \(\{p\}\) is an actual proper nonempty native part, so the negative figure has a native handle to display. This facility defeats the earlier obstruction because the block embedding does not preserve native point-to-singleton structure.

### Complete native enumeration

An authorized complete list permits direct model checking of every quantifier: substitute each listed native value and evaluate the formula recursively. A failed universal clause yields its actual counterexample value. A satisfied universal clause has evidence for every listed value plus the completeness certificate.

The certificate's authority must come from the native data or verified API contract, such as all indices of a complete operation table. A decorative `END` label or an exhausted arbitrary sample list has no such force. The block-embedding counterexample proves that completeness cannot be inferred from the algebraic comparisons on that list alone.

### Visible interpretation

The figures `Q166-observations.svg`, `Q166-observations.png` and `Q166-observations.html` use a common certificate interpretation:

- A native-value mark denotes the stored native value identified by its label.
- A strict-order chain is backed by explicit order and disequality checks.
- Point marks denote obtained native points; a coverage badge refers to (10), not to the absence of further dots.
- A complete-enumeration or basis badge records the stated source certificate.
- A vector equation is backed by its displayed coefficients and native field calculation.

Geometry has no unprinted inference rule. A partly drawn region is not a claim that its displayed points exhaust it. Converting an answer into these marks requires the corresponding native witnesses, labels and checked relations; a Boolean answer alone does not supply them.

## 7. Independent transfer: vector-space questions

Let \(x=(x_1,\ldots,x_k)\) be selected vectors. Define

\[
R_x=\{\alpha\in\mathbb F_p^k:\textstyle\sum_i\alpha_i x_i=0\},
\qquad e_x=\dim V-\dim\operatorname{span}(x).
\]

The source type of rank \(q\) is \((R_x,\min(e_x,q))\). These observations are derived by the vector adapter; neither is a predicate in the input formula.

### Lemma 4: exact vector extension types

A native term is a linear combination of the selected variables, computed recursively from zero, addition and scalar multiplication. Its equality with another term is decided by membership of the coefficient difference in \(R_x\).

Let the parent cutoff be \(q>0\). If the new vector is dependent, write \(y=\sum_i\lambda_i x_i\). The distinct possibilities are indexed by cosets \(\lambda+R_x\), and the new relation subspace is

\[
\operatorname{span}\bigl((R_x,0),(-\lambda,1)\bigr).
\]

Its excess at child cutoff \(q-1\) is \(\min(\bar e,q-1)\). If \(\bar e>0\), an independent new vector is also possible; its relation subspace is \(R_x\times\{0\}\), and its child excess is \(\bar e-1\). These are all possibilities, and each is available in every realization: dependent values exist by linear combination, and positive excess supplies an independent direction.

For a canonical native realizer, take the quotient \(\mathbb F_p^k/R_x\), append \(\bar e\) coordinate directions, and use the images of the standard vectors as the selected tuple. Its dimension is at most \(k+q\). This proves the interface and hence exact formula compilation by Theorem 1. ∎

### Native spanning input and derived ambient distinction

Supply the formula

\[
\forall z\ \bigvee_{\alpha\in\mathbb F_p^k}
z=\sum_i\alpha_i x_i.
\tag{11}
\]

The finite disjunction is formed from the field and native operations. There is no supplied spanning or rank test. The compiler evaluates its one-element extension types: every dependent extension satisfies the disjunction, while an independent extension fails it. The result is exactly \(e_x=0\).

Named access determines \(R_x\) but cannot distinguish \(V=\operatorname{span}(x)\) from \(V\oplus\mathbb F_p\) with the same selected vectors. An extra supplied vector outside the named span refutes (11); finite field coefficients make this a finite collection of native disequality checks. A finite supply with no completion authority cannot positively certify spanning in the unbounded-dimension class.

The exact finite-trace theorem also transfers. Complete comparisons on extra vectors determine their linear relations with \(x\). Their only additional ambient requirement is enough independent directions to realize those relations. Thus they impose an excess lower bound, not an upper bound. Conversely any model with the same \(R_x\) and sufficient excess realizes that relation diagram by choosing independent directions and taking the prescribed linear combinations. For rank \(q\), at most \(q\) extra vectors witness every relevant lower bound. Finite certificate existence is therefore constancy of the answer on the feasible upward excess cone, with \(R_x\) fixed.

### Coordinate-basis access changes the evidence

A complete coordinate presentation supplies a justified basis \(b_1,\ldots,b_d\). Append independent basis directions to the selected span until the required excess threshold is witnessed or every basis vector has an expression in the current span.

A lower certificate for \(e_x\geq j\) consists of \(j\) vectors independent modulo the selected span. A direct finite verifier tests that no nonzero combination of them equals a combination of the selected vectors; elimination provides a shorter calculation when implemented.

An upper certificate for \(e_x<j\) consists of fewer than \(j\) extension vectors and coefficients expressing **every complete ambient basis vector** using the selected and extension vectors. Every ambient vector is a combination of the basis, so substituting these equations proves coverage. This is not enumeration of all \(p^d\) native vectors.

For (11), positive evidence is a coefficient matrix expressing the complete basis in the selected vectors. Negative evidence is an independent extension vector with its checked relation certificate. These are different native evidence from powerset points and covers; the source's linear extension law explains the change.

The positive certificate supports actual later readback. If \(b_j=\sum_i C_{ji}x_i\) and a new vector has native coordinates \(z=\sum_j\zeta_jb_j\), compute \(\lambda_i=\sum_j\zeta_jC_{ji}\). Then \(z=\sum_i\lambda_i x_i\), by distributivity of scalar multiplication over addition. This produces the native coefficients for the new input rather than merely repeating that some coefficients exist.

As another independent input, give the quantifier-free formula

\[
\bigwedge_{0\ne\alpha\in\mathbb F_p^k}
\sum_i\alpha_i x_i\ne0.
\tag{12}
\]

It compiles to \(R_x=\{0\}\), with no ambient excess observation. Named access decides it. As a mathematical corollary, if the source itself fixes an ambient dimension \(D\), then \(e_x=D-\operatorname{rank}(x)\) is also determined by named relations; a separate basis inspection is then unnecessary. The supplied vector source schema does not implement this fixed-dimension option: it accepts the prime field and quantifies over unrestricted finite dimensions. These are task- and class-dependent conclusions, not a rule that all vector questions require ambient access.

## 8. A quantified powerset task requiring no new ambient observation

Independently supply

\[
a\cap b=0\ \land\
\forall y\bigl[(a\cap y=0\land b\leq y)\Rightarrow y=b\bigr].
\tag{13}
\]

The compiler reduces its truth function to the named relations

\[
a\cap b=0\quad\land\quad a\cup b=1.
\tag{14}
\]

For a direct proof, if (14) holds, every set disjoint from \(a\) is a subset of \(b\); any such set extending \(b\) equals it. Conversely, if the first conjunct holds but the union is not top, choose a point outside the union. Adjoining it to \(b\) produces a strictly larger set still disjoint from \(a\), contradicting (13).

Thus named union/intersection/equality access completely decides this ambient universal statement. The generated higher cardinality distinctions are irrelevant and are removed. This is a positive result in precisely the access setting that cannot decide atomhood.

Decision and witness production still differ. A failed equality \(a\cup b=1\), together with the source proof, establishes failure of (13). Named union/intersection terms need not produce an extending disjoint set: with both \(a,b\) nonempty, disjoint and with nonempty exterior, their term values are exactly \(0,a,b,a\cup b,1\), and only \(b\) is disjoint from \(a\) while extending \(b\). A point source or suitable additional native element supplies the missing witness. The implementation's general output is a Boolean conclusion with cardinality or linear certificates; it does not claim to synthesize arbitrary quantified native witnesses for every accepted formula. The control's negative atom witness is explicitly produced by (7) or singleton construction.

## 9. General certificate criterion and transfer guarantees

Let \(K_\tau\) be the intended selected models that could produce a finite access transcript \(\tau\). A sound finite conclusion after that transcript is possible exactly when the task is constant on \(K_\tau\). If the class is nonempty and contains both answers, its two native realizers prove that the transcript is insufficient. This necessity is independent of drawing style.

For the source families above, finite native trace assertions can be translated into formulas and checked by the extension-type compiler. The stronger cardinality and linear certificates have the explicit independent verifiers proved above. Under effective **persistent** access, finite certificate procedures can be interleaved without invalidating earlier evidence. If every actual instance eventually supplies a certificate from an effectively enumerable decisive family, a monitor that searches that family is total. Conversely any sound terminating monitor stops after a finite decisive transcript, so its stopping transcripts form such a cover. Fairness or total primitive-return assumptions are needed for the eventual-supply direction; semantic existence of a witness alone is insufficient.

The finite-trace theorems identify this cover exactly for the native-witness contracts at issue. They do not assert decidability for arbitrary APIs, destructive experiments, or arbitrary model theories. The positive structural assumptions are constructive: independent region splitting and linear extension classification produce the finite types and all required native separating instances. The named-access counterexamples show a missing information assumption even though these theories admit the stated effective formula compilation.

The formula theorems have a further semantic corollary. The same powerset extension proof works for arbitrary infinite full \(\mathcal P(U)\): an infinite region can realize every required finite truncated split. For an arbitrary vector space, define excess using \(\dim(V/\operatorname{span}(x))\), truncated at \(q\); only existence of finitely many independent directions is needed in the extension proof. Every resulting finite-rank type still has the finite canonical realizer already constructed. This does not extend the powerset source to all Boolean algebras, including atomless ones. It also does not supply an implemented infinite native provider: complete finite enumeration cannot certify an infinite model, and a sequential stream cannot enumerate all values of an uncountable model.

Rules are semantically valid for every substitution of native terms into their free variables, provided both the substituted prior \(\Gamma\) and the substituted guard \(G\) hold: the term denotations form a tuple to which (1) applies. Operational application additionally requires the substituted native values to be supplied or constructible under the access contract. A semantic complement term, for example, does not become an available constructor in named union/intersection access. Inspection sequences are sound by induction because each added fact has a native receipt or a proved certificate. Source-preserving re-descriptions preserve the compiled answer and transport certificates. An arbitrary native embedding need not preserve an ambient quantified answer; the atom and spanning controls demonstrate exactly that failure. Access transcripts remain attached to their model and selected assignment and cannot be reused after changing them without rechecking their premises.

## 10. Reproduction, comparisons and scope

The deliverable contains `observation_compiler.py`, `vector_adapter.py`, the evidence-only `access_runtime.py`, `verify_core.py`, complete examples, result files and `reproduce.py`. From its directory, run:

```bash
python3 observation_compiler.py examples/atom_set_stream.json --output results/atom_set_stream.json
python3 reproduce.py
```

The core uses the Python standard library. `python3 reproduce.py --figures` also regenerates the SVG, PNG and HTML figures and requires Matplotlib. The optional `node verify_figure.js` checks the HTML control logic; it is not a browser-layout or human-usability test. `README.md` specifies the complete native term/formula grammar, source and access schemas, and executable native-reader commands.

For a fresh input, select one of the proved structural sources, provide a formula built from its native term operations and logical constructors, supply the current assertions, and specify the real access facilities. The example files give the complete input syntax. The compiler constructs extension types, evaluates the formula, derives relevant features and sufficient guards, and produces canonical separating models when the selected access projection loses the answer. Native producers are then run against actual supplied data, with their certificate checks retained in the results.

`access_runtime.run_reader` uses verified feature receipts and synthesized guards; it does not evaluate the question using the provider's hidden model description. `monitor_stream` applies the reader to growing persistent prefixes. Ending its Python iterator means only that the supplied prefix paused, not that the native model was exhausted. Provider fixtures describe complete models for reproduction, but their private metadata is not automatically an observation in a restricted-access run. Source and prior are declared assumptions of the reader; the reproduction checks them separately using stronger whole-model data and compares every certified answer with direct native evaluation.

The powerset and vector adapters implement the same structural interface; the formula evaluator does not branch on the names `atom`, `spanning`, or `maximal disjoint`. The examples test different formulas, the block-union re-description, the fixed-four-point class change, partial versus complete evidence, and different native certificate types. Proofs above establish the family-wide claims; the runnable examples check their native instantiations.

The completed reproduction compiles ten briefs and runs 27 native access cases. Its measured type counts include:

| Task family | Source types examined | Types satisfying the prior | Generated tests |
|---|---:|---:|---:|
| Unrestricted atom control | 6,561 | 8 | 16 |
| Four-point atom control | 330 | 3 | 40 |
| Maximal disjointness | 81 | 81 | 8 |
| Spanning over \(\mathbb F_2\), with two independent named vectors | 10 | 2 | 4 |
| Independence of two \(\mathbb F_2\)-vectors | 5 | 5 | 3 |

`results/verification.json` records 147 native powerset-extension comparisons and four comparisons above the truncation cutoff, 190 independent native formula comparisons, 648 point/cover certificates, and 14,140 signed-guard comparisons. The vector checks cover 198 type round trips, 165 exact extension sets and 1,194 feature certificates. The native controls check all 64 pairs in the block embedding and reject four corrupted certificates. Another independent native-chain formula derives the third cardinality threshold; the compiler is not restricted to the atom control's threshold two. These finite checks support the implementation; the family-wide guarantees are the proofs above.

The derived designs differ as follows:

| Native task and class | Available facility | Derived reading or certificate |
|---|---|---|
| Atomhood, unrestricted finite powersets | Named operations | Ambient answer unresolved; generated-sublattice atomhood remains separately meaningful |
| Same task and class | Fair arbitrary native sets | A strict subelement chain refutes atomhood; no finite positive certificate |
| Atomhood, four-point partition class | Same fair supply | A split of the selected block refutes; a split of either other block certifies |
| Atomhood, unrestricted finite powersets | Point, singleton and equality facilities | Native singleton equality certifies; a proper singleton part refutes |
| Maximal disjointness | Named operations | Intersection is bottom and union is top |
| Ambient vector spanning | Complete coordinate basis | Coverage coefficients or an independent extension |
| Selected-vector independence | Named operations | The generated finite family of nonzero coefficient tests |

Thus access dispatch alone does not decide the answer. The same fair-supply contract produces different positive guards when the class changes, and the same named-only contract fails for one quantified task while deciding another.

The finite search bounds are explicit. Unrestricted powersets have \((2^q+1)^{2^k}\) source types and \(2^k2^q\) generated threshold tests before filtering. Exact \(N\) gives \(\binom{N+2^k-1}{2^k-1}\) exact count types, the number of weak compositions of \(N\), and \(2^k(N+1)\) generated tests including the false boundary threshold. For vector spaces, each relation subspace has \(q+1\) possible excess types. Its equation tests number \((p^k-1)/(p-1)\): nonzero coefficient vectors are identified under multiplication by a nonzero scalar, and each class has \(p-1\) members. There are also \(q\) excess thresholds. These are finite constructions from the source and formula, not calls to an answer oracle.

Direct native evaluation remains an appropriate baseline. Complete finite enumeration can evaluate the original formulas. Powerset bit representations can test support sizes directly, and coordinate data can settle linear questions by elimination. A trusted answer oracle can provide a truth marker immediately, but it cannot manufacture a proper-part handle or coefficient witness unless those outputs are part of its contract.

The formula stage is a form of quantifier elimination or finite-type model checking. The additional result is the derivation of the relevant observable distinctions, the proof of exactly what the actual access can certify, and the construction of native marks and witnesses. The [previous finite-generator construction](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/e466b5a/docs/research/responses/pending/Q166-reproducible.zip) decided named-term readings and synthesized guards for supplied probes. Here the higher-rank types are derived from the native formula, and their accessibility is proved separately; a quotient of the generated subalgebra is not used as a substitute for the ambient model.

No general speedup or human-performance claim is made. Finite type sets, relation-subspace enumeration and guard minimization can be large. A count of native equality calls does not include the work of comparing encoded sets; a count of field operations does not include arbitrary input or display costs. Point certificates require obtaining and labelling actual points; chain certificates require obtaining native intermediate values; basis certificates require coefficients for every basis vector claimed covered. All are explicit work, not consequences of knowing the final answer.

The design decision is therefore resolved within the stated growing families and access contracts: derive the logical distinctions, derive their native certificate obligations, test access against those obligations, and retain the strongest justified conclusion. Where a contract cannot establish the required distinction, the supplied indistinguishable native instances prove that limitation; realizable additional access and class assumptions have the predicted, constructively verified effects.
