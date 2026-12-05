# Q174 — Deriving warranted geometric readings and required references

## Resolution

The design problem has two separate, exact parts.

1. **Derive what information the native use distinguishes.** A datum or reference is sufficient only when every native situation compatible with the available observations admits the reported answer. This determines which missing information matters before selecting a geometry.
2. **Realize that information through permitted operations.** Jointly choose source acquisition, placement, retained marks, physical reading operations, and native decoding. Check the resulting procedure on every admitted input and every admitted redraw.

Neither part can replace the other. Invariance does not establish source access, and information sufficiency does not establish straightedge constructibility or exact measurement. There is a complete finite synthesis procedure under explicit finite bounds and a complete procedure for bounded semialgebraic program families under the conditions below. An unrestricted terminating synthesis procedure is impossible.

The request is resolved by the criteria and proofs in §§1–4, the constructive projective and measured-set cases in §§5–6, and the comparisons and limits in §§7–9. No claim is made to classify all geometries or to determine one uniquely best drawing without a resource order.

The accompanying exact checker verifies the numerical counterexamples, the straightedge construction, the finite reference-selection theorem on an exhaustive small domain, and the Boolean-measure examples. Those finite checks supplement the proofs; they do not replace the universally quantified arguments.

## 1. Specify the native use and the actual interfaces

A brief supplies:

- A class \(X\) of legal native states and the intended isomorphisms or changes of description. A state can include a finite structure, named points, an actual measure, or an experimental specimen.
- Legal native queries \(q\in Q_x\) and a checkable acceptance relation \(V(x,q,a)\). For a functional use, write its unique answer as \(u(x,q)\). For a witness use, write \(W(x,q)=\{a:V(x,q,a)\}\).
- Required native distinctions \(F\), independently of the requested use. For example, preserving order means both preserving and reflecting \(p\leq q\); preserving a Boolean algebra also requires the union, intersection, and complement equations.
- Actual source-access operations. Knowing that a native measure exists is different from being able to read its atom weights. Knowing a distinguished point exists is different from being able to identify it.
- Permitted constructor operations and reader operations, separately. An unmarked straightedge, a length-comparison operation, exact numerical coordinates, and a ratio-valued measurement operation are different interfaces.
- A budget or a partial order on resources: source queries, construction work, stored parameters, retained marks, identification data, reader operations, physical extent, and precision.

The placement, normalization, native interpretation of a physical operation, and marked source parts remain unknowns.

### 1.1 Native correctness precedes coordinates

For a unique native answer, a change of description must transport the answer:
\[
u(gx,gq)=g\,u(x,q).
\]
For a witness use, the requirement is instead
\[
W(gx,gq)=g\,W(x,q).
\]
A procedure may choose different valid witnesses after a change of layout. It need not select an automorphism-fixed witness unless the use requests a canonical choice.

If a purported native use fails this condition, the designer must obtain additional native structure or change the requested answer. A coordinate convention cannot repair an ill-defined native use.

Conversely, a numerical answer may depend on a source-supplied reference. That is legitimate when the reference is part of the native state and is transported with it.

### 1.2 Output names and point selection are different interfaces

The basic information theorems below use a common answer interface: truth values, numbers, native names, or native expressions whose meanings are specified.

If the reader instead points to a drawn point, the construction must establish its correspondence to a native point. For each possible source-and-drawing situation \(\omega\), let \(\eta_\omega(a)\) be the native denotation of the reader's output token. Correctness is
\[
V(x_\omega,q_\omega,\eta_\omega(a)).
\]
The correspondence must be supplied by the actual construction or an accessible identification procedure. It is not an uncharged inverse-map oracle.

This distinction prevents two errors. The same screen pointer can denote different native points in different valid drawings. Conversely, locating a correct point does not automatically reveal an otherwise unavailable native identifier.

### 1.3 Three kinds of geometric choice

| Choice | Exact test | Consequence |
|---|---|---|
| Coordinate normalization | Holding the actual native state fixed, changing it with an available decoder within the permitted interface and budget preserves every licensed native answer | It is a gauge choice |
| Native reference | Its value is legitimately supplied or acquired, and different values can change a licensed answer | Retain its relevant information or an equivalent substitute |
| Accidental feature | It can change while all required native data and disclosed references stay valid | It cannot support the disputed reading |

An affine layout promise can retain affine information without a literal infinity dot. A correctly computed answer mark can retain information otherwise supplied by a frame. Both require a verified source-to-drawing relation.

## 2. The source-level criterion

### Theorem 1 — Information needed for a native answer

Let \(o(x,q)\) be everything available at a given interface, including query identification. For a possible observation \(t\), define
\[
K_t=\{(x,q):o(x,q)=t\}.
\]

A deterministic answer based only on \(t\) is correct exactly when it chooses
\[
d(t)\in\bigcap_{(x,q)\in K_t}W(x,q).                 \tag{1}
\]

Thus, for a functional use,
\[
o(x,q)=o(y,r)\quad\Longrightarrow\quad
u(x,q)=u(y,r).                                      \tag{2}
\]

**Proof.** One observation produces one output. Correctness requires that output to be accepted in every compatible state. This is precisely membership in the displayed intersection. Conversely, choosing an element of each nonempty intersection defines a correct information-level decoder. For finite interfaces this is an effective finite choice; in general the conclusion is set-theoretic and does not assert computability or physical realizability. ∎

For nondeterministic construction, auxiliary choices, or measurement uncertainty, replace \(K_t\) by all legal situations capable of producing \(t\). The same proof applies. For point-selection outputs, use the accepted token sets
\[
\{a:V(x_\omega,q_\omega,\eta_\omega(a))\}
\]
before taking intersections.

Apply this theorem twice:

1. At the **source acquisition interface**: can the constructor determine the needed native information?
2. At the **reader interface**: did the construction retain enough information for the permitted readback?

A picture cannot recover an unobserved source parameter merely by displaying a symbol for it.

### 2.1 The criterion derives distinctions before deriving geometry

For functional uses with an identified query family, define the task profile
\[
p_x=(u(x,q))_{q\in Q}.
\]
Then
\[
x\equiv_U y\quad\Longleftrightarrow\quad p_x=p_y.
\]

The native equations, query family, and answer checker determine this equivalence. No metric or frame occurs in its definition. Any complete interface for the use must distinguish unequal profiles. Required structural distinctions \(F\) impose additional obligations; they cannot be discarded merely because one query does not need them.

For witness uses there need not be a quotient by pairwise compatibility. For example,
\[
W_1=\{a,b\},\quad W_2=\{b,c\},\quad W_3=\{a,c\}
\]
have pairwise nonempty intersections but no common witness. Equation (1), rather than a pairwise test, is the exact criterion.

### Theorem 2 — Deriving sufficient reference sets

Suppose the possible native situations are finite. Let \(o\) be the existing observation and \(r_1,\ldots,r_m\) the additional observations that the subject or user can actually supply.

This menu can be generated from every permitted named-part access or measurement program within a bound. It need not be a list of references already selected as relevant to the use.

For a set \(B\) of situations in one \(o\)-fibre, call \(B\) bad when
\[
\bigcap_{x\in B}W(x)=\varnothing.
\]
Define
\[
\operatorname{Sep}(B)
=\{i:r_i\text{ is not constant on }B\}.
\]

A subset \(J\subseteq\{1,\ldots,m\}\) is sufficient exactly when
\[
J\cap\operatorname{Sep}(B)\ne\varnothing
\quad\text{for every bad }B.                         \tag{3}
\]
It suffices to test inclusion-minimal bad sets.

**Proof.** If no selected reference separates a bad \(B\), all its situations remain in one observation fibre, contradicting (1). Conversely, an observation fibre with empty witness intersection is itself a bad set on which every selected reference is constant, contradicting (3). Every bad finite set has an inclusion-minimal bad subset. ∎

For functional answers, minimal bad sets are pairs with unequal answers. For general witness uses, larger sets are necessary. A bad set with \(\operatorname{Sep}(B)=\varnothing\) proves impossibility even if every permitted reference is disclosed.

Effective computation of these sets additionally requires a finite answer interface or a decision procedure for emptiness of the relevant witness intersections. Finite native states and decidable individual witness checking alone do not supply that procedure.

This selects references from native information requirements, not from visual salience. A datum need not become a literal mark: it can be encoded by a verified placement rule, a recoverable configuration, or a precomputed answer when that implementation is allowed. Physical realization is checked separately.

If observations may be acquired adaptively, replace fixed subsets by permitted decision trees and apply (1) to every leaf. A bound on tree depth makes that search finite. The static hitting-set statement does not claim optimality among adaptive strategies.

### 2.2 A group-theoretic form that starts from the use

Suppose a group \(G\) acts on possible native enrichments of a fixed reduct and on their task profiles. On one transitive family of profiles, choose \(p\) and derive
\[
K=\operatorname{Stab}_G(p).
\]
The profile family is \(G/K\).

For a homogeneous native reference type \(G/L\), an equivariant map
\[
G/L\longrightarrow G/K
\]
exists exactly when
\[
L\subseteq gKg^{-1}
\quad\text{for some }g\in G.                         \tag{4}
\]

**Proof.** The image of \(eL\) is some \(gK\), which must be fixed by \(L\). This is equivalent to the inclusion. Conversely, under that inclusion the map \(hL\mapsto hgK\) is well-defined and equivariant. ∎

Here \(K\) is derived from the complete native use; a proposed frame has not been selected first. A finer reference can retain redundant information, which a decoder may ignore.

Equation (4) is only a type-level test. The actual supplied datum must be proved to map to the actual native task profile. An arbitrarily chosen projective frame does not identify an unknown native infinity. Different joint source/reference situations can also occupy different \(G\)-orbits. Equation (1) remains the global test.

## 3. Jointly derive placement, marks, and readback

An information criterion alone does not choose a physical implementation. The next step is a synthesis problem over the operations that are actually available.

### Theorem 3 — Complete bounded joint synthesis

Assume:

1. Each candidate's complete universally quantified totality and correctness obligation is decidable, including all legal native states, queries, acquisition outcomes, auxiliary choices, measurement outcomes, and required redraws. This holds in particular when all those domains are finite and explicit.
2. Admissible acquisition strategies, drawing-construction programs, retained-reference encodings, reader programs, and native decoders form a computably generated finite list with known exhaustion under the budget.
3. Every primitive has an exact specified meaning, including its domain, degeneracies, output type, and cost.
4. Required native relations, operations, and redraw obligations are decidable for each candidate. Resource vectors are computable, and budget and dominance tests are decidable.

Then there is a terminating sound and complete procedure that returns every nondominated admitted resource vector with at least one realizing design, or proves that no admitted design exists.

**Procedure.**

1. Form the native obligations: accepted answers, required distinctions, and compatibility under source changes of description. When its hypotheses permit effective intersection tests, use Theorem 1 to derive source-data conflicts as pruning evidence; this pruning is not required for completeness.
2. Enumerate admissible source acquisition strategies. Keep their exact costs and the data each can obtain.
3. Enumerate type-correct constructor, disclosure, reader, and decoder programs together. Positions, primitive choices, and which supplied reference values are retained are search variables.
4. Check each candidate on every legal input, query, acquisition outcome, auxiliary choice, and required redraw, either by finite exhaustive evaluation or by the stipulated universal decision procedure.
5. Reject unless the candidate is defined everywhere required, preserves and reflects every required relation, respects every required operation, and always returns an accepted native answer.
6. Compute its complete resource vector. Retain all feasible vectors that are not strictly dominated in the stated partial order, with a corresponding runnable construction and decoder.
7. For an excluded candidate, retain a violating native situation or failed operation. Exhaustion proves absence only within the enumerated budget and language.

**Proof.** Every check is decidable and the candidate set is finite. Every returned candidate satisfies all obligations checked in step 5. Every admissible solution appears in step 3 and passes those checks. Finite vector comparison gives precisely the nondominated alternatives. ∎

The physical language specifies capabilities, not which one must carry a native operation. For example, it may permit joins, meets, comparisons, disjoint regions, and labelled points. The solver assigns their native roles through preservation and readback constraints.

If a native operation \(f\) is to be implemented directly by a physical program \(P\), one possible synthesis constraint is
\[
e(f(a_1,\ldots,a_k))
=P(e(a_1),\ldots,e(a_k);r).
\]
Both \(e\), \(P\), and the retained data \(r\) are unknown. If only a particular use must be answered, impose its acceptance relation instead; preserving every operation could otherwise exclude valid cheaper designs.

If a design claims that native equations hold on an entire geometric domain, check that stronger assertion on the entire domain. Checking a finite encoded subset cannot establish it.

### 3.1 Uniformity on unfamiliar inputs

For an input family, the required quantifier order is
\[
\exists\text{ one acquisition/construction/readback program}\;
\forall x,q\;\text{correctness}.                    \tag{5}
\]
A different unconstrained lookup table for every tested drawing does not prove (5).

Hardcoding is neither a free solution nor intrinsically forbidden. If exact answer labels or source tables are allowed, count their source access, stored data, identification, and reader costs. If those mechanisms are disallowed, prohibit them explicitly in the operational language. Renaming a table into geometric coefficients does not erase its storage cost.

### 3.2 Bounded semialgebraic synthesis

A useful infinite-state case is recognizable syntactically:

- The source laws, access relations, geometric constraints, and native answer relation are finite Boolean combinations of polynomial equalities and inequalities with rational or real-algebraic coefficients.
- Dimensions and program lengths are bounded.
- Primitive graphs, branches, and all required nondegeneracy conditions are semialgebraic.
- Program parameters have a specified executable interpretation.

For each bounded discrete program shape, correctness is a first-order sentence over the reals. Its characteristic order is
\[
\exists\theta\;\forall x,q,d,z,t\;
\bigl(
\operatorname{Legal}(x,q)\land
\operatorname{Access}_\theta(x,d)\land
\operatorname{Build}_\theta(d,z)\land
\operatorname{Read}_\theta(z,q,t)
\Rightarrow
V(x,q,\operatorname{Decode}_\theta(t))
\bigr).                                           \tag{6}
\]
Add totality, source-reference binding, structural fidelity, and the requested redraw conditions. With nondeterministic primitives, every permitted output must satisfy correctness.

Here the reader receives only the permitted query identification. If the native query record has additional inaccessible fields, replace its reader argument by a separate variable \(\bar q\) constrained by \(\operatorname{QueryView}(x,q,\bar q)\); do not pass the full native record to the reader.

Effective quantifier elimination over real closed fields decides these sentences. When real-algebraic parameters and their exact placement are admitted, one can extract algebraic parameter values from a nonempty feasible set. This is an application of real-algebraic decision procedures, not a new general decision theorem. [S1]

Two restrictions matter:

- A semialgebraic existence witness is not automatically constructible by an unmarked straightedge. The constructor must implement it, or algebraic placement must explicitly be available.
- Quantifying over arbitrary **rational** parameters is not the same decision problem as quantifying over real parameters. A finite rational coefficient pool can be enumerated; no general unbounded rational-feasibility claim is made here.

For arbitrary source theories, unbounded programs, transcendental operations, or extra topological requirements outside this syntax, use a specialized representation theorem, a sound proof search, or a stated partial method. A search timeout proves nothing.

## 4. Exact limits and the meanings of failure

### 4.1 Information failure is independent of the medium

If two legal native situations have identical actual source observations and disjoint acceptable answers, no deterministic renderer and decoder using only those observations can solve both. With the same random choices, a randomized zero-error protocol has the same problem.

A valid response is then a witness pair or bad set, together with one of:

- an additional permitted source observation separating it;
- an additional native promise excluding a completion;
- a weaker answer, such as a set of possible values;
- a weaker permitted output, or a new source-acquisition operation that actually supplies additional information.

One must not silently choose the missing native fact.

A different physical reading applied to the same source-derived information cannot by itself remove this obstruction. It can remedy a reader-capability failure only after the necessary source information is available.

### 4.2 No unrestricted terminating designer

There is no total algorithm deciding existence for all computably specified briefs, even when every individual native answer is decidable.

Given a machine \(M\), use native inputs \(n\in\mathbb N\), identity changes of description, and the total native answer
\[
u_M(n)=
\begin{cases}
0,&n=0,\\
1,&n>0\text{ and }M\text{ halts within }n\text{ simulated steps},\\
0,&\text{otherwise}.
\end{cases}
\]
Take the budget to permit only one input-independent bit as the answer channel. There are no additional structural obligations. Each \(u_M(n)\) is computed by bounded simulation.

A correct constant answer exists iff \(M\) never halts. If it never halts, constant \(0\) works. If it halts, the answer at \(0\) is \(0\) and at sufficiently large \(n\) is \(1\), so neither constant works. A universal existence decider would decide nonhalting and hence halting, contradicting the diagonal halting argument.

For completeness, if \(H(p,x)\) decided whether program \(p\) halts on input \(x\), define \(D(p)\) to loop when \(H(p,p)\) predicts halting and to halt otherwise. Applying \(D\) to its own program description contradicts either prediction.

This is a restricted subproblem of arbitrary brief synthesis. It does not claim that the finite or semialgebraic classes above are undecidable. If a task additionally requires a faithful record of \(n\), an independent exact record can be permitted while its inspection by the answer channel is prohibited; the same argument concerns the expressly restricted reading operation.

### 4.3 Distinguish the verdicts

| Verdict | Required evidence |
|---|---|
| Native use is not defined by the stated subject | An allowed native symmetry changes a purported unique answer |
| Actual data are insufficient | Compatible native states with no common accepted answer |
| Data are sufficient but the physical interface is insufficient | A constructibility, finite-transcript, precision, or realization obstruction |
| No design satisfies a stated finite policy | Complete finite exhaustion or an equivalent exact solver certificate |
| One proposed drawing fails | A violating input or redraw; this does not exclude other depictions |
| Method is outside scope | A failed recognition condition; this is not an impossibility theorem |

## 5. Projective intervals: derive the affine information and then implement it

### 5.1 Source equations force the direct midpoint geometry

Suppose the native use is the midpoint operation on all pairs in an ordered affine interval. A direct scalar layout preserving this operation must satisfy
\[
h((x+y)/2)=\bigl(h(x)+h(y)\bigr)/2.
\]

Normalize the endpoints by \(h(0)=0,h(1)=1\), and assume \(h\) is increasing. Repeated bisection gives
\[
h(k/2^j)=k/2^j.
\]
For any \(x\), bracket \(x\) by successive dyadic rationals and use monotonicity. The brackets shrink to \(x\), so \(h(x)=x\). Undoing the normalization gives \(h(x)=ax+b\), \(a>0\).

Thus the native operation itself forces an affine class for **direct midpoint-preserving layouts**. The derivation does not start by announcing that a ruler is meaningful. In the projective completion of a line, this affine class determines the removed point \(I\), its infinity. Equivalently, among projectivities the subgroup preserving that point has affine coordinate formulas.

This does not exclude nonlinear encodings with an adjusted decoder. Those are competing designs with different retained information and reader work.

For the complete midpoint task profile, distinct choices of \(I\) give distinct profiles: from any distinct \(A,B\) and their midpoint \(M\), the harmonic-conjugate relation below recovers \(I\). Therefore the subgroup \(K\) in §2.2 is exactly the stabilizer of native infinity. For intrinsic cross-ratio queries, no affine enrichment is needed.

### 5.2 The endpoint obstruction is complete

For \(k>0\),
\[
f_k(x)=\frac{kx}{1+(k-1)x}
\]
fixes \(0,1\), has positive denominator on \([0,1]\), and is strictly increasing there.

Given \(x,y\in(0,1)\), set
\[
k=\frac{y(1-x)}{x(1-y)}.
\]
Then \(f_k(x)=y\). Hence the endpoint-preserving projective transformations act transitively on the interval interior. No interior point is an invariant canonical choice from endpoints alone.

In particular,
\[
f_2(1/2)=2/3,\qquad f_2(\infty)=2.
\]
After this redraw, the screen midpoint \(1/2\) denotes the native point
\[
f_2^{-1}(1/2)=\frac{1/2}{2-1/2}=\frac13.
\]
The apparent midpoint fails. The attainable reading “this point lies between the endpoints” survives.

A bare ordered interval has an even larger reparameterization freedom. Order does not by itself define either a midpoint or a cross-ratio.

### 5.3 Harmonic readback from a genuine reference

Use the convention
\[
\operatorname{cr}(A,B;C,D)
=\frac{(c-a)(d-b)}{(c-b)(d-a)}.                     \tag{7}
\]
In homogeneous coordinates replace differences by \(2\times2\) determinants. A projectivity multiplies each determinant by the determinant of its defining matrix; the factors cancel. This proves projective invariance.

Given native infinity \(I\), the native affine midpoint is the unique point \(M\) satisfying
\[
\operatorname{cr}(A,B;M,I)=-1.                    \tag{8}
\]
For finite screen coordinates,
\[
m=\frac{i(a+b)-2ab}{2i-a-b}.
\]
A zero denominator denotes screen infinity. If \(i=\infty\), equation (8) reduces to \(m=(a+b)/2\). This is the classical harmonic midpoint construction. [S2]

For \(a=0,b=1\),
\[
m=\frac{i}{2i-1}.
\]
Thus \(I=\infty\) gives \(M=1/2\), while \(I=2\) gives \(M=2/3\).

**Interval qualification.** An arbitrary point \(I\ne A,B\) defines an affine chart, but not necessarily the same interval arc. To preserve the stated interval and its between relation, \(I\) must lie outside that interval. For example, \(I=1/4\) gives \(M=-1/2\), which is not between \(0\) and \(1\) in the displayed interval.

### 5.4 Explicit finite straightedge construction

Assume \(A,B,I\) are distinct finite labelled points on the drawn line \(\ell\). Choose auxiliary points away from the degeneracies below.

1. Choose \(L\notin\ell\), and draw \(LA,LB\).
2. Choose \(T\in LA\), with \(T\ne A,L\).
3. Construct \(N=IT\cap LB\).
4. Construct \(P=AN\cap BT\).
5. Construct \(M=LP\cap AB\).

With \(AB\) already drawn, this uses six joins and three intersections, plus the two auxiliary choices.

For an exact verification, normalize
\[
A=(0,0),\ B=(1,0),\ I=(i,0),\
L=(0,1),\ T=(0,t).
\]
Calculation gives
\[
N=\left(\frac{i(t-1)}{t-i},\frac{t(1-i)}{t-i}\right),
\quad
P=\left(\frac{i(t-1)}{1-2i+it},
         \frac{t(1-i)}{1-2i+it}\right),
\]
and
\[
LP\cap AB=\left(\frac{i}{2i-1},0\right).
\]
The answer is independent of the auxiliary choice \(t\).

For this finite screen chart, exclude \(i=0,1,1/2\) and
\(t=0,1,i,2-1/i\). These avoid coincident defining points and intersections at screen infinity. A different chart or an admissible alternative construction handles a required native result that otherwise lies at screen infinity.

A concrete choice is
\[
I=(2,0),\quad L=(0,1),\quad T=(0,3),
\]
which gives
\[
N=(4,-3),\quad P=(4/3,-1),\quad M=(2/3,0).
\]

The native decoder returns the point characterized by (8), or the native expression \(\operatorname{Harmonic}(A,B,I)\) when that is the accepted witness format. A numeric native coordinate or a separate native identifier requires the corresponding identification interface.

A finite workspace must accommodate the construction. The displayed example fits a specified bounded rectangle; the formula does not promise a fixed-size workspace for every arbitrary projective placement.

### 5.5 Exactly what must remain visible or guaranteed

| Native information and allowed reading | Valid implementation | Retain |
|---|---|---|
| Affine structure; a bisection primitive or operations sufficient to construct a half-length | Use an affine layout and bisect its displayed segment | Verified affine-layout promise |
| Affine structure; unmarked straightedge reading | Map native \(I\) to a finite labelled point and use §5.4 | Location and identity of \(I\), or equivalent usable geometry |
| Constructor can acquire and compute the answer; answer marks allowed | Mark the correctly computed midpoint | Its certified native association |
| Bare projective interval with endpoints | Read betweenness | Endpoint identities and the interval arc |
| Four specified projective points | Read or test cross-ratio | Four identities and projective fidelity |

A literal ideal screen point is not a finite straightedge mark. The finite-reference implementation places native infinity at a finite screen location. Merely writing “infinity” on a screen axis supplies neither a source reference nor a usable join.

If native infinity is hidden and arbitrary projective layouts remain allowed, the identical retained endpoints \(0,1\) are compatible with both \(I=\infty\) and \(I=2\). Their correct midpoint locations differ. This is Theorem 1's information obstruction.

Hiding the infinity dot is harmless if a verified affine-layout promise or an equivalent accessible configuration retains its relevant information. The necessity is informational, not a universal requirement for a particular graphical mark.

### 5.6 A surviving reading without affine reference

For the specified quadruple
\[
A=0,\quad B=1,\quad C=1/3,\quad D=2/3,
\]
equation (7) gives \(\operatorname{cr}=1/4\). Under \(f_2\),
\[
(A,B,C,D)\mapsto(0,1,1/2,4/5),
\]
and the value remains \(1/4\).

If exact numerical length ratios are available, compute (7); an unknown common length calibration factor cancels. If only an unmarked straightedge and exact incidence tests are available, an attainable Boolean query is
\[
\operatorname{cr}(A,B;C,D)=-1:
\]
use §5.4 with \(I=C\), construct only the finite intermediate points \(N,P\), and test whether \(L,P,D\) are collinear. Choose auxiliary points avoiding the intermediate degeneracies. This gives the correct test even when the harmonic conjugate is at screen infinity: the last intersection need not be formed. The implementation uses a chart in which the four supplied query marks are finite. Here \(C\) is a query argument, not an invented infinity.

Exact real-valued cross-ratio output is not implied merely by possessing a straightedge. Physical numerical measurements require an error model.

### 5.7 Why a trivial stabilizer does not finish the design

Three distinct projective points have trivial stabilizer on their line. Nevertheless, a rational projective frame and straightedge joins/meets do not construct the point with normalized affine coordinate \(\sqrt2\).

Joining points and meeting lines use homogeneous cross products. Starting from rational coordinates, these operations preserve rationality. If a construction permits arbitrary generic auxiliary choices and must work for every such choice, choose rational auxiliary points outside its finitely many algebraic degeneracies. Its output is rational, hence cannot be \(\sqrt2\).

This concerns physical point construction with no additional premarked answer or root-construction primitive. Returning a symbolic expression or printing a precomputed answer is a different admitted procedure and must be costed separately.

## 6. Order and measure: derive the quantity without supplying an affine frame

This case starts with native order, Boolean operations, and any genuinely supplied quantitative observations. It does not start with a metric, an affine chart, or a physical area standard.

### 6.1 An order use needs no area interpretation

For a finite poset \(P\), choose pairwise disjoint nonempty planar rectangles \(C_y\), one per \(y\in P\), and define
\[
D(x)=\bigcup_{y\le x}C_y.
\]
Then
\[
x\le z\quad\Longleftrightarrow\quad D(x)\subseteq D(z).
\]

**Proof.** Transitivity proves the forward implication. For the reverse implication, \(C_x\subseteq D(x)\); pairwise disjointness and nonemptiness imply that \(D(z)\) includes \(C_x\) only when \(x\le z\). ∎

All cell areas can vary independently through positive values without changing this order reading. Therefore order faithfulness alone does not warrant area ratios.

The reader must identify the union assigned to each queried native element. If that association is supplied by a full membership legend, it can require \(|P|^2\) membership entries. A picture of cells without the association does not answer a named-element query.

A finite structure can have legitimate derived numerical uses, such as counting its atoms. The claim is not that order or Boolean structure forbids every numerical invariant. It is that an unspecified mass or probability is not established by containment.

### 6.2 First determine whether the native measure can be known

Let a finite Boolean algebra have atoms \(a_1,\ldots,a_n\). Suppose the subject promises a positive additive measure but actual source observations give only
\[
Mw=b,\qquad w_i=\mu(a_i)>0.
\]
The compatible native weights form
\[
\mathcal W=\{w>0:Mw=b\}.
\]

For native elements identified by atom indicator vectors \(\alpha,\beta\), with \(\beta\ne0\), the requested ratio is
\[
r(w)=\frac{\alpha^\top w}{\beta^\top w}.
\]

The source-level condition is precisely that \(r\) be constant on \(\mathcal W\). This is a test about actual observations, before any geometric choice.

For a nonempty feasible set, select \(w_0\in\mathcal W\) and put
\(r_0=r(w_0)\). Then
\[
r\text{ is constant on }\mathcal W
\quad\Longleftrightarrow\quad
(\alpha-r_0\beta)^\top v=0
\quad\text{for every }v\in\ker M.                  \tag{9}
\]

**Proof.** Strict positivity permits sufficiently small positive and negative perturbations \(w_0+tv\) in every direction \(v\in\ker M\). Constancy and cross-multiplication give the right-hand condition. Conversely, every \(w\in\mathcal W\) differs from \(w_0\) by a kernel vector, so that condition gives \(\alpha^\top w=r_0\beta^\top w\). ∎

Equivalently, \(\alpha-r_0\beta\) belongs to the row span of \(M\), with its value at \(w_0\) equal to zero. For nonnegative weights with forced zeros, use the affine hull of the actual feasible set rather than assuming every direction in \(\ker M\) remains feasible.

All atom-to-total ratios are determined exactly when \(\mathcal W\) lies on one positive ray. A known positive total then makes \(\mathcal W\) a singleton. A total alone leaves \(n-1\) independent weight parameters.

This gives a concrete design procedure. Compute a kernel basis, test (9) for every required ratio, and select additional permitted native measurements that remove the relevant ambiguous directions. A finite menu of extra measurements can be searched exhaustively for minimum cost. Only then select how the determined quantities will be drawn.

If only one ratio is required, determining that ratio can be cheaper than determining every weight. A direct ratio mark or two calibrated bars can implement that use, provided the separately required Boolean distinctions are also retained. A full measure-proportional region encoding requires the full normalized weight vector.

### 6.3 Equally grounded completions with incompatible answers

Take the four-element Boolean algebra \(0,a,b,1\). The observed source data are its complete Boolean structure and
\[
\mu(1)=1.
\]
Both additive assignments
\[
(w_a,w_b)=(1/4,3/4),
\qquad
(w_a,w_b)=(3/4,1/4)
\]
satisfy every observation and promise. Yet
\[
\mu(a)/\mu(b)=1/3
\quad\text{or}\quad
3.
\]

No choice of geometric reference can discover which completion is actual. One extra native measurement of \(\mu(a)\) resolves this instance. A promise of equal atom weights resolves a different, explicitly strengthened brief. Reading only inclusion, returning the set of feasible ratios, or changing the task to atom counting are legitimate alternatives.

With merely strict positivity and a known total, the feasible ratio \(\mu(a)/\mu(b)\) ranges over all positive reals: set \(w_a=r/(1+r)\), \(w_b=1/(1+r)\). An apparently precise area ratio would therefore be an invented answer.

### 6.4 Derive proportional area from the required native use

The starting use is a ratio of additive native weights. Disjoint measurable regions are a candidate physical implementation because their area realizes zero and finite addition. If interval length or discrete counting is available instead, the same native atom equations yield the alternatives in §6.8. The source laws determine the required quantitative correspondence; the operation inventory and costs select its implementation.

Suppose all native ratios must be read as area ratios. Correctness requires
\[
\frac{\operatorname{area}D(A)}
     {\operatorname{area}D(B)}
=
\frac{\mu(A)}{\mu(B)}
\qquad(\mu(B)>0).
\]
Taking \(B=1\) forces
\[
\operatorname{area}D(A)=c\,\mu(A)
\quad\text{for one common }c>0.                   \tag{10}
\]
Thus proportionality is derived from the use, not assumed from the picture.

Native additivity gives
\[
\mu(A)=\sum_{a_i\le A}w_i.
\]
Choose pairwise disjoint half-open rectangles \(C_i\) of height \(1\) and width \(c w_i\), and define
\[
D(A)=\bigcup_{a_i\le A}C_i.                        \tag{11}
\]

The resulting assignment satisfies
\[
\begin{aligned}
D(A\vee B)&=D(A)\cup D(B),\\
D(A\wedge B)&=D(A)\cap D(B),\\
D(\neg A)&=D(1)\setminus D(A),\\
A\le B&\Longleftrightarrow D(A)\subseteq D(B),\\
\operatorname{area}D(A)&=c\,\mu(A).
\end{aligned}                                    \tag{12}
\]

**Proof.** Each native element is the join of exactly its atoms. The atom index sets obey union, intersection, and complement. Pairwise disjoint nonempty rectangles transfer those equations to planar sets and reflect inclusion. Rectangular area is additive on the disjoint rectangles, giving (10). ∎

The native ratio decoder is
\[
\operatorname{read}(A,B)
=\frac{\operatorname{area}D(A)}
       {\operatorname{area}D(B)}.
\]
The construction and decoder work uniformly for every admitted finite atom list and every query supplied with its atom membership. A new instance does not require a new interpretation of area.

With rational weights, exact arithmetic and rational-coordinate placement suffice to construct (11). If the input is an explicit Boolean table, atoms and membership must first be computed from that table; they are not uncharged input. If a query arrives as a native name instead of an atom mask, its membership association must be available to the reader.

### 6.5 References, identities, and null atoms

**Ratios.** No absolute area standard is needed: the common factor \(c\) cancels. The necessary information is the acquired relative weights, the certified proportional construction, and the identities of the regions being queried.

**Absolute native values.** One accessible native reference \(U\) with known \(\mu(U)>0\) gives
\[
\mu(A)=\mu(U)
\frac{\operatorname{area}D(A)}
     {\operatorname{area}D(U)}.                   \tag{13}
\]
A verified printed conversion factor is another implementation. Equation (13) presupposes the proportional construction; a physical swatch alone does not establish it.

**Zero weights.** Replacing a null atom by the empty set would identify distinct native elements. Unless the task explicitly identifies sets differing by null atoms, that is not faithful. Instead, assign every null atom a distinct designated point outside the positive rectangles. Its mathematical area is zero; its marker denotes that point, and the marker's ink is not part of the measured region. Equations (11)–(12) remain valid.

If the medium requires every atom to have positive area, a null atom is an impossibility witness for that medium. A point mark, an additional exact membership record, or an expressly permitted quotient changes the attainable result. If every weight is zero, all absolute values are zero and positive-denominator ratio queries are outside the legal query domain.

**Permitted rearrangements.** For the full area-ratio service, retain the atom identities, Boolean set equations, and one common proportionality factor between all atom areas and native weights. Atom shapes, positions, and ordering may change freely subject to these requirements and the selected physical readback's domain. A common invertible affine transformation is sufficient: each rectangular atom becomes a parallelogram whose area is multiplied by the same absolute determinant. It is not necessary; any rearrangement preserving the required relative areas works. A width-based decoder additionally needs its common-width-scale conditions. For absolute readback through (13), the marked native reference must be retained and transformed consistently, or the conversion metadata must be updated accessibly.

### 6.6 A single area standard fails in two different ways

#### Failure A: order faithfulness need not preserve native addition

For \(0,a,b,1\), draw
\[
\begin{aligned}
D(0)&=\varnothing,\\
D(a)&=[0,1)\times[0,1),\\
D(b)&=[2,3)\times[0,1),\\
D(1)&=[0,4)\times[0,1).
\end{aligned}
\]
This preserves and reflects every order relation. However,
\[
D(a\vee b)\ne D(a)\cup D(b).
\]
The areas are \(0,1,1,4\). Rescaling the total to area \(1\) gives atom areas \(1/4,1/4\), whose sum is not the depicted total.

Containment is an attainable correct reading. Additive equal-atom mass would give \(\mu(a)/\mu(1)=1/2\), while the tempting geometric reading is \(1/4\). The missing condition is preservation of native disjoint union, not instrument calibration.

#### Failure B: Boolean faithfulness and a fixed total do not select the intended measure

Partition the unit square into its left and right halves. Apply
\[
T(x,y)=(x^2,y).
\]
This bijection preserves unions, intersections, differences, and inclusions. It fixes the total square, whose area remains \(1\). Nevertheless, the left atom's area changes from \(1/2\) to \(1/4\).

The new geometric measure is still additive. It is the wrong measure for the native equal-weight task. The missing conditions are the relative atom weights.

Thus even full Boolean fidelity, an additive geometric area, and a correctly retained total standard do not suffice. The native measure must be linked to the depicted one by (10).

Failure A is a valid depiction under the order brief only. The two drawings before and after \(T\) in Failure B both satisfy the complete Boolean brief. Under the strengthened measured brief, the distorted drawing fails the required native use and is rejected; it is not credited as a cheaper correct solution.

### 6.7 A complete containment-and-area realization method

A restricted shape fitter is not the strongest comparator when arbitrary finite unions of regions are allowed.

Let a finite poset \(P\) and intended areas \(s_p\ge0\) be given. Require
\[
R_p\subseteq R_q\Longleftrightarrow p\le q,
\]
and require each non-inclusion to have a positive-area witness.

For every nonempty upward-closed subset \(U\subseteq P\), introduce \(z_U\ge0\). Exact realization is possible iff
\[
\sum_{U\ni p}z_U=s_p
\quad(p\in P),                                   \tag{14}
\]
and
\[
\sum_{\substack{U\ni p\\U\not\ni q}}z_U>0
\quad(p\nleq q).                                 \tag{15}
\]

**Necessity.** Partition the union of the regions according to the membership set \(U_t=\{p:t\in R_p\}\). Every such set is upward-closed by the required inclusions. Let \(z_U\) be the area with membership set \(U\). Equations (14)–(15) follow.

**Sufficiency.** For each positive \(z_U\), draw a separate rectangle \(C_U\) of area \(z_U\), and set
\[
R_p=\bigcup_{U\ni p}C_U.
\]
The equations give the areas, and (15) gives all required non-inclusions. ∎

There are at most \(2^{|P|}-1\) variables. With rational areas this is a complete rational linear-feasibility method. To handle strict inequalities, replace their right sides by one variable \(\varepsilon\), impose \(0\le\varepsilon\le1\), and maximize it. Feasibility with positive optimum is equivalent to (15). A rational feasible optimum yields rational rectangles.

If zero-area points may witness non-inclusion, retain the non-strict area equations. Choose distinct points \(t_p\) outside all rectangles and put \(t_p\in R_r\) exactly when \(p\le r\). This preserves every required inclusion and witnesses every missing one without changing areas. If Boolean operations must also be preserved, use native atom membership patterns rather than arbitrary upward-closed subsets.

Connectivity, convexity, prescribed contacts, and shape restrictions are additional conditions. They are not consequences of (14)–(15).

#### A sharper direct solution for this unrestricted setting

The linear system is useful when further membership-pattern restrictions are imposed. For the unrestricted finite-union setting just stated, it has a simpler complete characterization:
\[
p<q\Longrightarrow s_p<s_q,
\qquad
s_p=0\Longrightarrow p\le q\text{ for every }q.    \tag{16}
\]

**Necessity.** If \(p<q\), the reverse non-inclusion requires positive area in \(R_q\setminus R_p\), so \(s_q>s_p\). If \(p\nleq q\), its positive-area witness requires \(s_p>0\). Thus a zero-area element must be least.

**Sufficiency.** Put \(L=\{x:s_x>0\}\), \(I_p=\{x\in L:x\le p\}\), and \(m_p=|I_p|\). Choose a positive \(\varepsilon\) smaller than every applicable bound
\[
\frac{s_p}{m_p}\ (m_p>0),
\qquad
\frac{s_q-s_p}{m_q-m_p}\ (p<q).
\]
All displayed bounds are positive: for \(p<q\), the positive-weight element \(q\) belongs to \(I_q\setminus I_p\). One may take half the minimum of these bounds together with \(1\), so the empty-bound case is defined as well.

Set \(r_p=s_p-\varepsilon m_p\). These numbers are nonnegative and satisfy \(r_p\le r_q\) whenever \(p\le q\). Draw disjoint rectangles \(C_x\) of area \(\varepsilon\), one for each \(x\in L\), outside the strip with heights from \(0\) to \(1\). Define
\[
R_p=([0,r_p)\times[0,1))\cup\bigcup_{x\in I_p}C_x.
\]
Then \(\operatorname{area}R_p=s_p\) and all required inclusions hold. If \(p\nleq q\), condition (16) implies \(p\in L\), and \(C_p\subseteq R_p\setminus R_q\) gives a positive-area witness. ∎

For rational input areas and an already validated order table, this uses \(O(|P|^2)\) rational arithmetic operations and membership entries, apart from bit complexity. The accompanying code additionally validates transitivity by an \(O(|P|^3)\) table check. It is the stronger realization method for this unconstrained case; the exponential membership-pattern system is not needed to decide it.

If zero-area points may witness non-inclusion, even strictness in (16) is unnecessary. The exact criterion is ordinary monotonicity \(p\le q\Rightarrow s_p\le s_q\). Use
\[
R_p=([0,s_p)\times[0,1))\cup\{t_x:x\le p\},
\]
where the \(t_x\) are distinct points outside the strip. Area monotonicity is necessary; the displayed construction proves sufficiency and exact order reflection.

### 6.8 Other depictions of the same native measure

The additive law does not uniquely select area.

For an input already supplied as \(n\) exact atom weights and atom membership, the strip constructor reads those weights and uses \(O(n)\) rational additions to place their endpoints. A normalized total can reduce the independent weight data to \(n-1\) numbers. An explicit legend for \(m\) named queries can require \(mn\) membership entries. These acquisition and identification costs remain present even when the final reader performs only one ideal area-ratio operation.

| Implementation | Readback | Retain | Construction/reading cost |
|---|---|---|---|
| Weighted atom rectangles | Ratio of areas of named unions | Atom-to-region identities and proportionality contract | \(n\) rectangles; an area-ratio operation on the queried unions |
| Equal-height strips | Ratio of sums of widths | Atom membership and a common scale for widths | \(n\) intervals; up to \(n\) width readings and additions per query |
| Hierarchy with positive leaf weights and no unary internal nodes, arranged in leaf order | Length ratio for two native subtrees | Leaf order and node-to-interval association | Every subtree is contiguous; two length readings per ratio |
| Discrete tokens for rational weights | Ratio of token counts | Distinct token identities and native membership | Potentially many tokens; counting replaces metric measurement |
| Exact numerical labels | Sum weights and divide | Exact weights and membership | Reader arithmetic; no geometric quantity is needed |

For the hierarchy row, arrange leaves by a depth-first traversal and give each leaf its weighted interval. The leaves below each node form a consecutive block, so the node's interval length equals the sum of its leaf weights. The stated positivity and branching conditions ensure that different native nodes have different leaf sets and intervals; containment then reflects the ancestor order. With unary nodes or zero-weight leaves, retain additional identity and order information. The two-reading bound applies to subtree queries. Arbitrary Boolean-union queries still require membership information and summing the selected intervals, as in the previous row.

For rational \(w_i=u_i/L\), assign \(u_i\) distinct tokens to atom \(i\). The ratio of token counts equals the native ratio; \(L\) cancels. Null atoms require the separate identity marks or membership records specified in §6.5. Token size and position may change if identities and memberships remain identifiable. This replaces a metric requirement with discrete counting. It can cost much more space than rational labels: a count encoded in \(b\) binary digits can require order \(2^b\) unit tokens.

If all \(2^n\) Boolean elements must be individually named on the page, the naming burden can be exponential. The \(n\)-strip construction implicitly defines their unions; it does not make all their names visible for free.

### 6.9 Comparing is weaker than measuring an exact ratio

For explicit numerical answers with state-independent meanings, if the entire reader transcript consists of at most \(k\) ternary comparisons plus fixed labels, it has at most \(3^k\) possible leaves. A deterministic decoder therefore returns at most \(3^k\) distinct values. It cannot return every real ratio exactly. Returning an expression naming an unmeasured ratio is not computing its numerical value.

Even arbitrary finite transcripts over a finite alphabet yield only countably many different outputs. An exact arbitrary-real ratio oracle, exact source coordinates, a finite answer set, or an approximation contract changes the interface.

Similarly, if a unit region consists of exactly \(N\) equal pixels and only whole-pixel membership is permitted, its subregion ratios are \(j/N\). The ratio \(1/(N+1)\) is unattainable. Continuous area realizability does not remove a finite-resolution obstruction.

## 7. Comparison with the relevant existing methods

The methods below are substantive solutions to their stated inputs. The present criteria identify when those inputs are justified by the original brief and what their outputs must retain.

### 7.1 Invariance, equivariance, and stabilizers

An invariant scalar or an equivariant point construction certifies compatibility with a given transformation action. A reference stabilizer can rule out a canonical selection or show that a chosen frame removes a symmetry obstruction.

The source task profile first determines the distinctions and task stabilizer. The acquisition and reader fibres then check all compatible source states, including different orbits and disconnected feasible sets. Finally, the operation language checks constructibility. The rational-frame/\(\sqrt2\) example demonstrates why that last step cannot be omitted.

An encoding need not be strictly equivariant under a fixed action on screen coordinates. A layout algorithm can choose a normalization. What is required is that native readback respect the stated source changes and that every admitted gauge choice remain correct.

### 7.2 Projective and affine constructions

Projective geometry already gives the harmonic construction and cross-ratio invariance. Affine geometry already gives direct midpoint readback. They provide complete realizations for the corresponding supplied structures.

The additional design work here is explicit: the native midpoint equations derive the affine requirement; source access determines whether its information is available; and the selected physical interface decides between an aligned layout, finite infinity mark, or correctly computed answer mark. There is no claim that a new geometric midpoint theorem is needed.

### 7.3 The supplied project engines

The following comparisons are to commit 1595e0a, the version linked in the request.

| Method | What it already establishes | What remains to derive from this brief |
|---|---|---|
| Supported distance and rigidity certificates | For supplied squared distances, Euclidean feasibility and minimum embedding dimension; framework certificates under their stated rigidity hypotheses | Whether the native use warrants distance, which distances are actually known, and how the reader obtains the native answer |
| Finite discovery under specified geometries and program grammars | Joint search for embeddings and native operation/relation programs, with reflected negative relations, raw-domain equation checks, and a resource frontier | Source acquisition and disclosure constraints for references; a global readback contract for hidden native data |
| Relations entailed by pinned measurements | Global forced values, values fixed only on the selected connected region, or explicit changing paths in its admitted polynomial family | Which native readings and references the use requires in the first place |

The distance engine's exact Euclidean test is the appropriate comparator once a native squared-distance matrix \(D\) has been justified. With \(J=I-\mathbf1\mathbf1^\top/n\),
\[
G=-\tfrac12 JDJ
\]
must be positive semidefinite; its rank is the minimum Euclidean dimension. A factorization yields coordinates. Partial edge lengths require the engine's separate rigidity hypotheses; an infinitesimal rank calculation is not a global uniqueness proof. [S3]

The finite discovery engine already starts from native finite tables without initial coordinates. It is therefore an upstream synthesis method, not merely a checker for a hand-picked geometry. Its 31-profile compiler is bounded, while its universal rational matrix-affine results give stronger existence/obstruction theorems under their separate hypotheses. Those results should be used where applicable. The present formulation does not relabel finite exhaustion as universal geometric impossibility. [S4]

The pinned-readings engine already distinguishes global constancy from constancy on one connected branch and can enumerate reference releases. This is the relevant global comparison after readings have been identified. Its supported source forms are affine readings, squared affine readings, and specified common-metric quadratic readings; a different source family needs another solver. [S5]

### 7.4 Exact area-layout methods

For unrestricted finite unions and the exact containment/area requirements of §6.7, condition (16) is an if-and-only-if criterion with a direct rational construction. Equations (14)–(15) provide an alternative complete formulation that accommodates further membership-pattern restrictions. No circle-fitting approximation is needed.

When simple polygon boundaries and the relevant Euler-diagram conditions are required, Chow and Ruskey give a deterministic prescribed-area construction when the common-intersection region exists; without that condition their construction can produce self-intersecting curves. This is an exact geometric method once the native region weights have been supplied. [S6]

For rectangular partitions in which no four rectangles meet at one point, Eppstein, Mumford, Speckmann, and Verbeek characterize area-universality exactly: it is equivalent to the layout being one-sided, meaning every maximal interior segment is a full side of at least one rectangle. The theorem retains their combinatorial layout equivalence, not merely an unoriented contact graph. It applies when that structure must survive every positive area assignment. It does not infer native weights or establish their accessibility. [S7]

For a tree hierarchy, treemap algorithms already allocate rectangular areas from supplied weights. Squarified treemaps additionally pursue aspect-ratio objectives. That optimization concerns the arrangement after the quantitative semantics have been fixed; it does not derive the native measure. [S8]

No method is declared universally best across different contact constraints, operation languages, or resource orders. Competing depictions must preserve the same required native distinctions and answer the same native queries before their costs are compared.

## 8. Mathematical warrant, calibration, and reader evidence

These are separate claims.

1. **Mathematical warrant:** the native acceptance relation follows from source laws, actual acquired data, the construction, retained information, and permitted reading steps. Equations (8), (10), and (12) are examples.
2. **Physical calibration and precision:** an actual instrument approximates the ideal operation with a stated error or resolution. Calibration cannot supply missing native additivity or identify a hidden native infinity.
3. **Human performance:** a person can reliably identify the relevant marks, perform the operations, and interpret the result in a stated time. No theorem in this report establishes such an empirical claim.

For a nonnegative numerator measurement \(a\in[a_-,a_+]\) and positive denominator measurement \(b\in[b_-,b_+]\), with \(b_->0\), a sound reported ratio interval is
\[
\left[\frac{a_-}{b_+},\frac{a_+}{b_-}\right].
\]
If a measurement transcript is compatible with two exact answers differing by more than \(2\epsilon\), no single result is within absolute error \(\epsilon\) of both. This is Theorem 1 applied to tolerance-defined acceptable answer sets.

A cost report must identify what its unit-cost primitives assume. “One area measurement” is not “one visual glance,” and “one exact coordinate” can encode unbounded information if precision is uncharged.

The concrete drawing supplied with this report is a view of exact formulas. Its raster pixels are illustrative; the rational formulas and checker establish the exact values.

## 9. Recognition and closure of the request

A designer can use the following decision sequence without presupposing the answer geometry.

1. **Check native meaning.** Verify transport of the required answers under the specified changes of description. If it fails, exhibit the symmetry obstruction.
2. **Check actual source access.** Compute task profiles, witness intersections, or a specialized identifiability condition such as (9). If it fails, exhibit incompatible native completions.
3. **Derive additional information.** Use the reference hypergraph for finite possibilities, a task stabilizer for a homogeneous family, or kernel directions for partially observed additive measures.
4. **Recognize a realization class.** Finite bounded operations with decidable outcome checks permit Theorem 3; bounded semialgebraic programs permit (6); finite additive measures permit (11); unrestricted finite containment/area constraints permit (16), or ordinary monotonicity with point witnesses; extra membership constraints can use (14)–(15); supplied distance data permit the relevant distance solver.
5. **Synthesize and verify readback.** Obtain a uniform construction and decoder, including the actual native identification relation. Check negative relations and degenerate inputs, not just successful examples.
6. **State the redraw contract and costs.** Identify preserved labels, proportions, incidence constraints, or layout promises; list what can change without changing an accepted answer.
7. **Use another method only when a recognition condition fails.** Give its exact scope. Do not turn failure of one profile, one layout shape, or one search bound into a universal impossibility.

| Request item | Resolution |
|---|---|
| Derive geometric relations and references from the native use | Task profiles, reference hyperedges, the derived task stabilizer, and joint operational synthesis |
| Distinguish coordinates, supplied references, and accidental geometry | §1.3 and the explicit redraw contracts |
| Recover an answer on an unfamiliar instance | Uniform program quantifier (5), exact native decoders in §§5–6 |
| Resolve the projective midpoint discriminator | Endpoint no-go, harmonic construction, hidden-reference alternatives, and interval qualification |
| Give a reference-free surviving reading | Projective cross-ratio and betweenness, under their exact interfaces |
| Withhold the diagnostic's crucial affine choice in another setting | Native Boolean/order data and partially observed additive weights; geometry derived afterward |
| Explain why one area standard is insufficient | Separate union-preservation failure and wrong-weight additive failure |
| Exhibit equally grounded incompatible inputs | Two affine completions and two equal-total additive measures |
| Identify observations or alternatives that change the result | Finite native infinity, affine promise, actual weight measurements, weaker queries, tokens, or exact labels |
| Compare serious realization methods | Project engines, exact region feasibility, Euler-area construction, rectangular area-universality, treemaps |
| Account for physical capability and cost | Exact primitive contracts, source/readback separation, counts, precision and finite-transcript obstructions |
| State limits without demanding a geometry classification | Complete bounded methods, recognized algebraic subclasses, and unrestricted undecidability |

Within these recognized classes, the result supplies a construction and native decoder or a proved obstruction with its exact scope. Multiple correct depictions can remain; their resource order determines which to select. Unrestricted briefs need not admit a terminating decision procedure, as §4.2 proves.

## Sources

All elementary criteria and example calculations are proved above. The following references support the named existing results and engine comparisons.

- **[S1]** Saugata Basu, *Algorithms in Real Algebraic Geometry: A Survey*, §§2.1 and 2.5. [Author-hosted PDF](https://www.math.purdue.edu/~sbasu/raag_survey2011_final-sep4-2014.pdf), [arXiv:1409.1534](https://arxiv.org/abs/1409.1534). Used for effective real quantifier elimination.
- **[S2]** University of Glasgow, *Harmonic pencils*, midpoint theorem. [University-hosted notes](https://www.maths.gla.ac.uk/wws/cabripages/klein/harmonic.html).
- **[S3]** Project distance/rigidity engine at commit 1595e0a: [README](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1595e0a/tools/engines/conic_rigidity/README.md), [certificate schema](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1595e0a/tools/engines/conic_rigidity/SCHEMA.md).
- **[S4]** Project finite discovery engine at commit 1595e0a: [README](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1595e0a/tools/engines/multipoint_carrier_discovery/README.md), [proofs](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1595e0a/tools/engines/multipoint_carrier_discovery/PROOFS.md), [schema](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1595e0a/tools/engines/multipoint_carrier_discovery/SCHEMA.md). Relevant results include bounded complete discovery and universal rational matrix-affine factorization.
- **[S5]** Project pinned-readings engine at commit 1595e0a: [README](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1595e0a/tools/engines/pinned_readings/README.md), [mathematical scope and review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1595e0a/archive/docs/research/addressed/Q143.md).
- **[S6]** Stirling Chow and Frank Ruskey, *Towards a General Solution to Drawing Area-Proportional Euler Diagrams*, Electronic Notes in Theoretical Computer Science 134 (2005), 3–18, DOI 10.1016/j.entcs.2005.02.017. [Author-hosted PDF](https://webhome.cs.uvic.ca/~ruskey/Publications/VennArea/Euler2004.pdf).
- **[S7]** David Eppstein, Elena Mumford, Bettina Speckmann, and Kevin Verbeek, *Area-Universal and Constrained Rectangular Layouts*, SIAM Journal on Computing 41(3) (2012), 537–564, Theorem 2, DOI 10.1137/110834032. [Author-hosted PDF](https://ics.uci.edu/~eppstein/pubs/EppMumSpe-SJC-12.pdf).
- **[S8]** Mark Bruls, Kees Huizing, and Jarke J. van Wijk, *Squarified Treemaps* (2000). [Paper](https://cgl.ethz.ch/teaching/scivis_common/Literature/squarifiedTreeMaps.pdf).

## Exact verification and figure

Run the accompanying checker with Python 3. It uses only the standard library:

~~~sh
python3 Q174-checks.py
~~~

It verifies a finite exhaustive family of reference-selection instances, rational projectivities and the harmonic construction, the displayed native-answer failures, Boolean identities and area ratios, zero-weight identity preservation, the additive-weight identifiability example, and the exact upward-closed membership construction.

The executed results were: 8,232 reference-selection cases; 210 cross-ratio invariance checks; 41 homogeneous harmonic-construction checks; 272 finite harmonic incidence tests; all 64 ordered pairs and 56 positive-denominator ratio queries in the three-atom Boolean example. The direct area constructor was checked on every labelled poset with one through four elements and every area assignment from \(\{0,1,2,3\}\): 57,332 assignments, comprising 2,038 exact constructions and 55,294 necessary-condition obstructions. All checks passed.

The optional figure can be regenerated with Matplotlib installed:

~~~sh
python3 Q174-checks.py --figure Q174-figures.png
~~~

The figure shows the corrected projective midpoint, an explicit straightedge construction, and two Boolean-faithful area depictions with the same total but different atom ratios. It illustrates why the semantic contract matters.

![Exact constructions and counterexamples](Q174-figures.png)


