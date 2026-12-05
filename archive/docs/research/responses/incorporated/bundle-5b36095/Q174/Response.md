Resolved in Q174-resolution.md[Q174-resolution.md](sandbox:/workspace/scratch/6eeace8d5b2d/Q174-resolution.md). The file includes proofs, explicit constructions, native decoders, reference requirements, redraw rules, costs, impossibility results, and comparisons with the three linked engines.

Supporting files: Q174-checks.py[Q174-checks.py](sandbox:/workspace/scratch/6eeace8d5b2d/Q174-checks.py), Q174-check-results.json[Q174-check-results.json](sandbox:/workspace/scratch/6eeace8d5b2d/Q174-check-results.json), and Q174-figures.png[Q174-figures.png](sandbox:/workspace/scratch/6eeace8d5b2d/Q174-figures.png).

## 1. The source-level criterion

The criterion starts with **which native answers the available information must distinguish**, before selecting a geometric operation or reference frame.

Let \(W(x,q)\) be the set of acceptable native answers or witnesses for state \(x\) and query \(q\). For an accessible observation \(t\), let \(K_t\) be all native situations compatible with that observation.

A deterministic reader can answer from \(t\) exactly when it can choose

\[
d(t)\in\bigcap_{(x,q)\in K_t}W(x,q).
\]

The proof is direct: the reader receives the same observation in every compatible situation, so its output must be accepted in every one. Conversely, any member of that intersection is a correct information-level answer.

For a unique answer \(u(x,q)\), this reduces to

\[
o(x,q)=o(y,r)\quad\Longrightarrow\quad
u(x,q)=u(y,r).
\]

This condition must hold at **both interfaces**:

- The constructor must acquire enough native information.
- The drawing must retain enough information for the reader.

A renderer can know a reference and fail to expose its relevant information. A drawing can also encode that information through a verified placement rule, without displaying the original reference as a separate mark.

For a drawing supporting every query, the native use determines the profile

\[
p_x=(u(x,q))_{q\in Q}.
\]

The equivalence \(x\equiv_U y\iff p_x=p_y\) identifies exactly which native distinctions the use requires. Required structural distinctions—such as order, incidence, or Boolean operations—remain additional obligations.

### Deriving which references matter

Suppose \(r_1,\ldots,r_m\) are additional observations the subject or user can actually supply. These can be generated from all permitted source-access programs within a bound; they need not be references already chosen as visually relevant.

Call a set \(B\) of situations **bad** when they have the same existing observation but

\[
\bigcap_{x\in B}W(x)=\varnothing.
\]

Define

\[
\operatorname{Sep}(B)
=
\{i:r_i\text{ takes different values on }B\}.
\]

A selected reference set \(J\) suffices exactly when

\[
J\cap\operatorname{Sep}(B)\ne\varnothing
\]

for every bad \(B\). Otherwise, some incompatible situations remain indistinguishable. Conversely, if every bad set is separated, every remaining observation class has a common acceptable answer.

For unique answers, bad pairs suffice. For general witnesses, they do not:

\[
W_1=\{a,b\},\qquad
W_2=\{b,c\},\qquad
W_3=\{a,c\}.
\]

Every pair intersects, but the three sets have no common witness. The report proves the corresponding finite reference-selection theorem and states the additional decidability condition needed to compute those intersections.

For outputs that select drawn points, the construction must establish the native-point correspondence. A screen pointer is not automatically a native identifier. Likewise, “return any valid witness” does not require an automorphism-fixed witness unless canonical selection is part of the requested use.

## 2. How the criterion produces a design

Information sufficiency alone does not establish that a straightedge, an area comparison, or another permitted operation can recover the answer.

The constructive result jointly searches for:

1. Source acquisition.
2. Drawing construction and placement.
3. Retained reference information.
4. Physical reading operations.
5. Native decoding.

Under a computably generated finite candidate list with known exhaustion, decidable universal correctness checks, and computable resource comparisons, this search is complete. It returns one design for every nondominated feasible resource vector, or proves that none satisfies the stated policy.

The checks include negative relations, degeneracies, auxiliary choices, and required redraws. The required quantifier order is

\[
\exists\text{ one construction and decoder}\;
\forall\text{ admitted native inputs and queries}.
\]

That supplies a uniform reading procedure for unfamiliar instances.

There is also a recognizable infinite-state case: bounded program families whose source laws, access relations, construction steps, and reading conditions are semialgebraic. Their correctness conditions can be decided by quantifier elimination over real closed fields. Real feasibility must still be distinguished from physical constructibility and from unrestricted rational-coordinate feasibility. [math.purdue.edu](https://www.math.purdue.edu/~sbasu/raag_survey2011_final-sep4-2014.pdf?utm_source=chatgpt.com)

An unrestricted terminating designer is impossible. Given a machine \(M\), define a total native answer that is \(0\) at input \(0\), and at positive input \(n\) records whether \(M\) halts within \(n\) steps. Restrict the answer channel to one input-independent bit. A correct design exists exactly when \(M\) never halts. Thus a universal feasibility decider would decide halting. This limitation does not affect the finite and semialgebraic positive results.

## 3. The midpoint discriminator

### The native midpoint operation derives the affine requirement

Suppose the use asks for native midpoints uniformly. A direct increasing scalar layout must satisfy

\[
h\!\left(\frac{x+y}{2}\right)
=
\frac{h(x)+h(y)}2.
\]

After normalizing \(h(0)=0\) and \(h(1)=1\), repeated bisection gives

\[
h(k/2^n)=k/2^n.
\]

Monotonicity then brackets every real \(x\) between increasingly close dyadic points, forcing \(h(x)=x\). Undoing normalization gives

\[
h(x)=ax+b,\qquad a>0.
\]

Thus the native operation forces an affine class for **direct midpoint-preserving layouts**. An affine chart has not been assumed merely because a screen happens to provide one.

This does not exclude nonlinear drawings with a compensating decoder. Those are alternative designs with different reference and reading requirements.

### Endpoints and order do not select a midpoint

The transformations

\[
f_k(x)=\frac{kx}{1+(k-1)x},\qquad k>0,
\]

fix \(0,1\) and preserve order on \([0,1]\). Given any \(x,y\in(0,1)\), choosing

\[
k=\frac{y(1-x)}{x(1-y)}
\]

gives \(f_k(x)=y\). Therefore no interior point is invariant under all endpoint-preserving projectivities.

For the specified transformation,

\[
f_2(1/2)=2/3.
\]

The screen midpoint after the redraw instead denotes

\[
f_2^{-1}(1/2)=1/3.
\]

Betweenness remains correct. Screen bisection does not.

### A genuine affine reference gives an exact decoder

Use

\[
\operatorname{cr}(A,B;C,D)
=
\frac{(c-a)(d-b)}{(c-b)(d-a)}.
\]

If native infinity \(I\) is supplied, the affine midpoint is characterized by

\[
\operatorname{cr}(A,B;M,I)=-1.
\]

For finite screen coordinates,

\[
m=\frac{i(a+b)-2ab}{2i-a-b}.
\]

When \(I\) is at screen infinity, this reduces to \(m=(a+b)/2\). This is the harmonic midpoint construction. [maths.gla.ac.uk](https://www.maths.gla.ac.uk/wws/cabripages/klein/harmonic.html?utm_source=chatgpt.com)

For \(A=0,B=1,I=2\),

\[
m=\frac{2}{4-1}=\frac23.
\]

The report also corrects a qualification in the diagnostic: **if the stated interval and its between relation must remain fixed, native infinity must lie outside that interval**. Merely requiring \(I\ne A,B\) defines an affine chart but can select a different interval arc. For example, \(I=1/4\) gives \(M=-1/2\).

### Explicit straightedge readback

With \(A,B,I\) finite and visibly identified:

1. Choose \(L\) off their line.
2. Choose \(T\in LA\), avoiding the stated degeneracies.
3. Construct \(N=IT\cap LB\).
4. Construct \(P=AN\cap BT\).
5. Construct \(M=LP\cap AB\).

This requires six joins and three intersections when \(AB\) is already drawn.

For

\[
A=(0,0),\ B=(1,0),\ I=(2,0),\
L=(0,1),\ T=(0,3),
\]

the exact intermediate points are

\[
N=(4,-3),\qquad P=(4/3,-1),\qquad M=(2/3,0).
\]

The report proves independence from the auxiliary choice, gives the nondegeneracy conditions, and distinguishes a native point answer from an otherwise inaccessible native identifier.

### What must be retained

| Implementation | Necessary retained information |
|---|---|
| Direct screen bisection | A verified affine-layout promise, plus an operation capable of constructing a half-length |
| Projective straightedge construction | A finite identified image of native infinity, or equivalent usable geometry |
| Precomputed answer mark | Correct acquisition, computation, and native association of that mark |
| Betweenness reading | Endpoint identities and the interval arc |
| Cross-ratio reading | Four specified point identities and projective fidelity |

An infinity dot is therefore not universally necessary. Its **information** is necessary for the midpoint use unless an admissible substitute retains it.

If infinity is hidden while arbitrary projective layouts remain allowed, the retained endpoints are compatible with \(I=\infty\) and \(I=2\), requiring different midpoint locations. No decoder of that retained drawing can solve both.

### Cross-ratio needs no affine infinity

For the projective quadruple

\[
(0,1,1/3,2/3),
\]

the cross-ratio is \(1/4\). Its image under \(f_2\) is

\[
(0,1,1/2,4/5),
\]

with the same value.

The source must actually supply projective structure: the order of four abstract points alone does not determine their cross-ratio.

Exact numerical readback also requires an appropriate operation. With an unmarked straightedge and incidence tests, an attainable Boolean use is testing whether the cross-ratio equals \(-1\). The report gives a finite test that remains valid even when the harmonic conjugate would lie at screen infinity.

## 4. Order and additive measure

This setting begins without an affine chart or an assumed interpretation of area.

### First determine whether the native quantity is available

For a finite Boolean algebra with atoms \(a_1,\ldots,a_n\), write

\[
w_i=\mu(a_i).
\]

Suppose actual observations give only

\[
Mw=b,\qquad w_i>0.
\]

For queried native elements with atom indicator vectors \(\alpha,\beta\), the desired ratio is

\[
r(w)=\frac{\alpha^\top w}{\beta^\top w}.
\]

Choose one compatible \(w_0\) and let \(r_0=r(w_0)\). The ratio is determined by the observations exactly when

\[
(\alpha-r_0\beta)^\top v=0
\quad\text{for every }v\in\ker M.
\]

To prove necessity, perturb \(w_0\) in both directions along a kernel vector; strict positivity permits sufficiently small perturbations. Constancy of the ratio forces the displayed equation. Conversely, every other compatible weight vector differs from \(w_0\) by a kernel vector, so the equation forces the same ratio.

This derives which additional native measurements are needed before choosing rectangles, lengths, or units.

For example, complete Boolean structure and \(\mu(1)=1\) are compatible with both

\[
(w_a,w_b)=(1/4,3/4)
\quad\text{and}\quad
(3/4,1/4).
\]

They require ratios \(1/3\) and \(3\). A physical area standard cannot discover which assignment is actual. One additional native measurement of \(\mu(a)\) resolves this instance.

### Native additivity yields several physical implementations

Disjoint measurable regions are an admissible candidate because their areas realize zero and finite addition. Interval lengths and discrete counts provide other candidates when those operations are available.

For an area implementation, draw disjoint rectangles \(C_i\) with

\[
\operatorname{area}(C_i)=c\,w_i
\]

and define

\[
D(A)=\bigcup_{a_i\le A}C_i.
\]

Then

\[
\begin{aligned}
D(A\vee B)&=D(A)\cup D(B),\\
D(A\wedge B)&=D(A)\cap D(B),\\
D(\neg A)&=D(1)\setminus D(A),\\
A\le B&\Longleftrightarrow D(A)\subseteq D(B),\\
\operatorname{area}D(A)&=c\,\mu(A).
\end{aligned}
\]

These statements follow from the native atom decomposition and the disjointness of the rectangles. Consequently,

\[
\frac{\operatorname{area}D(A)}
     {\operatorname{area}D(B)}
=
\frac{\mu(A)}{\mu(B)}.
\]

**Ratios require no absolute area standard:** \(c\) cancels.

For absolute values, a retained native reference \(U\) with known \(\mu(U)>0\) gives

\[
\mu(A)=\mu(U)
\frac{\operatorname{area}D(A)}
     {\operatorname{area}D(U)}.
\]

That equation presupposes the proportional construction. A swatch alone does not establish the native weights.

Null atoms require separate zero-area point marks or exact membership records. Replacing them by the empty set would identify distinct native elements without authorization.

### One area standard fails in two different ways

**Containment need not preserve native addition.** Draw two disjoint atom regions of area \(1\) each within a total region of area \(4\). The complete order of the four-element Boolean algebra can be preserved, while

\[
D(a\vee b)\ne D(a)\cup D(b).
\]

Normalizing the total to area \(1\) leaves the two atom areas at \(1/4\) each. The missing premise is preservation of disjoint union.

**Boolean fidelity need not preserve the intended measure.** Start with the unit square divided into equal left and right halves, and apply

\[
T(x,y)=(x^2,y).
\]

This bijection preserves all Boolean set operations and fixes the total square. Its total area remains \(1\), but the left atom’s area changes from \(1/2\) to \(1/4\).

The resulting geometric measure remains additive. It is the wrong additive measure for the equal-weight native use.

These are distinct failures; the report does not conflate them.

### What can be rearranged

For the complete area-ratio service, retain:

- Atom identities.
- The Boolean set equations.
- One common proportionality factor between depicted atom areas and native weights.
- The operational conditions needed by the selected reader.

Shapes, positions, and atom order may otherwise change. A common invertible affine transformation is sufficient because it multiplies every atom area by the same absolute determinant. More general rearrangements also work when they preserve the required relative areas.

For rational weights, distinct-token counting replaces metric measurement. Equal-height strips permit length-based readback. Exact numeric labels permit arithmetic. These alternatives preserve the same native quantitative use only when their membership and identification data are retained.

## 5. A sharper exact layout theorem

For a finite poset \(P\), suppose prescribed areas \(s_p\ge0\) must satisfy

\[
R_p\subseteq R_q\quad\Longleftrightarrow\quad p\le q,
\]

and every non-inclusion must have a **positive-area** witness.

With arbitrary finite unions of rectangles permitted, such a realization exists exactly when

\[
p<q\Longrightarrow s_p<s_q
\]

and

\[
s_p=0\Longrightarrow p\le q
\quad\text{for every }q.
\]

Thus strict native inclusion requires strictly increasing area, and a zero-area element must be least.

Necessity follows immediately from the required positive-area differences. For sufficiency, let

\[
L=\{x:s_x>0\},\qquad
I_p=\{x\in L:x\le p\},\qquad
m_p=|I_p|.
\]

Choose sufficiently small \(\varepsilon>0\) so that

\[
r_p=s_p-\varepsilon m_p\ge0
\]

and \(p\le q\Rightarrow r_p\le r_q\). Draw a base rectangle of width \(r_p\), and add one disjoint rectangle of area \(\varepsilon\) for each \(x\in I_p\).

The resulting region has area \(s_p\). Required inclusions hold. If \(p\nleq q\), the rectangle assigned to \(p\) belongs to \(R_p\setminus R_q\), providing the required positive-area witness.

The report gives an explicit rational choice of \(\varepsilon\). Given a validated order table, construction takes \(O(|P|^2)\) rational arithmetic operations and membership entries, apart from bit complexity.

If zero-area points may witness non-inclusion, the criterion simplifies further to

\[
p\le q\Longrightarrow s_p\le s_q.
\]

Use

\[
R_p=([0,s_p)\times[0,1))
\cup\{t_x:x\le p\},
\]

where the \(t_x\) are distinct points outside the strip. The point \(t_p\) witnesses every \(p\nleq q\).

This supplies a complete realization method for the unrestricted geometric class. Extra connectivity, convexity, contact, or shape requirements need additional methods.

## 6. Comparison and operational limits

The report compares the result with each linked engine at the specified commit:

- **Distance and rigidity methods** solve supplied metric realization problems. The prior question is whether the native use warrants that metric and whether its data are available.
- **Finite discovery under geometric grammars** already searches embeddings and native operation programs without initial coordinates. The additional obligations here are actual source acquisition, reference disclosure, and uniform native readback.
- **Pinned readings** already distinguish globally forced values from values fixed only on a selected connected branch. That distinction is essential when checking hidden-reference ambiguity.

For area layouts with stronger geometric requirements, the report also compares prescribed-area Euler constructions and the exact characterization of area-universal rectangular layouts. The latter requires the paper’s combinatorial equivalence and one-sidedness conditions; it is stronger than merely preserving an unoriented contact graph. [webhome.cs.uvic.ca](https://webhome.cs.uvic.ca/~ruskey/Publications/VennArea/Euler2004.pdf?utm_source=chatgpt.com)

Several operational limits remain explicit:

- A trivial stabilizer does not imply constructibility. Straightedge joins and meets from rational coordinates preserve rationality, so they cannot construct \(\sqrt2\) from a rational frame without another permitted resource.
- Length comparison alone does not supply exact bisection.
- For explicit numerical outputs, \(k\) ternary comparisons provide at most \(3^k\) transcripts. They cannot recover every real ratio exactly.
- A tree’s interval layout can identify distinct unary parent and child nodes unless separate identity/order information is retained.
- Mathematical correctness, instrument calibration, and human reading performance are separate claims.

The exact checker passed **8,232 reference-selection cases, 210 cross-ratio invariance checks, 41 harmonic-construction checks, 272 finite harmonic incidence tests**, and the Boolean-measure checks. For the direct containment-and-area theorem, it examined **57,332 area assignments** across every labelled poset with one through four elements, verifying **2,038 constructions and 55,294 necessary-condition obstructions**.
