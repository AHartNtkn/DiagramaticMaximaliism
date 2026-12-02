# Compositional spatial proofs and exact nonlinear repair

The package supplies claim-only depth-five spatial incidence
proofs, claim-only depth-seven sphere/cone section proofs, six
quadric primitives, exact multi-constraint retractions over ordered algebraic
coefficient fields, cubic/quartic normalization and view repairs, homology and
cup-product obstructions, a sharp product-topology cut theorem, and a strict
rational affine-versus-diagonal grid witness. The independent checker imports
no solver module. Every positive executable result is tied to a stated class
and exact hypotheses.

The unrestricted versions of several requested conclusions are false or lack
the definitions needed for a universal assertion. This document proves the
correct statements and the relevant counterexamples. In particular, it does
not identify conditional exponential compression with a universal speedup,
typed spatial witness separation with planar Euclidean inexpressibility,
finite-task grid separation with separation of every point across a curved
wall, or a finite Pareto catalogue with a global optimum over all policies.

## Results and hypotheses

| Problem | Exact result |
|---|---|
| Premise-driven intermediate lemmas and claim-only deep lifting | Generic central-incidence matching synthesizes and checks a depth-five spatial DAG. The main probe has three independent parameters with explicit guards; a second probe covers every real value of the specified one-parameter family, including ideal meets. A separate homogeneous proof states the full incidence theorem. |
| Soundness and non-leakage | Constructor-by-constructor universal coordinate verification, original expression-domain checks, proved rank/positivity guards, and premise-reference tracing. Goals select structural matches and test conclusions; they provide no auxiliary DAG or unknown witness coordinates. |
| Exponential reduction | Proved conditional derivation-sharing, symmetry-orbit, and memoized-subgoal bounds. A unary chain refutes an unconditional improvement claim. |
| Sphere/cone and all six primitives | Exact matrices, tangent-plane/contact identities, circle intersections, and complete line–quadric root certificates in the stated fixed-degree classes. Parameter values that invalidate an operation's guard are never silently removed. |
| Dandelin discovery | From a cone matrix, plane and vertex alone, discover the axial tangency quadratic and a sphere; construct its contact circle, focus and directrix; prove the universal focal/directrix identity. The principal symbolic family has eccentricity squared `9/16`. |
| Dandelin ambient separation | Typed spatial-witness separation is proved. Absolute planar Euclidean inexpressibility is refuted by the planar coordinate identity. Additional logical ambient support is empty in coordinate-field semantics; minimum replay capabilities for each pruned DAG are separately certified. |
| Multi-constraint repair | A global continuous maximum-gauge retraction for any finite intersection of positive-semidefinite quadratics with a supplied, verified common strict point. Linear constraints and unbounded intersections are included. |
| Ordered `Q(alpha)` and rational margins | Actual algebraic coefficients are used in a multi-constraint probe. Exact selected-root field arithmetic verifies LDL factors, inequalities and a positive rational interior radius. The closed convex target has infinite projection reach; no positive boundary-reach claim is made. |
| Cubic/quartic folds, cusps and nodes | Given a rational parametrization, synthesize a rational inverse, prove complete real-affine coverage, enumerate all events in the implemented rational-event class, distinguish singularities, construct monotone sheets, and give an explicit enriched graph retraction with exact view commutation. |
| Higher topology and cohomology | Exact simplicial chain ranks, inclusion ranks and a cup-product obstruction not implied by Betti inequalities. For products of block spheres, exact Betti/ring data and a cut stratification are synthesized. |
| Minimal cut | Among all relatively closed semialgebraic cuts disjoint from the product-sphere target, minimum cut dimension is exactly `N-min(d_i)`; arbitrary continuous retractions are allowed in the lower bound. Other optimization objectives are not silently substituted. |
| Non-diagonal chart beating every diagonal | Fixed-center, central two-by-two grid: every positive real diagonal chart collides on a proved opposite-wall-side pair, while a rational shear has exact grid clearance `1/8`, viewport slack `1/2`, and infinity co-norm `1/4`. |
| Pareto | Exact componentwise nondominance over the full listed finite affine catalogue; equal costs are retained. No scalarized objective or global infinite-policy claim is used. |
| Honest controls | Unsupported higher-degree systems, undetected rational topological obstructions and unmet algebraic guards return `INCONCLUSIVE`. Degree alone is not claimed to prove hardness. A mapping-cylinder reduction establishes the actual unrestricted undecidability boundary. |
| Independent checker and executable delivery | `engine.py`, `checker.py`, their complete local helper modules, `test_suite.py`, the probes, this proof document, and `SCHEMA.md`. Standard library only; all mathematical arithmetic is exact. |

## Reading and execution

`SCHEMA.md` defines the JSON interfaces and status meanings. `README.md` gives
the short execution commands. `run_probes.py` synthesizes every probe and
passes it through the independent checker, producing the exact input and
certificate JSON files under `evidence/`. `test_suite.py` runs the unit,
property, coordinate-renaming and independent-review tests.

The mathematical sections below include the needed proofs rather than relying
on test samples as evidence for universal statements. The tests check the
implementation of those statements and the explicitly stated scope controls.



## I. General framework, exact arithmetic and decision boundaries

### A. What is proved and what a negative result means

The implementation extends the two supplied baselines with explicit, certified
classes. It does not turn an incomplete search into a nonexistence theorem.
The mathematical requests have three different quantifier patterns:

1. A polynomial identity or an algebraic guard must hold for every parameter
   assignment satisfying the input assumptions.
2. A synthesized construction need only be one witness in the specified
   constructor policy. Failure to find it is not a proof that no construction
   exists.
3. A universal obstruction or an optimum must quantify over a stated class.
   The cut theorem quantifies over all relatively closed semialgebraic removed
   sets; the diagonal obstruction quantifies over every positive real diagonal
   matrix with the fixed center; the Pareto frontier quantifies over the
   explicitly listed finite candidate catalogue.

In particular, the semantic minimum of **additional** ambient axioms in a
coordinate-field proof is empty. The proof already takes place in an ordered
field with explicit three-dimensional coordinates. A separate list of visual
capabilities needed to replay a particular DAG is meaningful, but is a
different claim. The certificates label those two meanings separately.

Several unrestricted strengthenings are false. There is no universal
exponential improvement for every proof search; sharing-free chains refute
that reading. Euclidean three-dimensional constructions do not make planar
metric identities inexpressible in planar coordinates. An invertible affine
chart cannot make an entire curved wall coincide with a finite grid of lines.
A cusp does not by itself obstruct a continuous retraction. No total
algorithm decides continuous retraction existence for all finite rational
semialgebraic inputs. The precise counterexamples and restrictions below are
part of the resolution, not assumptions hidden in the implementation.

### B. Compositional synthesis theorem

Fix a typed constructor language. Each operation has finitely many typed
inputs and an output specified by polynomial equalities and inequalities,
including its domain guard. A root-selection operation also specifies the
isolating interval, sign, or ordering condition that makes its value unique.
Premise coordinates are rational functions in a finite list of real
parameters, with exact rational coefficients. A proof DAG is a finite ordered
list of records; every argument refers to an earlier record or to an explicit
premise. Mathematical equality of coordinate values is distinct from record
identity and from an argument reference.

**Composition.** If every operation's defining relations and guard hold for
all legal parameter assignments, evaluation of the DAG is defined on that
entire domain. Any final polynomial identity verified after substituting its
output is then true for all those assignments.

*Proof.* Induct over the record order. At a premise record the statement is
the definition of the legal parameter domain. At a constructor record, the
induction hypothesis supplies its argument values and their defining
relations. The checked guard licenses the operation; its defining relation
and any root-order condition fix the output. Substituting these values into
the final checked identity proves the conclusion. No numerical sample enters
this induction.

**Lemma composition.** A verified rule may replace a finite sub-DAG by a
named fact together with references to its premise witnesses. Such a rule is
sound if expanding it gives a DAG satisfying the preceding induction. A
checker may instead verify the rule's proved algebraic identity and all its
hypotheses. This is the usual small mathematical-kernel interpretation of the
rules used here: the checker is not a formal proof assistant for arbitrary
topology, but every recognized rule has an explicit theorem and an exact
hypothesis check.

**Non-leakage.** For theorem synthesis, generation uses the input premise
coordinates, their proved structural relations, a fixed constructor catalogue,
and its fixed rational constants. The goal may choose which structural matches
are relevant and may test a candidate; it does not become an assumed equality
or supply an unverified geometric witness. Formally, if the same premise
data and catalogue are used with two different goals, every constructed value
in either run is still a term over those premise values and catalogue
constants. This property is invariant under expansion of the lemma records.
The checker traces every argument to its declared premise or fixed primitive
and verifies the final goal independently. Primitive evaluation requests,
which intentionally specify an operation and its parameters, are explicitly
distinguished from this theorem-synthesis guarantee.

**Safe equality quotient.** Candidate records may be identified only after
equality of their mathematical values and equality of their relevant domains
have been established. In projective calculations, equality means
proportionality by a nonzero scalar, with nonzero homogeneous vectors; it
does not mean literal equality of coordinate arrays. Merging terms that
coincide only on samples or ignoring a denominator guard is not licensed.
Exact rational-function normalization and projective determinant identities
provide such certificates in the implemented slice.

**Finite completeness.** A finite constructor/lemma policy with finite
parameter choices and an explicit record/depth bound has finitely many
candidate DAGs. Exhaustive, fair enumeration and exact verification decides
whether this finite policy has a witness. This statement does not say that
the implemented structural search exhausts all geometric proof policies.
Its successful outputs are sound; its unsupported cases are `INCONCLUSIVE`.

#### B.1 Quantified compression statements

For a term family

\[
t_0=a,\qquad t_{j+1}=f(t_j,t_j),
\]

the completely expanded expression tree has
\(T_0=1, T_{j+1}=1+2T_j\), hence
\(T_j=2^{j+1}-1\) records if every use is copied. A DAG with one stored record
for each distinct subterm has exactly \(j+1\) records. This is an exponential
**output-size** saving, not by itself a search-time theorem.

For an actual candidate-count separation, take a fixed rooted binary tree
with \(k\) internal vertices and distinct leaf symbols, and a commutative
binary operation. Independently swapping the two children at each internal
vertex yields \(2^k\) distinct ordered syntax trees. Distinct leaf symbols
ensure that no swap fixes an ordered tree. Canonical unordered children
identify all these trees. On any search class that is a union of these
orbits, with at least \(k\) independent swaps per orbit, quotienting reduces
the number of candidates by at least \(2^k\). Domain guards must be invariant
under the swaps. This supplies the precise symmetry hypothesis for an
exponential search-space reduction.

A second exact bound applies to fixed, range-restricted relational lemma
rules over a finite universe of \(N\) candidate values. If the maximum
relation arity is \(r\), there are at most a fixed multiple of \(N^r\)
ground facts. A rule with at most \(v\) variables has at most \(N^v\)
groundings. At most that finite fact count many strict saturation rounds
occur. This is a polynomial bound for a fixed rule system **as a function of
the already bounded universe size**. Generative geometric operations may make
that universe enormous; the theorem gives no polynomial bound in the original
input size or the maximum construction depth.

There is no unconditional exponential saving. With one unary constructor
\(g\), the terms \(a,g(a),\ldots,g^d(a)\) have no repeated proper subterms
within the last expression beyond its single chain and no nontrivial child
symmetries. An equality quotient or DAG storage retains \(d+1\) records and
does not change the number of distinct candidates. Consequently the valid
statement is conditional compression plus the concrete successful depth-five
probe, not a uniform exponential acceleration theorem for every input.

### C. Exact arithmetic and its checker

#### C.1 Polynomial and resultant arithmetic

Univariate polynomials are finite arrays in ascending powers with rational
coefficients. Trailing zero coefficients are removed. Addition, multiplication,
Euclidean division, derivatives and evaluation use exact fractions. Long
division decreases the degree at each nonzero step, so it terminates with
\(a=bq+r\) and \(\deg r<\deg b\). Euclidean gcd follows by preserving the
ideal generated by the two inputs. Division by the gcd with the derivative
removes repeated roots in characteristic zero.

The resultant of nonzero polynomials is the determinant of their Sylvester
matrix, with the declared degrees retained during specialization. Its
vanishing is necessary for a common zero. Bivariate elimination also checks
the resulting specialized gcd in each retained real fiber; a resultant alone
is not treated as a complete solution list. Degree drops therefore do not
silently lose common zeros.

For a squarefree polynomial \(p\), construct the Sturm sequence
\(p,p',-\operatorname{rem}(p,p'),\ldots\). Away from its roots the sign
variation count is locally constant. At a root of an intermediate sequence
member, its two neighbors have opposite signs by the remainder recurrence,
so the variation count does not change. At a simple root of \(p\), its
derivative has the crossing sign and the count decreases by exactly one.
Consequently the number of distinct roots between two nonroot rational
endpoints \(l<u\) is \(V(l)-V(u)\). Signs at infinity follow from leading
coefficients and degree parity.

A Cauchy bound places every root in a finite rational interval. Rational
bisection with Sturm counts isolates them. When a midpoint is a root, the
implementation isolates a smaller rational interval around it before
continuing on the remaining intervals. Distinct roots have positive
separation, so unrestricted isolation terminates. A finite work limit gives
an explicit arithmetic-limit result rather than a false root count.

#### C.2 Ordered \(\mathbb Q(\alpha)\) without an irreducibility assumption

An algebraic field descriptor gives a nonzero rational polynomial \(p\) and
an open rational interval containing exactly one distinct real root
\(\alpha\). An element is a pair \((f,g)\) denoting
\(f(\alpha)/g(\alpha)\), with \(g(\alpha)\ne0\). This is evaluation in
the real field, not an assertion that \(\mathbb Q[T]/(p)\) is a field.
Reducible defining polynomials are therefore sound.

To decide whether \(h(\alpha)=0\), compute \(\gcd(p,h)\) and use a Sturm
count in the isolating interval. If the value is nonzero, repeatedly refine
the isolating interval and use rational interval Horner evaluation of \(h\).
Continuity and \(h(\alpha)\ne0\) imply eventual exclusion of zero. If a
refinement midpoint is exactly \(\alpha\), ordinary rational evaluation
finishes immediately. This proves termination and exactness of the sign test.

Addition, multiplication and inversion of element pairs preserve their real
denotations by field identities; inversion is allowed only after a nonzero
test. Equality uses the sign of the cross-multiplied difference. Reducing
numerators and denominators modulo \(p\) preserves their values at
\(\alpha\), even when \(p\) is reducible. These operations are used in
the ordered-algebraic multi-constraint probe, rather than merely provided as
an unused numerical utility.

`checker_math.py` implements these tests independently. It imports neither
`algebra.py` nor a synthesis module. The topology checker forms incidence
matrices independently; the curve checker checks eliminants by exact
Sylvester determinants at a sufficient number of points; the proof checker
re-evaluates each primitive and all guards. Tests additionally check field
signs by independent rational squaring identities and resultants by products
of differences of known rational roots.

### D. Boundaries: degree, decidability, and rational charts

#### D.1 A bounded algebraic template is decidable over real-algebraic numbers

Fix a finite formula template \(G_c(x,y)\) with an unknown finite real
coefficient tuple \(c\), and exact semialgebraic sets \(C\subseteq M\).
That template is the graph of a continuous retraction precisely when it has
one output in \(C\) for every \(x\in M\), fixes every point of \(C\),
and satisfies the following relative continuity condition:

\[
\forall (x_0,y_0)\in G_c\ \forall\epsilon>0\ \exists\delta>0\
\forall(x,y)\in G_c:\quad
\|x-x_0\|^2<\delta^2\Longrightarrow\|y-y_0\|^2<\epsilon^2.
\]

Require additionally that \(G_c\subseteq M\times C\). Totality, uniqueness,
fixed-point equality and the displayed formula are first-order formulas in
the ordered real field. Quantifier elimination decides existence of such a
real coefficient tuple and, when one exists, permits exact real-algebraic
choices. This observation concerns a fixed finite template; no bound on the
template complexity is supplied by arbitrary topological existence. It also
does not decide the existence of a **rational** coefficient tuple for arbitrary
polynomial equality constraints. Rational affine synthesis in this package
uses the explicitly stated finite rational catalogue and the exact central
grid theorem instead.

Background for effective real-closed-field elimination and semialgebraic
dimension is Basu, Pollack and Roy, *Algorithms in Real Algebraic Geometry*,
second edition, Chapters 2, 5 and 14. The authors provide the book through
[Saugata Basu's publication page](https://www.math.purdue.edu/~sbasu/).

#### D.2 General continuous retraction existence is undecidable

The extension problem for finite simplicial complexes is undecidable:
given \(A\subseteq X\), a finite complex \(Y\), and a simplicial map
\(f:A\to Y\), decide whether \(f\) extends continuously to \(X\).
See Čadek, Krčál, Matoušek, Vokřínek and Wagner,
[*Extendability of continuous maps is undecidable*](https://arxiv.org/abs/1302.2370),
*Discrete & Computational Geometry* 51 (2014), 24–66.

Here is the reduction needed for the present task. Form the mapping cylinder
of \(f\) and attach its \(A\times\{0\}\) end to \(A\subseteq X\):

\[
Z=X\cup_A\bigl((A\times[0,1])\cup_fY\bigr).
\]

The copy of \(Y\) is a subpolyhedron of \(Z\). If \(f\) extends to
\(g:X\to Y\), define a retraction of \(Z\) by \(g\) on \(X\),
the constant-in-cylinder-direction value \(f(a)\) on \((a,t)\), and
the identity on \(Y\). These maps agree on all identifications.

Conversely a retraction supplies \(g:X\to Y\) and, on the cylinder, a
homotopy from \(g|_A\) to \(f\). The homotopy extension property of the
subcomplex inclusion \(A\subseteq X\) extends this homotopy to \(X\).
Its final map extends \(f\) exactly. Thus retraction existence for
\(Y\subseteq Z\) is equivalent to the original extension problem.

Mapping cylinders of finite simplicial maps admit effective finite
triangulations. A finite abstract complex can be embedded with its vertices
at distinct standard basis vectors: its realization is a finite union of
rational simplices, hence a rational semialgebraic set specified using only
linear equalities and inequalities and finite Boolean operations. Therefore
a total decision procedure for all such semialgebraic retraction requests
would contradict the cited undecidability theorem. This concerns unrestricted
dimension and topology, not the decidability of the particular two-dimensional
or convex classes implemented here.

In particular, polynomial degree alone does not justify an undecidability or
hardness claim. The degree-five and higher-degree controls in this package
return `INCONCLUSIVE` because the implemented policy does not cover them.
They are not called individually intractable. Conversely, the undecidability
reduction already uses rational polyhedral data of degree one.

#### D.3 Rational homology and a finite Pareto frontier have exact limits

Homology injectivity and a cohomology-ring section are necessary for a
retraction; the rational tests implemented here are not sufficient. For a
concrete limitation, take the six-vertex, ten-triangle complex listed in
`extra_probes.py`, and its simplicial cone. Both have rational
Betti vector \((1,0,0,0)\) after padding to the ambient dimension, so the
implemented rational tests return `INCONCLUSIVE`. Nevertheless no retraction
exists: `mod_two_betti` in that file independently computes Betti vectors
\((1,1,1)\) for the subcomplex and \((1,0,0,0)\) for its cone over
\(\mathbb F_2\). Its binary Gaussian elimination uses XOR on boundary
columns. A retraction would inject a nonzero mod-two homology group into zero.
This example explains the rational checker's restraint without requiring
recognition of the complex's homeomorphism type.

For a finite list of exact cost vectors, componentwise dominance and its
full nondominated subset are decidable by finitely many exact comparisons.
No weighted sum is used. That finite frontier does not imply a global frontier
over an infinite policy space. For example, maximizing a rational parameter
\(r\) under \(r^2<2\), \(r>0\), has supremum \(\sqrt2\) and no maximum;
every feasible value can be strictly improved by rational density. Reporting
an attained global optimum from a finite sample would be false.

Finally, rational congruence alignment is not always rational whitening. If
\(B=\operatorname{diag}(2,1)\) and a rational invertible matrix satisfied
\(A^TA=B\), then \((\det A)^2=2\), impossible for a rational determinant.
The general chart method uses rational LDL congruence and retains its diagonal
weights; it does not promise a rational unit-circle normalization for every
positive-definite rational quadratic form.



## II. The universal homogeneous incidence theorem

The following proof states the full nondegenerate incidence theorem, rather
than inferring it from a one-parameter numerical family.

Let \(a,b,c\) be linearly independent homogeneous vectors in a projective
plane over a field, and let \(o\) be a projective point. Suppose

\[
a'=\rho_1a+\sigma_1o,\qquad
b'=\rho_2b+\sigma_2o,\qquad
c'=\rho_3c+\sigma_3o.
\]

These equations express perspectivity from \(o\). Assume the corresponding
side lines meet uniquely and the expressions below are nonzero. Eliminating
\(o\) from each pair gives homogeneous intersection vectors

\[
p=\sigma_2\rho_1a-\sigma_1\rho_2b,\quad
q=\sigma_3\rho_1a-\sigma_1\rho_3c,\quad
r=\sigma_3\rho_2b-\sigma_2\rho_3c.
\]

For example \(p=\sigma_2a'-\sigma_1b'\), so it lies both on \(ab\) and
on \(a'b'\); uniqueness identifies it with their meet. The exact identity

\[
\sigma_3p-\sigma_2q+\sigma_1r=0
\]

follows by canceling its coefficients of \(a,b,c\). If the coefficient
triple were zero, all three primed points would equal their corresponding
unprimed projective points and the corresponding side meets would not be
unique. Thus the displayed relation is nontrivial and \(p,q,r\) are
collinear. The assumed nonzero intersection vectors and unique meets are
the ordinary nondegeneracy hypotheses; the identity itself is polynomial
and remains valid under degenerations. No affine denominator or finiteness
assumption about the intersections is used.

The spatial construction gives a different proof witness for the same
incidence claim. Embed the original affine plane as \(z=0\), place an apex
one unit above the center, and intersect the vertical line through each
unprimed vertex with the apex-to-primed-vertex line. Their three lifted
vertices span a plane. For each pair of vertices, the lifted joining line,
the original unprimed joining line, and the primed joining line arise by
two projections. Their corresponding base meet lies on the trace of the
lifted plane. The checker verifies that last assertion by exact coordinates
and verifies every rank/definedness guard; it does not assume the incidence
theorem it is meant to prove. Lifting, line formation, meeting, plane
formation and plane restriction give the genuine five-step dependency depth.

The executable accepts coordinate families with collinearity identities and
guards that its exact guard fragment can prove. It does not implement general
ideal-membership reasoning for arbitrary independent coordinates with
additional polynomial equations supplied as premises. This distinguishes
the scope of a universal mathematical theorem from the scope of the
implemented symbolic synthesizer.



## III. Compositional spatial synthesis and quadric tangency

This note specifies the proof slice implemented by `proof_engine.py` and
independently checked by `checker_proof.py`. All scalar calculations take place
in a rational-function field over declared indeterminates. Positivity and
definedness certificates restrict its interpretation to real parameter values
satisfying the **input** assumptions. The solver never silently adds assumptions.

### 1. Exact input and output

The entry point is `solve(spec: dict) -> dict`. A proof request has these fields:

| Field | Meaning |
|---|---|
| `kind` | The string `proof`. |
| `variables` | Distinct scalar indeterminate names. |
| `points` | Identifier to a list of two affine planar or three affine spatial coordinates. |
| `planes` | Identifier to four coefficients `[n0,n1,n2,d]` of `n.x+d=0`. |
| `quadrics` | Identifier to a symmetric 4 by 4 matrix `Q`; its equation is `[x,y,z,1]^T Q [x,y,z,1]=0`. |
| `assumptions` | Records with relation `nonzero` or `positive` and a division-free polynomial `expression`; rational-string constants are allowed. |
| `premises` | For the incidence rule, records `{'relation':'collinear','points':[O,A,A1]}`. These equations must hold identically in the supplied parameterization. |
| `claim` | One of the relations below. |
| `label` | Optional display metadata, ignored by the mathematical computation. |

Every geometric identifier is globally unique across the three premise tables.
A scalar is an integer, a rational string, a declared variable string, or an
expression with one operator key: `add`, `mul`, `sub`, `div`, `neg`, or `pow`.
`add` and `mul` take lists; `sub` and `div` take two arguments; `neg` takes one
expression directly; `pow` takes `[expression, nonnegative_integer]`. Floats
and Boolean scalars are rejected. Denominators are checked **before** rational
function cancellation. Thus `t/t` in an input expression retains the condition
`t != 0` even when its normalized value is 1. The independent checker also
traverses the original scalar ASTs, so the conditions survive nested
reciprocals such as `1/(1/t)`, annihilating factors, and exponent-zero bases
such as `(1/t)^0`. Assumption syntax excludes every `div` node, including
divisions that would normalize to a polynomial; write rational constants as
strings. Both implementations enforce this restriction before normalization.

#### Incidence claim

```
{
  "relation": "collinear",
  "intersections": [
    [["A", "B"], ["A1", "B1"]],
    [["A", "C"], ["A1", "C1"]],
    [["B", "C"], ["B1", "C1"]]
  ]
}
```

This requests a line incident with the three projective side intersections.
It supplies neither the line nor auxiliary points, planes, or a proof DAG.
The identifiers above are examples, not reserved names. The matcher compares
incidence relations and unordered endpoint pairs.

#### Metric section claim

```
{
  "relation": "squared_distance_ratio",
  "quadric": "surface",
  "plane": "section",
  "vertex": "vertex"
}
```

This requests a point `F`, a line `D` in the section plane, and a positive
scalar `E` such that every real point `X` on both the given quadric and plane
satisfies `|X-F|^2 = E distance(X,D)^2`. An optional `sphere` reference requests
use of a supplied spherical quadric. Without it, the engine synthesizes the
sphere by solving the tangency equation. The main probe omits `sphere`.

#### Primitive evaluation requests

The relation `construct` evaluates one declared primitive with exact input
arguments. This is explicitly a **primitive evaluation** interface, not the
premise-only theorem-synthesis interface. Its `operation` and arguments are:

| Operation | Arguments |
|---|---|
| `sphere` | `center`: point reference; `radius_squared`: scalar. |
| `cone` | `vertex`: point reference; `axis`: three scalars; `opening_squared`: scalar. |
| `plane_sphere_circle` | `sphere`: quadric reference; `plane`: plane reference. |
| `tangent_plane` | `quadric`: quadric reference; `point`: spatial point reference. |
| `sphere_sphere_circle` | `first`, `second`: quadric references. |
| `line_quadric` | `quadric`: quadric reference; `point`: point reference; `direction`: three scalars. |

The six operations are exercised by six executable probes. A zero-radius
plane-sphere section denotes a singleton, recorded with radius squared zero.
Positive-radius sections denote circles. A negative-radius section is not
reported as a real circle. `line_quadric` reports all real roots of its
univariate restriction, as rational-function formulas when available or as
rational-polynomial isolating intervals for constant rational coefficients.
Repeated formulas may coincide at a parameter value; their denoted root set
is still complete. A line wholly incident with the quadric is outside this
zero-dimensional intersection interface and returns `INCONCLUSIVE`.

#### Certificate

A positive result has `status='PROVED'`, `depth`,
`ambient_logical_minimum=[]`, and a `certificate` with:

* `nodes`: topologically ordered records `id`, `op`, `args`, `value`, `depth`
  and operation-specific exact algebraic data;
* `output`: a node identifier;
* `claim`: the reconstructed geometric conclusion;
* `lemmas`: the premise matching and composed subgoal trace;
* `identities`: exact incidence or quadratic coefficient identities;
* `obligations`: explicit nonzero and positivity proofs;
* `support`: exhaustive capability-subset closures for replaying this DAG.

The checker recomputes every constructor, every target incidence and every
quadratic coefficient. It verifies the lemma references, rejects unused
constructed steps, recomputes depths, checks all referenced denominator
domains, and independently recomputes every support closure. It imports
`checker_math.py`; it does not import `proof_engine.py` or `algebra.py`.

### 2. Compositional soundness and non-leakage

Let a configuration be a finite list of exact typed premise records. A
constructor is a partial function with an explicit domain condition and an
exact coordinate definition. A proof DAG is a finite directed acyclic graph
whose non-premise vertices name constructors and whose incoming edges name
their arguments. Evaluation is topological: evaluate premises; then evaluate
each constructor after its arguments and verify its domain condition.

**Soundness theorem.** Suppose every premise expression is defined, every
constructor equation is verified, every constructor domain condition follows
from the stated input assumptions, and the concluding polynomial identities
are zero. Then the certified conclusion holds for every real parameter
assignment satisfying those assumptions.

**Proof.** Induct along a topological ordering. At a premise vertex the
coordinates denote the input point, plane, or quadric. At a constructor vertex,
the induction hypothesis identifies the argument denotations. The verified
domain condition makes the partial constructor defined. Its checked exact
equation identifies the result. Polynomial identities remain equalities under
every substitution at which their denominators are nonzero. The final
incidence or metric formula therefore follows. This proves a universal
statement about the entire parameterized family, not a finite sampling claim.

The guard checker uses three transparent fragments. A nonzero coordinate may
be a nonzero constant, a supplied nonzero polynomial times recursively
certified nonzero factors, or a signed positive sum of even monomials with at
least one monomial whose variables are certified nonzero. For a vector of
univariate polynomials it can also supply polynomial Bezout multipliers whose
dot product with the vector is 1. A positive rational function `p/q` has the
sign of `p*q`, since `q^2>0`; the checker verifies the corresponding positive
even-monomial certificate or an exact supplied positivity assumption. These
fragments are sufficient, not complete, tests for real positivity.

**Non-leakage statement.** In the two theorem-synthesis interfaces, every
constructed coordinate is computed from premise coordinates and fixed
constructor constants. The claim may select geometric references, request a
relation, and determine which structural subgoal graph is matched. It cannot
provide an output coordinate, an auxiliary geometric record, a scalar answer,
or a supplied proof DAG.

**Proof.** For the incidence rule, matching uses only the central collinearity
premises and the unordered side endpoint pairs. Its auxiliary apex, lifts,
lines, meets, plane and trace are fixed functions of matched premises. For the
metric rule, the eigendirection, tangency polynomial, sphere, contact plane,
orthogonal foot and plane intersection are functions of the input quadric,
plane and vertex. The checker traces their argument references back to those
premises and verifies each formula. Claim-only construction is compatible
with goal-directed structural matching: selecting a subgoal from a target
relation is not using the target's unknown coordinates as a construction.

This is a finite structural lemma library, not a complete general-purpose
geometric theorem prover. The incidence matcher enumerates triples of
central pairs and their two endpoint orientations. It verifies actual
polynomial identities rather than solving arbitrary conditional equalities
modulo an ideal of premise equations.

### 3. A depth-five spatial incidence lift

Let planar points `A_i` and `B_i`, for `i=1,2,3`, satisfy that `O,A_i,B_i`
are collinear. Embed the plane as `z=0` in projective 3-space. Let
`T=(O_x,O_y,1,1)` in homogeneous coordinates and let
`N=(0,0,1,0)` be the ideal vertical point. Form

```
L_i = span(lift(A_i), N)
M_i = span(T, lift(B_i))
P_i = L_i intersect M_i
Pi  = span(P_1,P_2,P_3)
ell = Pi intersect {z=0}.
```

The certified nondegeneracies require each meet `P_i` to be a unique
projective point, the three `P_i` to span a plane, and its trace to be a line.
For `i != j`, the plane through the two vertical lines contains
`P_i,P_j,A_i,A_j`. The plane through `T,B_i,B_j` also contains `P_i,P_j`.
Consequently the intersection of `A_i A_j` with `B_i B_j`, whenever unique,
belongs to `P_i P_j` and the base plane, hence to `ell`. This establishes
collinearity of the three side intersections. The checker additionally
verifies all three final dot products directly.

For the implementation's projective line meet, arrange four column vectors
`[a,b,-c,-d]`. Cofactors of three selected rows yield a kernel vector
`(r,s,t,u)`. The checker verifies all four row equations and the nonzeroness of
`r*a+s*b`; this is the common point of the two lines. Nonzero 3 by 3 cofactors
give rank at least three. The full kernel equation gives rank at most three.
Thus the intersection is unique. These polynomial formulas avoid arbitrary
division by a coordinate pivot and admit ideal intersections.

Depth is defined as zero for premise/frame records and one plus maximum
argument depth for constructors. The actual dependency path is:
planar point, spatial lift, line, line intersection, plane, plane trace.
The output therefore has depth five. No irrelevant constructor is inserted
to raise the depth; the checker rejects unused constructed vertices.

#### Universal executable families

The primary probe uses three independent radial scale parameters:

```
O=(0,0), A=(1,0), B=(0,1), C=(1,1),
A1=(u,0), B1=(0,v), C1=(w,w).
```

Its explicitly supplied input guards are
`u v w (u-1)(v-1)(w-u)(w-v) != 0`, written as seven separate nonzero
assumptions. These are sufficient construction guards; they are not claimed
necessary for Desargues's theorem. The lifted vertices may be scaled to
`(u,0,u-1,u)`, `(0,v,v-1,v)`, `(w,w,w-1,w)`. Their plane and base trace are
computed and checked as exact polynomials in all three independent parameters.
No parameter values are sampled to establish the theorem.

This family alone does not parameterize every possible position of the
perspectivity center relative to the first triangle. The executable scope is
the stated guarded family, together with any other polynomial coordinate
families accepted by the generic incidence matcher and guard verifier. The
general homogeneous Desargues identity can be proved separately without
claiming that the three-parameter fixture is a complete coordinate normal
form for arbitrary configurations.

An additional regression family has

```
O=(0,0), A=(1,0), B=(0,1), C=(1,1),
A1=(2,0), B1=(0,3), C1=(t,t),   t in R.
```

Projectively scaled lifted vertices are

```
P_A=(2,0,1,2), P_B=(0,3,2,3), P_C=(t,t,t-1,t).
```

Their plane has coefficients
`(2t-6, 3t-6, -6t, t+6)`, so its base trace has coefficients
`(2t-6, 3t-6, t+6)`. The identity
`(3t-6) - (3/2)(2t-6)=3` proves that this trace never vanishes.
The three target intersections can be scaled to

```
(4,-3,1), (2-t,t,2-t), (2t,3-t,3-t).
```

Each is nonzero for every real `t`; their incidences with the displayed trace
are polynomial identities. At `t=0` a lifted point is ideal. At `t=2` or
`t=3` a target side intersection is ideal. These are valid projective points,
not omitted parameter values. No guard is added to this family. The tests
also apply three nonsingular affine coordinate changes and arbitrary point
renamings before synthesis and independent checking.

### 4. Exact quadric primitives

Write a spatial point as `X=(x,y,z)` and its affine homogeneous vector as
`Xh=(x,y,z,1)`. Every quadric is a symmetric matrix `Q` with equation
`Xh^T Q Xh=0`.

* A sphere with center `C` and radius squared `r2>0` has spatial block `I`,
  last column `(-C, |C|^2-r2)`, and symmetric last row.
* A double circular cone with vertex `V`, nonzero axis vector `a` and opening
  squared `s2>0` has equation
  `|a|^2 |X-V|^2 - (1+s2)(a.(X-V))^2=0`.
* For a plane `n.X+d=0`, let `N=|n|^2`, `b=n.C+d`. Its sphere section has
  center `C-b*n/N` and radius squared `r2-b^2/N`. The Pythagorean expansion
  proves this equation for all points on the plane.
* At an incident regular point `P`, the tangent plane to a quadric is
  `(Q Ph).Xh=0`. Expanding `Q(Ph+t Uh)` shows that the linear term is
  `2t Ph^T Q Uh`, proving the tangent-plane formula. A nonzero spatial
  gradient is checked.
* Subtracting the normalized equations of two spheres gives their radical
  plane. Intersecting that plane with either sphere gives their intersection
  circle, with exact radius and center; no independent nonlinear solve is
  needed.
* Restricting `Q` to `P+t d` yields
  `a t^2+b t+c`, where `a=dh^T Q dh`, `b=2 Ph^T Q dh`,
  `c=Ph^T Q Ph`, and `dh=(d,0)`. The leading nonzero coefficient is certified
  nonzero throughout the stated parameter domain, so degree loss is never
  silently canceled. Rational-function roots are checked by exact
  factorization. Constant irrational real roots are checked by rational
  isolating intervals and an independent Sturm calculation.

### 5. Sphere discovery and the section metric identity

#### Discovery from a quadric and a plane

Suppose the input quadric has vertex `V`, and its symmetric spatial matrix
`M` has eigenvalues `lambda,lambda,mu`, with `lambda>0>mu`. The engine finds
the repeated root of the characteristic polynomial through its polynomial
gcd with its derivative. A nonzero row of `M-lambda I` gives an axis vector
`w`. The checker directly verifies

```
M = lambda I + (mu-lambda) w w^T / |w|^2.
```

This also covers rational rotations and translations; no coordinate-axis
name is tested. Set `sigma=-mu/(lambda-mu)`, so `0<sigma<1`. A sphere tangent
to this cone with center on its axis has

```
C=V+t w,        r2=t^2 |w|^2 sigma.
```

For the section plane `n.X+d=0`, put `d0=n.V+d`. Sphere-plane tangency is

```
(d0+t n.w)^2 = t^2 |w|^2 sigma |n|^2.
```

This is a univariate quadratic in `t`. The implemented discovery class
requires a rational-function root whose sphere radius is certified positive.
The solver returns the root, center and sphere as separate DAG vertices.
The input therefore supplies no Dandelin sphere witness. The independent
checker verifies the root equation and both tangencies.

#### Tangency and focal/directrix identity

Let a sphere have center `C`, radius squared `r2>0`, and let the vertex `V`
lie strictly outside it. Write

```
u=X-V, a=C-V, D=|a|^2, k=D-r2>0,
S(X)=|u-a|^2-r2,
K(X)=a.u-k,
Qc(X)=k|u|^2-(a.u)^2.
```

The exact polynomial identity

```
Qc = k S - K^2
```

proves that the circle `S=K=0` belongs to the cone. Its center is
`V+(k/D)a`, and its radius squared is `r2*k/D>0`. Differentiation gives
`grad Qc = k grad S - 2K a`; on the circle the two gradients are proportional
by nonzero factor `k`. Thus sphere and cone have the same tangent planes
there. Alternatively, the discriminant of the sphere equation on a ray
through `V` is `-4 Qc(direction)`, proving that this cone is precisely the
union of tangent lines through `V`.

Now let `H(X)=n.X+d` be a tangent plane to the sphere. Set

```
N=|n|^2>0, b=n.C+d, b^2=r2 N,
F=C-(b/N)n,
a_parallel=a-(a.n/N)n,
m=|a_parallel|^2>0,
Dline={X : H(X)=0 and K(X)=0}.
```

For `X` on `H=0`, orthogonal projection within that plane gives
`distance(X,Dline)^2 = K(X)^2/m`. The following identity holds for every
spatial `X`, not only on the cone or plane:

```
k |X-F|^2 - K(X)^2 = Qc(X) + (2kb/N) H(X).
```

To prove it, first expand
`|X-F|^2-S(X)=2b H(X)/N`, using `b^2=r2 N`; then multiply by `k` and use
`Qc=kS-K^2`. On `Qc=H=0` this yields

```
|X-F|^2 = (m/k) distance(X,Dline)^2.
```

The checker verifies the identity by equality of all 16 entries of its
symmetric quadratic matrix, plus the sphere-plane tangency and positivity
conditions. Taking nonnegative square roots gives the usual distance relation
with eccentricity `sqrt(m/k)`. The certificate itself keeps the squared
relation, so no sign ambiguity or approximate square root is introduced.

#### Universal executable family

The main probe supplies only

```
x^2+y^2-(9/16)z^2=0,
(3/5)y+(4/5)z=h,
V=(0,0,0),   h != 0.
```

The tangency equation has sphere centers `(0,0,5h/7)` and `(0,0,5h)`.
The selected certificate uses the latter with radius squared `9h^2`.
It constructs

```
F=(0,-9h/5,13h/5),
Dline={y=-13h/5, z=16h/5},
E=9/16.
```

These are identities for every nonzero real `h`. A separate test applies a
rational orthogonal rotation and a translation to the whole family, then
checks the newly synthesized sphere and metric identity. Neither the solver
nor checker branches on an example label or a theorem name.

### 6. What exponential compression does and does not mean

Unconditional exponential speedup is false. It is necessary to distinguish
compression of one derivation from reduction of a search space.

**Repeated-derivation theorem.** Let a depth-`d` derivation be a full
`r`-ary tree, `r>=2`, and suppose all vertices at equal depth denote the same
subgoal with the same checked arguments up to a permitted congruence. Its
unfolded tree has `(r^(d+1)-1)/(r-1)` vertices. Its quotient DAG has `d+1`
vertices and at most `r*d` argument edges. These counts prove exponential
compression in `d` for this repeated-subgoal family.

The congruence hypothesis is essential. A permissible equivalence relation
must preserve constructor sorts, all domain guards, resulting equations,
and the requested conclusion. Mere visual similarity or equal expression
length is insufficient. A symmetry quotient must transport the premise and
claim references correctly; it cannot equate arbitrary named premise points.

**Conditional search theorem.** Consider a finite acyclic subgoal hypergraph
with `N` semantic equivalence classes, at most `B` applicable rules per class,
and at most `r` predecessor classes per rule. Suppose applicability and
success depend only on these classes and verified local guards, and a witness
for a class may replace any equivalent witness in every rule. Memoized
existence search visits at most `N` states and checks at most `B*N` rule
instances, with at most `r*B*N` predecessor references. Multiply these counts
by the actual exact algebra and guard-verification costs; polynomial
expression expansion can dominate them.

**Proof.** Process the acyclic classes in a topological order. Evaluate each
applicable rule once after its predecessor classes. Store either a successful
witness or the exhausted-rule result. The substitution hypothesis makes
discarded equivalent witnesses irrelevant. Induction proves completeness for
existence in this finite quotient and the stated counting bound.

For a complete `r`-ary raw derivation syntax of depth `d` with `B>=2`
independent rule choices at each internal vertex, raw enumeration can have
`B^((r^d-1)/(r-1))` derivation trees. When the preceding congruence hypotheses
reduce these to `O(d)` states, the memoized bound is polynomial in `d` and
`B`, whereas the enumerated syntax is exponential in its vertex count.
This comparison is conditional on the existence of that quotient. It does
not assert such a quotient for arbitrary algebraic geometry.

**Counterexample to unconditional exponential improvement.** With one unary
constructor `f` and one premise `a`, the only depth-`d` term is `f^d(a)`.
It has `d+1` distinct subterms and no repeated predecessor. Its raw tree and
minimal DAG both have `d+1` vertices. Any algorithm producing the explicit
derivation needs at least `d` constructor records. No exponential compression
is available. A binary tree with pairwise inequivalent leaf labels supplies
another counterexample: identifying equal subterms removes none of its
distinct branches.

The executable engine uses two generic, finitely matched lemma patterns.
It does not implement a complete quotient search for all 3D proof DAGs or
claim an experimentally demonstrated exponential wall-clock improvement.
Its concrete result is removal of the supplied-DAG requirement for the two
symbolic families above, with exact depth-five and depth-seven witnesses.

### 7. Ambient support and the valid relative separation

There are two different questions.

1. **Additional logical axioms.** In the stated coordinate semantics, points
   and matrices are finite tuples over the real field, and the displayed
   polynomial identities prove the conclusions. No additional spatial axiom
   is logically needed. The reported minimal additional ambient support is
   therefore the empty set. It is minimal because no set is a strict subset
   of the empty set.
2. **Capabilities needed to replay this particular visual proof.** Each
   constructor has an explicitly fixed capability requirement. Premise
   vertices are initial facts. Every other DAG vertex contributes a Horn
   rule whose predecessor facts are its actual argument identifiers and whose
   required capabilities are determined by its constructor. The output and
   verified identities imply the goal. The solver enumerates every capability
   subset and computes its complete reachability closure; the checker rebuilds
   the rules and closures independently. Inclusion-minimal successful subsets
   are exact minimal replay supports for the pruned submitted DAG.

The second result is stronger than merely counting operation labels: it
certifies the full argument-dependence relation and exhaustion of all
capability subsets. Its scope is deliberately narrower than minimization over
all possible proof DAGs or all valid mathematical proofs. A different proof
may require fewer visual capabilities.

An absolute assertion that Euclidean planar line/circle constructions cannot
prove the Dandelin conclusion is false for this input class. The coordinates
of `F`, `Dline` and `E` above are rational functions of the input. The displayed
planar metric identity proves the same result without constructing a spatial
sphere. More generally the discovered sphere parameters arise from a
quadratic equation; standard planar Euclidean coordinate constructions have
the required rational arithmetic and square-root operations when the relevant
real roots exist. No universal lower bound against all such planar proofs is
established here.

The valid relative separation is a **typed witness separation**. A grammar
whose initial records and every constructor result have only the planar
sorts point, line and circle cannot produce a sphere, a spatial cone, or a
spatial contact-circle witness. Induction on term formation proves this
sort invariant. Extending that grammar with the six stated primitives
produces the verified spatial tangency witnesses. This says exactly which
kind of witness the grammar can produce; it does not say the projected
numerical theorem is unprovable in planar Euclidean geometry.

### 8. Honest boundaries

The two positive synthesis classes and six primitive operations are exact
within the certified guard fragment. The main limitations are explicit:

* Arbitrary 3D proof synthesis, unbounded lemma discovery, arbitrary projective
  degeneracy covers and theorem-proof minimality are not decided.
* A declared incidence premise must already hold as a polynomial identity of
  the supplied coordinate parameterization. General ideal membership or
  quantifier elimination under arbitrary equation premises is not attempted.
* Sphere discovery requires the repeated-eigenvalue axial structure and a
  rational-function root of its tangency quadratic. Symbolic irrational
  sphere-center extensions are not implemented here.
* General rational-function positivity, nonzero testing and cancellation
  singularity stratification are not complete. Failure of the guard fragment
  gives `INCONCLUSIVE`, not a false obstruction or a silently narrowed domain.
* Simultaneous arbitrary quadric intersections, noncircular cones, and general
  higher-degree surface lifting require additional rules.
* Primitive inputs whose line-restriction degree changes on the stated domain
  are not certified as a fixed finite root set. Add justified input guards or
  use an external case decomposition; this solver does not invent them.

No assertion here identifies these finite omissions with an undecidability
theorem. They are precisely stated algorithmic scope limits.

Run `python -m unittest -v test_proof.py` for the proof-specific mathematical
tests and `python run_probes.py` for the integrated executable probes.



## IV. Multi-constraint retractions and higher-degree curve repair

This section describes the certified classes implemented by `repair_engine.py`
and independently checked by `checker_repair.py`. All coefficients, derivatives,
ranks, polynomial identities, root counts, and inequalities are exact. No input
name selects a mathematical construction.

### 1. Convex quadratic and linear intersections

Let

\[
 C=\{x\in\mathbb R^n:q_i(x)\leq0,\ 1\leq i\leq m\},\qquad
 q_i(x)=x^TQ_ix+\ell_i^Tx+d_i,
\]

where each symmetric matrix \(Q_i\) is positive semidefinite. Coefficients may
belong to the ordered field \(\mathbb Q(\alpha)\), with \(\alpha\) specified as
the unique root of a rational polynomial in an open rational interval. The
polynomial need not be irreducible: equality and order are evaluated at the
selected real root, rather than in a potentially reducible quotient ring.

The request supplies a common strict point \(c\), and the engine verifies
\(s_i=-q_i(c)>0\) for every inequality. Linear inequalities are exactly the
case \(Q_i=0\). Singular positive semidefinite matrices and unbounded
intersections are allowed.

#### 1.1 Exact positive semidefiniteness certificate

The certificate gives \(Q_i=L_iD_iL_i^T\), where \(L_i\) is unit lower
triangular and \(D_i\) is diagonal with nonnegative entries. This identity
proves positive semidefiniteness because

\[
 v^TQ_iv=\sum_j(D_i)_{jj}((L_i^Tv)_j)^2\geq0.
\]

The synthesis algorithm successively completes squares. If the next diagonal
pivot is positive, it eliminates the remaining entries in that column. If the
pivot is zero, every residual entry in that column must be zero. Indeed,
a symmetric residual matrix with entry \(R_{jj}=0\) and \(R_{jk}\ne0\) has
\((te_j+e_k)^TR(te_j+e_k)=2tR_{jk}+R_{kk}<0\) for an appropriate real \(t\).
A negative pivot likewise contradicts positive semidefiniteness. Consequently
the procedure decides positive semidefiniteness for the supplied exact ordered
coefficients, including the zero-pivot cases.

Failure of this test produces `INCONCLUSIVE` for this repair construction. It
does not claim that the underlying feasible set admits no other repair.

#### 1.2 A global continuous radial retraction

Write \(v=x-c\). Expanding each constraint gives

\[
 q_i(c+tv)=A_i(v)t^2+B_i(v)t-s_i,
 \quad A_i(v)=v^TQ_iv\geq0,
 \quad B_i(v)=(2Q_ic+\ell_i)^Tv.
\]

Define

\[
 g_i(v)=\frac{B_i(v)+\sqrt{B_i(v)^2+4s_iA_i(v)}}{2s_i}.
\]

Equivalently, \(g_i(v)\) is the largest nonnegative root of
\(s_ig^2-B_i(v)g-A_i(v)=0\). This root descriptor covers the degenerate cases:
if \(A_i=0\) and \(B_i\leq0\), then \(g_i=0\), and the entire forward ray
satisfies that inequality. If \(g_i>0\), the unique positive boundary parameter
is \(t_i=1/g_i\). For \(A_i>0\), the quadratic in \(t\) has one negative
and one positive root because their product is \(-s_i/A_i<0\). For
\(A_i=0\), the asserted alternatives follow directly from the linear
inequality. In every case,

\[
 q_i(c+v)\leq0\quad\Longleftrightarrow\quad g_i(v)\leq1.
\]

Each \(g_i\) is continuous, nonnegative, and positively homogeneous:
\(g_i(\lambda v)=\lambda g_i(v)\) for \(\lambda\geq0\). Therefore

\[
 M(v)=\max(1,g_1(v),\ldots,g_m(v)),\qquad
 R(x)=c+\frac{x-c}{M(x-c)}
\]

defines a continuous map on all of \(\mathbb R^n\). Homogeneity gives
\(g_i(v/M(v))\leq1\), so \(R(x)\in C\). If \(x\in C\), every gauge is
at most one, hence \(M=1\) and \(R(x)=x\). Thus \(R\) is a retraction.
This proof does not require boundedness, a smooth boundary, or a nonempty
boundary intersection along every ray.

The formula is piecewise algebraic. A branch is selected by which member of
\(\{1,g_1,\ldots,g_m\}\) attains the maximum. At a switching seam where
\(g_i=g_j\geq1\), both formulas give \(c+v/g_i=c+v/g_j\). At a seam with
the constant branch, \(g_i=1\), both formulas give \(c+v\). Thus the seam
identities establish agreement exactly, including multiple simultaneous ties.
The maximum formulation is equivalent to choosing the least positive radial
boundary parameter when a ray leaves the intersection.

The result is a symbolic algebraic map, with the positive square roots specified
by equations and order. Its values need not belong to the original coefficient
field: evaluating a boundary root can require an additional quadratic extension.
The certificate does not silently approximate these values by rationals.

#### 1.3 A rational interior margin, and the distinction from reach

Let \(b_i=2Q_ic+\ell_i\),
\(G_i=\sum_j|(b_i)_j|\), and \(H_i=\sum_{jk}|(Q_i)_{jk}|\).
For \(\|h\|_2\leq r\), each coordinate has absolute value at most \(r\),
so

\[
 q_i(c+h)\leq-s_i+G_ir+H_ir^2.
\]

The engine starts with \(r=1\) and halves it until
\(s_i-G_ir-H_ir^2\geq s_i/2\) for every \(i\). The process terminates
because every \(s_i\) is positive and the finite sums \(G_i,H_i\) are fixed.
All comparisons use the ordered coefficient field; the returned \(r\) is a
positive rational. The closed Euclidean ball of this radius about \(c\)
satisfies every inequality with residual at least \(s_i/2\).

This quantity is an **interior radius**, not the reach of the boundary. The
closed convex set \(C\) has infinite metric-projection reach: for any point
\(x\), minimizing \(\|x-y\|^2\) over \(C\) has a minimizer by compactness
after restricting to a sufficiently large ball. If two distinct minimizers
\(y,z\) existed, convexity would make their midpoint feasible and the identity

\[
 \left\|x-\frac{y+z}{2}\right\|^2
 =\frac{\|x-y\|^2+\|x-z\|^2}{2}-\frac{\|y-z\|^2}{4}
\]

would contradict minimality. Hence the nearest point is unique at every finite
distance. The certificate makes no positive reach assertion about
\(\partial C\), and makes no assertion that the synthesized radial map is
the metric projection. For some inputs those maps agree; equality is not used.

### 2. Exact rational degree-three and degree-four curves

The curve request consists of a sparse polynomial \(F(x,y)\), two rational
coordinate functions

\[
 \phi(t)=\left(\frac{N_x(t)}{D_x(t)},\frac{N_y(t)}{D_y(t)}\right),
\]

and a linear view \(\pi(x,y)=a x+b y+c\). The target is the entire real
affine curve \(F=0\), not merely whichever subset is reached by real
parameters. The engine must prove these coincide before returning `CERTIFIED`.

The implemented slice allows implicit degrees two, three, and four; reduced
coordinate numerator and denominator degrees at most four; inverse synthesis
of bivariate degree at most four (a supplied inverse can have higher degree
and is checked by the same identities); rational real event parameters and rational
real exceptional/singular points; ordinary cusps and transverse real nodes.
It also requires parameter infinity to map to infinity, so no finite affine
point needs an additional parameter chart. These are explicit algorithmic
boundaries, not undecidability claims about other rational curves.

#### 2.1 Identity, irreducibility, and generic inverse

First the engine reduces each rational coordinate function and verifies the
polynomial identity \(F(\phi(t))=0\). It then pulls back every bivariate
monomial of total degree less than \(d=\deg F\), clears a common nonzero
denominator, and computes the rank of their univariate coefficient matrix.
Full column rank proves that no nonzero polynomial of lower total degree
vanishes on the parametrization. Since the matrix has rational coefficients,
its rank remains full over \(\mathbb C\). If \(F\) factored over
\(\mathbb C\), one proper factor would vanish under substitution into the
field \(\mathbb C(t)\), contradicting this rank statement. Thus \(F\) is
absolutely irreducible and has the declared minimal implicit degree.

To synthesize a generic inverse, the engine searches rational polynomials
\(U,V\) of increasing total degree up to four for

\[
 U(\phi(t))-tV(\phi(t))=0,\qquad V(\phi(t))\not\equiv0.
\]

After substitution, this is a homogeneous rational linear system in the
coefficients of \(U,V\). Its nullspace is searched for a vector whose
denominator pullback is nonzero. The resulting identity proves
\(t=U(x,y)/V(x,y)\) at every parametrized point with \(V\ne0\), and
establishes the function-field equality
\(\mathbb Q(N_x/D_x,N_y/D_y)=\mathbb Q(t)\).
A map such as \(t\mapsto(t^2,t^4)\) cannot satisfy this condition and is not
silently accepted as a normalization parametrization.

The certificate also verifies two explicit coordinate-recovery identities.
Put \(k_j=\max(\deg N_j,\deg D_j)\). Clearing the inverse denominator gives

\[
 V^{k_j}\left(N_j(U/V)-x_jD_j(U/V)\right)=FQ_j,
 \qquad j\in\{x,y\},
\]

with a displayed polynomial quotient \(Q_j\). At a real point \(p\) with
\(F(p)=0\) and \(V(p)\ne0\), set \(t=U(p)/V(p)\). These identities imply
\(N_j(t)=p_jD_j(t)\). Since \(N_j,D_j\) are coprime, \(D_j(t)=0\) would
also force \(N_j(t)=0\), contradicting their polynomial Bézout identity.
Thus both denominators are nonzero and \(\phi(t)=p\).

#### 2.2 Complete exceptional fibers and real-affine coverage

The preceding argument leaves exactly the real solutions of \(F=V=0\).
The engine enumerates these using a nonzero bivariate resultant, then solves
each specialized univariate fiber by a polynomial gcd. Every real inverse-
denominator zero along the parameter line is enumerated separately. For each
exceptional plane point, the certificate gives **all** valid real parameter
preimages and requires at least one. Thus an isolated real point whose
normalization preimages are nonreal prevents a false coverage claim.

Real root lists are certified without numerical approximation. Squarefree
factorization removes multiplicities, every displayed rational root is divided
out exactly, and a Sturm remainder sequence proves that the remaining factor
has zero real roots. If the remaining factor has real roots, this slice returns
`INCONCLUSIVE`, with exact isolating intervals as diagnostic information.
Complex roots of the remaining factor do not require exclusion of a valid
real certificate.

The root and elimination procedures use finite explicit resource limits for
rational-root candidate enumeration. Exhausting such a limit also produces
`INCONCLUSIVE`; it does not establish nonexistence.

The same elimination process, applied to \(F,F_x,F_y\), enumerates the entire
real singular locus. A resultant identity is necessary for every common zero,
including specializations in which the eliminated degree drops. A pair of
polynomials both independent of the eliminated variable is never used as a
resultant certificate. The engine's resultant calculation uses fraction-free
polynomial elimination. Independently, the checker verifies its polynomial
identity by rational Sylvester determinants at \(B+1\) distinct points, where
\(B=n\deg_x A+m\deg_x B\) is the determinant's degree bound for eliminated
degrees \(m,n\). Equality at that many points, together with the degree bound,
proves equality of the polynomials.

Because a reduced rational function diverges at each of its real poles, and
at least one coordinate numerator has degree greater than its denominator,
\(\|\phi(t)\|\to\infty\) when \(t\) approaches any excluded parameter
or either end of the real line. Consequently \(\phi:D\to\{F=0\}\),
where \(D=\mathbb R\setminus\{\text{real poles}\}\), is proper. Indeed,
the preimage of a compact set stays bounded and a positive distance away from
every excluded parameter, and is closed there. Generic inverse identities
and the complete finite exceptional fibers determine all failures of
injectivity. When there are none, a proper continuous bijection has a
continuous inverse: images of closed sets are closed, as follows by taking a
convergent image sequence, restricting to a compact neighborhood of its
limit, and extracting a convergent preimage subsequence.

#### 2.3 Smooth folds, ordinary cusps, and transverse nodes

At a finite nonsingular parameter \(t_0\), expand

\[
 \phi(t_0+s)=p+A_1s+A_2s^2+A_3s^3+O(s^4).
\]

All three vectors are rational and displayed in the certificate. The solver
computes derivatives; the independent checker computes Taylor coefficients by
the recurrence for division of power series. This avoids trusting the solver's
derivative implementation.

**Smooth fold.** Let \(h=\pi\circ\phi\). If \(A_1\ne0\),
\(\nabla F(p)\ne0\), \(h'(t_0)=0\), and \(h''(t_0)\ne0\), then
\(h'\) changes sign at \(t_0\). Both neighboring parameter intervals map
onto an overlapping interval of view values. Their plane points are distinct
because the regular branch is locally injective. Hence no function of the
unenriched view alone can recover every point of this branch while fixing it:
two different required outputs have the same input. The obstruction is loss
of projection injectivity on a smooth curve, not an algebraic singularity.

**Ordinary cusp.** A single real preimage with
\(A_1=0\) and \(\det(A_2,A_3)\ne0\) has the ordinary cusp condition.
An invertible linear change of plane coordinates sends \(A_2,A_3\) to the
standard basis, giving \(x=s^2+O(s^4)\), \(y=s^3+O(s^4)\). For sufficiently
small nonzero \(s\), \(y'(s)=3s^2+O(s^3)>0\). Thus the parametrization is
locally one-to-one and its inverse is continuous, including at the cusp.
The complete properness and fiber checks establish global inverse continuity
when there are no nodes elsewhere.

The cusp admits no regular \(C^1\) immersed interval through its singular
point with that local image. All sufficiently close image points have their
normalized secant direction tending to the same ray determined by \(A_2\).
A \(C^1\) parametrization with nonzero derivative would instead approach
opposite tangent rays from its two parameter directions. This contradiction
is a differential obstruction. It is not a failure of continuity of the
normalization inverse.

Nor is a cusp by itself a topological nonretraction obstruction. For example,
the entire cusp \(y^2=x^3\) is a retract of \(\mathbb R^2\) by

\[
 (x,y)\longmapsto\bigl((\sqrt[3]{y})^2,y\bigr).
\]

The formula is continuous, lands on the cusp, and fixes every cusp point.
The engine makes no claim excluding this map.

**Transverse node.** If a singular point has exactly two real preimages
\(t_1\ne t_2\), both tangent vectors are nonzero, and
\(\det(\phi'(t_1),\phi'(t_2))\ne0\), the certificate establishes two
transverse regular branches. A continuous section of the normalization map
near the crossing is impossible. Along regular points approaching the first
branch, the unique inverse parameter tends to \(t_1\); along regular points
of the second, it tends to \(t_2\). Continuity at their common plane point
would require the same value to equal these two distinct limits. Retaining
the normalization parameter resolves the branches by preserving two distinct
points above the crossing. It does not define a continuous way to recover
that parameter from the original plane curve.

A regular normalization branch can also have a fold whose plane image is a
node; the output distinguishes this from a smooth fold by checking
\(F_x,F_y\) at the image point. Higher-order cusps, tangential double
branches, larger multiple fibers, and higher-order regular projection
ramification are outside this slice and produce `INCONCLUSIVE`.

#### 2.4 Certified sheets and an actual enriched retraction

The engine computes all real zeros of the numerator of the reduced derivative
\(h'\), excludes parameter poles, and divides \(D\) at the remaining
critical parameters. On each open interval \(I\), \(h'\) is continuous and
nonzero. Its sign, checked at one rational sample, is constant on \(I\).
Therefore \(h|_I\) is strictly monotone and has a continuous inverse on the
open interval between its exact one-sided endpoint limits.

For a view value \(u\) in that interval, reconstruction is the unique real
root \(t\in I\) of

\[
 N_h(t)-uD_h(t)=0.
\]

This is an algebraic root descriptor with explicit coefficients and isolating
parameter interval. Finite critical endpoints are added with their exact
parameter values. Adjacent endpoint records are identified by equality of
the parameter; a node's distinct parameters remain distinct. The resulting
topology is the topology induced by the parameter line. Giving branch labels
the discrete topology at a fold would not produce this continuous topology,
and is not the certificate's interpretation.

The output also synthesizes an actual globally continuous repair on a
precisely stated enriched ambient space. Define

\[
 E=D\times\mathbb R^2,\qquad
 G=\{(t,\phi(t)):t\in D\},\qquad
 R_E(t,w)=(t,\phi(t)).
\]

The denominators are nonzero on \(D\), so \(R_E\) is rational and continuous
on \(E\), has image in \(G\), and fixes \(G\). For

\[
 v(t,w)=(t,\pi(w)),\qquad
 r(t,u)=(t,h(t)),
\]

the exact view-commutation identity is

\[
 v\circ R_E(t,w)=(t,h(t))=r\circ v(t,w).
\]

The retained parameter is an explicit input coordinate. This construction
does not assume that a node parameter, or both sides of a smooth fold, can
be reconstructed continuously from the unenriched view. No minimality of
the amount of retained metadata is asserted.

### 3. Input and output schema

Rationals are JSON integers or exact rational strings, such as `"-3/7"`.
Floating-point numbers are rejected. Univariate coefficient arrays are in
ascending powers. A sparse plane polynomial is a list of records
`{"powers":[i,j],"coefficient":r}` and denotes the sum of
\(r x^i y^j\). Repeated monomials are summed exactly.

#### Convex input

```json
{
  "kind": "convex_repair",
  "coordinates": ["u", "v"],
  "center": [0, 0],
  "constraints": [
    {"quadratic": [[2, 1], [1, 2]], "linear": [0, 0], "constant": -1},
    {"quadratic": [[0, 0], [0, 0]], "linear": [1, 1], "constant": "-1/2"}
  ]
}
```

An optional field record is
`"field":{"polynomial":[-2,0,1],"interval":[1,2]}`. In that case an entry
`{"numerator":[0,1],"denominator":[1]}` denotes the selected positive
\(\sqrt2\). Matrices, vectors, and the center may use these entries.

The convex certificate returns the input inequalities, exact LDL factors,
center slacks, gradients and absolute coefficient sums, a rational interior
radius and each residual, the radical/root descriptor for each gauge, the
maximum-gauge map, seam equality rule, and the precisely delimited reach claim.

#### Curve input

```json
{
  "kind": "curve",
  "coordinates": ["x", "y"],
  "implicit": [
    {"powers": [0, 2], "coefficient": 1},
    {"powers": [3, 0], "coefficient": -1},
    {"powers": [2, 0], "coefficient": -1}
  ],
  "parameterization": {
    "numerators": [[-1, 0, 1], [0, -1, 0, 1]],
    "denominators": [[1], [1]]
  },
  "projection": {"linear": [1, 0], "constant": 0}
}
```

The inverse is synthesized by default. An optional `normalization_inverse`
record gives sparse `numerator` and `denominator` polynomials to be checked;
it does not bypass any identity, coverage, or singularity check.

The certificate gives the reduced rational parametrization, zero substitution
identity, lower-degree rank certificate, inverse and coordinate-recovery
identities, complete real exceptional fibers and singular locus, exact
Taylor jets and classifications, normalization continuity and immersion claims,
the enriched graph retraction, the projected rational function, complete
critical parameters, monotone sheets and endpoint limits, and algebraic
reconstruction descriptors.

`solve(spec)` returns `{"kind":...,"status":"CERTIFIED","certificate":...}`,
or `INCONCLUSIVE` with a reason/code and optional diagnostic exact data.
Malformed inputs return `INVALID`. An `INCONCLUSIVE` result is not a theorem
of infeasibility or impossibility; optional diagnostic data do not turn it
into one.

### 4. Probes, controls, and reproducible checks

`repair_probes.py` supplies these algebraic inputs. The labels are used only
by the test runner and are not inspected by the solver.

| Input equations | Certified conclusion |
|---|---|
| \(x^2+y^2+x\leq2\), \(x^2+y^2-x\leq2\) | Two-quadratic intersection, continuous radial seam agreement |
| \(2u^2+2uv+2v^2\leq1\), \(u+v\leq1/2\), \(u^2-v\leq1\) | Non-diagonal quadratic, linear, and curved-wall intersection |
| \(\sqrt2a^2+b^2+a\leq4\), \(a^2+\sqrt2b^2-a\leq4\) | Ordered-\(\mathbb Q(\sqrt2)\) factors and rational interior radius |
| \(y=x^3-3x\), view \(y\) | Smooth cubic folds at parameters \(-1,1\) |
| \(y^2=x^3\), \(\phi(t)=(t^2,t^3)\), view \(x\) | Ordinary cusp, continuous normalization inverse, no regular immersed chart |
| \(y^2=x^2(x+1)\), \(\phi(t)=(t^2-1,t^3-t)\) | Transverse node with distinct parameters \(-1,1\), plus a smooth projection fold at \(0\) |
| \(y=x^4-2x^2\), view \(y\) | Degree-four curve, smooth folds at \(-1,0,1\) |
| \(2xy^2-2y^3-1=0\), \(\phi(t)=(t+1/(2t^2),t)\), view \(x\) | Genuine rational cubic, excluded pole \(0\), fold \(1\), three monotone sheets |

The well-formed negative/control requests include a negative quadratic
direction, a zero-pivot indefinite matrix, a nonstrict supplied center, a
multiple-cover parametrization, an isolated real singular point missed by real
parameters, a cubic with irrational projection critical parameters, and a
degree-five curve. They are nondecisions for the relevant implemented slice.
Tests also rename coordinates and permute the coordinate order, adjusting
coefficients and projections accordingly, and independently verify the new
certificates. A separate exact-identity failure checks that an arbitrary
parametrization is not accepted merely because its degree is suitable.

Run from the package directory:

```sh
python -m unittest -v test_repair.py
```

Every positive test invokes the independent checker. The checker imports
`checker_math.py`; it imports neither `repair_engine.py` nor `algebra.py`.
The synthesis module imports the exact arithmetic module and Python standard
library modules only.



## V. Topological obstructions, minimum cuts and affine charts

These sections specify the hypotheses, prove the certificate rules, and describe
the decided classes implemented by `topology_engine.py` and `chart_engine.py`.
`checker_topology_chart.py` imports only independent checker arithmetic, never
either synthesizer. Run the examples and mathematical properties with:

```sh
python -m unittest test_topology_chart -v
```

### 1. Finite simplicial inclusions

#### Input and canonical chain bases

The structural input is:

```json
{
  "kind": "topology",
  "simplices": [[0,1,2]],
  "subcomplex": [[0,1],[1,2],[0,2]],
  "budget": 4096
}
```

Both lists generate downward closures under nonempty faces. The generated target
must be a subcomplex of the generated ambient complex. Vertices are integers or
nonempty strings; integers precede strings, integers use numerical order, and
strings use lexical order. Each simplex receives the induced increasing order.
An abstract simplicial complex is specified here, not a general delta-complex
with distinct simplices having the same vertex set. Both complexes must be
nonempty. The budget bounds each downward closure's number of simplices.

For a complex `X`, the ordered degree-`k` simplices form the basis of
`C_k(X;Q)`. The boundary matrix has coefficients

\[
\partial[v_0,\ldots,v_k]
 =\sum_{j=0}^k(-1)^j[v_0,\ldots,\widehat v_j,\ldots,v_k].
\]

Every codimension-two face has two contributions of opposite signs in
`partial partial`; therefore these matrices form a chain complex. Exact rational
row reduction gives

\[
\beta_k(X)=\#X_k-\operatorname{rank}\partial_k
                         -\operatorname{rank}\partial_{k+1}.
\]

For `i:K -> X`, let `Z_K` be any matrix whose columns form a kernel basis of
`partial_k(K)`, and let `I Z_K` be their coordinate inclusions into `C_k(X)`.
The rank of the induced homology homomorphism is

\[
\operatorname{rank}H_k(i)
 =\operatorname{rank}[\partial_{k+1}(X)\mid I Z_K]
  -\operatorname{rank}\partial_{k+1}(X).
\]

This follows because its image is exactly
`(I Z_k(K)+B_k(X))/B_k(X)`. In particular, this tests the induced map, not just a
comparison of Betti numbers.

**Split-inclusion obstruction.** If a continuous retraction `r:X -> K` exists,
then `r i = id_K`, hence `H_k(r) H_k(i)=id`. Consequently the computed rank must
equal `beta_k(K)` in every degree. A smaller rank is an exact obstruction to any
continuous retraction. Over `Q`, an injective linear map has a linear left
inverse; that algebraic fact does not construct a continuous retraction.

The `simplicial_homology` certificate records simplex counts, boundary ranks
including degree zero and one past the ambient dimension, Betti numbers, induced
inclusion ranks, and all deficient degrees. The checker constructs boundary
incidences independently and recomputes each rank.

#### Cup-product obstruction after homology injectivity

In increasing vertex order the cochain product is

\[
(u\smile v)[v_0,\ldots,v_{p+q}]
 =u[v_0,\ldots,v_p]v[v_p,\ldots,v_{p+q}].
\]

Expanding the alternating boundary shows
`delta(u cup v) = delta u cup v + (-1)^p u cup delta v`:
the two terms at the joining vertex cancel, and each remaining deleted-vertex
term appears once. Thus cocycles multiply to cocycles and changing either
factor by a coboundary changes the product by a coboundary. Restriction to a
subcomplex preserves this formula. The same singular-cochain construction makes
the induced map of every continuous map multiplicative.

**Unique-lift cup obstruction.** Suppose

\[
i^*:H^p(X;\mathbb Q)\longrightarrow H^p(K;\mathbb Q),\qquad
i^*:H^q(X;\mathbb Q)\longrightarrow H^q(K;\mathbb Q)
\]

are isomorphisms. Let `u,v` be cocycles for which `[u cup v]` is nonzero in `X`
but restricts to zero in `K`. No continuous retraction exists. Indeed a
retraction would give a multiplicative section `r*` of `i*`. Uniqueness of the
two lifts forces `r*i*[u]=[u]` and `r*i*[v]=[v]`. Multiplying gives

\[
0=r^*\bigl(i^*[u]\smile i^*[v]\bigr)=[u]\smile[v]\ne0.
\]

Over a field, restriction in cohomology is dual to inclusion in homology, so its
isomorphism condition is precisely
`beta_p(X)=beta_p(K)=rank H_p(i)` and likewise in degree `q`.
The checker verifies the displayed cochains are cocycles, recomputes their
product and restriction, and checks nonmembership/membership in the respective
coboundary row spans. The certificate rule is
`unique_lift_cup_obstruction`, with fields `degrees`, `first_cochain_X`,
`second_cochain_X`, `cup_cochain_X`, and `restricted_cup_K`; vector coefficients
are canonical rational strings.

The implemented search tests products of the rational cohomology basis vectors
it obtains by row reduction in degrees with unique lifts. This is a sufficient
criterion. It is not a decision procedure for all graded-ring splittings,
integral torsion obstructions, fundamental-group obstructions, or retraction
existence. `INCONCLUSIVE` after successful rank calculations means precisely
that the tested necessary conditions did not refute a retraction.

#### A cup obstruction not detected by Betti ranks

The probe constructs a periodic three-by-three triangulated square, identifying
opposite indices modulo three. Its two coordinate cycles form a subcomplex `K`.
The independent calculation gives

\[
\beta(X)=(1,2,1),\qquad \beta(K)=(1,2,0),\qquad
\operatorname{rank}H_*(i)=(1,2,0).
\]

Homology inclusion is injective. The generated degree-one cochains have a
nonzero cup product in degree two of `X`; the restriction to the graph `K`
vanishes because `C^2(K)=0`. The unique-lift criterion proves nonretractability.
The test suite repeats this calculation on a four-by-four subdivision, without
matching either complex to a name.

For standard background linking simplicial and singular calculations, see
Allen Hatcher, [Algebraic Topology, Chapter 2](https://pi.math.cornell.edu/~hatcher/AT/ATch2.pdf),
and the [revised Section 3.2](https://pi.math.cornell.edu/~hatcher/AT/ATch3.2.pdf),
pages 206–210 for the cochain formula, simplicial agreement, and naturality.

### 2. Block-norm products and a sharp minimum cut dimension

#### Structural class and exact map

Input `{"kind":"topology","blocks":[d_1,...,d_m]}` specifies consecutive
Euclidean coordinate blocks, each integer `d_i >= 2`. Optional `variables`
assigns `N=sum d_i` distinct coordinate labels; names have no mathematical
effect. Write

\[
q_i(x)=\sum_{j\in\text{block }i}x_j^2,\qquad
M=\{x:q_i(x)\le1\text{ for every }i\},\qquad
K=\{x:q_i(x)=1\text{ for every }i\}.
\]

Thus `M` is a compact convex subset of `R^N` with nonempty interior. Define

\[
\Sigma_0=\bigcup_i\{x\in M:q_i(x)=0\},\qquad
R_i(x)=\frac{x_i}{\sqrt{q_i(x)}}\quad(x\notin\Sigma_0),
\]

where each square root is the positive root. These formulas specify an exact
semialgebraic map: introduce `rho_i>0`, `rho_i^2=q_i(x)`, and
`rho_i R_i=x_i`. The graph has no choice of an unverified numerical root.
Each output block has squared norm one, and every point of `K` is fixed.
Continuity follows from positivity of every denominator on the stated domain.

In fact the blockwise interpolation

\[
H_i(x,t)=\left(1-t+\frac{t}{\sqrt{q_i(x)}}\right)x_i
\]

is a strong deformation retraction: its norm is
`(1-t) sqrt(q_i(x))+t`, which lies in `(0,1]`; it fixes `K` throughout.
At a point of `Sigma_0`, choose a zero block and approach along two different
unit directions in that block, keeping all other previously zero blocks on
fixed unit directions at decreasing positive radii. The two repaired limits
differ. Therefore this particular formula extends continuously across no point
of `Sigma_0`.

#### Betti numbers, ring, and explicit strata

Put `e_i=d_i-1`. The product of sphere cell decompositions, one zero-cell and
one `e_i`-cell in each factor, has zero cellular differentials. There is one
cell for every subset `J` of the factors, in dimension `sum_{i in J} e_i`.
Equivalently its Betti polynomial is

\[
P_K(t)=\prod_i(1+t^{e_i}).
\]

Its rational cohomology has generators `alpha_i` of degrees `e_i`, with
`alpha_i^2=0` and

\[
\alpha_i\alpha_j=(-1)^{e_i e_j}\alpha_j\alpha_i.
\]

The products with each generator used at most once form a basis. This can be
checked by evaluating the pullbacks of sphere generators on the product cells:
the product indexed by `J` evaluates to one on that oriented product cell and
to zero on all distinct product cells in the same degree. In particular the
product of all generators is nonzero. Since `M` is contractible and `e_i>=1`,
the uncut inclusion kills a nonzero positive-degree homology class; it cannot
admit a retraction.

The certificate lists all smooth semialgebraic strata of the chosen cut using
one of three states for every block:

| State | Exact condition | Dimension |
|---|---|---:|
| `zero` | `q_i=0` | `0` |
| `interior` | `0<q_i<1` | `d_i` |
| `boundary` | `q_i=1` | `d_i-1` |

Use exactly the state vectors with at least one `zero`. Their dimension is the
sum of the listed block dimensions. This is a disjoint smooth stratification
with `3^m-2^m` strata. A zero or boundary state is in the closure of the interior
state for that block; zero is not in the closure of boundary. These relations,
taken coordinatewise, give the frontier relation. The budget bounds `3^m`
before expansion.

The individual zero-block loci have dimensions `N-d_i`, so

\[
\dim\Sigma_0=N-d_{\min},\qquad
\operatorname{codim}_{\mathbb R^N}\Sigma_0=d_{\min}.
\]

#### Dimension lower bound: proof with explicit hypotheses

The optimization class consists of **all relatively closed semialgebraic sets
`Sigma subset M`, disjoint from `K`, for which some continuous retraction
`M minus Sigma -> K` exists**. The retraction need not be semialgebraic. The
objective is the semialgebraic dimension of the removed set. No claim is made
about minimizing its measure, its number of strata, the number of connected
components, or a view-preserving cut.

**Convex-complement lemma.** Let `M subset R^N` be a compact convex set with
nonempty interior. Let `Sigma` be relatively closed and semialgebraic, of
dimension `s`. For an integer `p>=1`,

\[
s+p+1<N\quad\Longrightarrow\quad
H_p(M\setminus\Sigma;\mathbb Q)=0.
\]

*Proof.* A singular cycle is a finite sum of continuous singular simplices,
so the union `C` of their images is compact. Relative closedness in compact `M`
makes `Sigma` compact, and disjointness gives positive distance from `C` to
`Sigma`. A sufficiently small affine contraction of `M` toward an interior
point gives a homotopy of the cycle into `int(M)` that remains closer to `C`
than half that distance. This homotopy therefore avoids `Sigma`.

The resulting cycle has compact image in the open set
`U=int(M) minus Sigma`. Apply sufficiently many common barycentric subdivisions
to its finitely many simplices. Uniform continuity makes each image lie in a
small Euclidean ball whose closure lies in `U`. Affine interpolation of its
vertex values lies in that same ball. Straight interpolation from the singular
maps to these piecewise affine maps also stays in the ball. Identical faces
use identical subdivisions and vertex values, so their boundary coefficients
still cancel. The cycle is consequently homologous in `U` to a finite affine
cycle `z`.

For each affine simplex image `tau` of `z`, the set of cone vertices whose
joining segment to some `y in tau` meets `Sigma` is a subset of the image of

\[
F:\Sigma\times\tau\times[0,1)\longrightarrow\mathbb R^N,
\qquad F(x,y,t)=\frac{x-t y}{1-t}.
\]

Its semialgebraic dimension is at most `s+p+1`. To justify the dimension fact
used here, decompose the semialgebraic domain into finitely many smooth strata
and refine by the rank of the derivative of this rational map. On each
constant-rank stratum, the constant-rank theorem gives image dimension at most
the stratum dimension. Taking the maximum gives the stated bound. A
semialgebraic subset of dimension less than `N` has empty interior: each smooth
stratum has dimension less than `N`. Therefore the finite union of these bad
vertex sets does not cover the open set `int(M)`.

Choose a vertex `v` outside that union. Every cone simplex from `v` to `tau`
stays in `int(M)` by convexity and avoids `Sigma` by its choice. The endpoint
`t=1` is already in `tau` and is disjoint from `Sigma`, so it causes no missing
case in the parameterization. The cone boundary formula gives
`partial(v*z)=z-v*(partial z)=z` for `p>=1`. Thus the cycle bounds in
`M minus Sigma`. This proves the lemma.

**Sharp cut theorem.** In the block-norm class every admissible cut satisfies

\[
\dim\Sigma\ge N-d_{\min}.
\]

Indeed choose `p=d_min-1`. The target has nonzero `H_p`, as can be seen without
the full product calculation by projecting onto a minimum-dimensional sphere
factor and including that sphere with every other factor fixed at a unit
point. These maps compose to the identity. A retraction from the complement
would make `H_p(K)` inject into `H_p(M minus Sigma)`. If
`dim Sigma < N-d_min`, the convex-complement lemma makes the latter group zero,
a contradiction. The explicit radial construction attains the lower bound.
Hence the minimum dimension is `N-d_min`, or equivalently the **maximum**
codimension is `d_min`.

This proof handles cuts meeting the boundary of `M`. Merely fixing all other
blocks at unit vectors and invoking the no-retraction theorem on individual
disks would give only a weaker dimension bound; it does not prove this theorem.
No unqualified use of Alexander duality for a ball with a boundary-intersecting
removed set is needed.

For `[2,2]`, `K` is the two-quadric product of circles in `R^4`, with Betti
numbers `(1,2,1)` and a nonzero product of its two degree-one generators. The
cut is the union of the two coordinate disks, meeting at the origin. It has
five strata, dimension two, and codimension two. Every relatively closed
semialgebraic cut supporting a retraction has dimension at least two.

The `block_norm_product_retraction` certificate explicitly records the input
dimensions, Betti coefficients, generator degrees, zero-block locus dimensions,
all cut strata, map rule, and the optimization class and attained bounds.
These are formula certificates for the stated class, not a numerical topology
estimator for arbitrary polynomial input.

### 3. Rational affine charts and the exact diagonal separation witness

#### Fixed semantics

The input format is:

```json
{
  "kind": "chart",
  "variables": ["x","y"],
  "matrix": [[1,-1],[-1,2]],
  "center": [0,0],
  "half_widths": [1,1],
  "steps": [1,1],
  "points": [["1/2","1/4"],["1/2",1]],
  "labels": ["inside","outside"],
  "budget": 4096
}
```

All numerical input is integral or rational. Boolean and floating-point
numbers are rejected. `B=matrix` must be symmetric positive definite, and the
legal body is `(x-center)^T B (x-center)<=1`. The viewport is the fixed closed
rectangle `[-h_1,h_1] x [-h_2,h_2]`. Each `2h_i/step_i` must be a positive
integer. Charts have the fixed center and form `z=A(x-center)`, with rational
invertible `A`; changing the center is not part of this family.

Cell indices are `floor((z_i+h_i)/step_i)`, except that the positive viewport
endpoint belongs to the last cell. Every point of the legal body and every
listed task point must fit. Distinct labels must have distinct pairs of cell
indices. Points need not lie in the legal body. This is the baseline's finite
task-label collision predicate; it does not quantify over unlisted points.

#### Exact support and congruence

For a row `r` of `A`, maximizing the absolute linear functional on the legal
body gives

\[
\max_{u^TBu\le1}|ru|^2=rB^{-1}r^T.
\]

For example this follows by writing the nonnegative quadratic
`(u-lambda B^-1 r^T)^T B (u-lambda B^-1 r^T)` and choosing its minimizing
`lambda`; equality is attained in the direction `B^-1 r^T`. Thus viewport
fitting requires and is equivalent to `r_i B^-1 r_i^T <= h_i^2` in each row.

For `B=[[a,b],[b,c]]`, positive definiteness gives `a>0` and
`d=c-b^2/a>0`. Rational completion of squares gives

\[
B=L^T\operatorname{diag}(a,d)L,
\qquad L=\begin{pmatrix}1&b/a\\0&1\end{pmatrix}.
\]

No square root is required to align the principal quadratic summands.
The solver includes this alignment, the version pivoting on `c`, the identity
direction matrix, and rational separating row functionals derived from
differently labelled point pairs. For linearly independent offsets `p,q`, the
pair functional is the unique rational row `r` with `rp=1`, `rq=-1`. It is
combined with its perpendicular row or a coordinate row when the determinant
is nonzero. Zero-offset cases use a rational functional of the nonzero offset.
This is a finite structural candidate generator, not a list of named shapes.

For any nonzero candidate row with support square `q` and maximum absolute task
value `T`, put `U=max(1,q,T)` and `s=h/(2U)`. Because `max(1,q)>=sqrt(q)`,
the scaled row has legal support and task values at most `h/2`. The emitted
rational radius bound `s max(1,q)` certifies this without approximating a root.

#### Universal positive-diagonal obstruction

When `step_i=h_i`, each axis has exactly the two cells split at zero. For every
positive diagonal matrix `diag(a_1,a_2)`, the sign of each task displacement
coordinate is unchanged. Coordinates equal to zero always belong to the
positive-index cell. Consequently two differently labelled displacements with
the same coordinate sign cells collide under **every positive real diagonal
chart that fits the body and points into this viewport**. This statement is
stronger than the rational diagonal obstruction and uses no sample of scales.

Conversely if no such pair exists, every sufficiently small positive diagonal
scale fits the bounded body and finite task list and separates their labels.
Thus diagonal feasibility is completely decided for this central two-by-two
grid. The certificate rules are `central_grid_diagonal_obstruction`, giving
the pair and invariant cell, and `central_grid_diagonal_feasibility`, giving
all invariant cells. Other grids do not receive this universal conclusion.

#### Strict oblique witness with actual wall-side labels

Take

\[
B=\begin{pmatrix}1&-1\\-1&2\end{pmatrix},\quad
p=(1/2,1/4),\quad q=(1/2,1),\quad
h=(1,1),\quad\mathrm{step}=(1,1),\quad c=0.
\]

Here `p^T B p=1/8<1` and `q^T B q=5/4>1`, so the finite labels really are
opposite sides of the quadratic wall. Both points have two positive
coordinates, proving the universal diagonal collision in cell `(1,1)`.

The synthesized rational chart

\[
A=\frac12\begin{pmatrix}1&-1\\0&1\end{pmatrix}
\]

satisfies `A B^-1 A^T=(1/4)I`, hence maps the entire legal body into
`[-1/2,1/2]^2`, within the same viewport. Moreover

\[
Ap=(1/8,1/8),\qquad Aq=(-1/4,1/2).
\]

Their cells are `(1,1)` and `(0,1)`. Their minimum distance to their cell
boundaries is exactly `1/8`. The body and the tasks have certified viewport
slack `1/2`. Finally

\[
A^{-1}=\begin{pmatrix}2&2\\0&2\end{pmatrix},\qquad
\inf_{v\ne0}\frac{\|Av\|_\infty}{\|v\|_\infty}
=\frac1{\|A^{-1}\|_\infty}=\frac14.
\]

These are three different quantities: finite-task grid clearance, legal-body
viewport slack, and the global linear co-norm. None is stated to be a reach
bound or all-points wall-classification margin.

#### Why the continuum version is false

Suppose the ambient domain includes points on both sides of every point of the
ellipse. An invertible affine chart cannot make every grid cell monochromatic
on these two open sides while keeping the whole ellipse in the viewport.
Any ellipse point not on the preimage of a grid line lies in the relative
interior of a cell and has a neighborhood meeting both sides, since the wall
gradient there is nonzero. Thus monochromatic cells would force the ellipse
to lie in the union of finitely many affine lines. Every affine line meets a
positive-definite quadratic ellipse in at most two points, whereas the ellipse
has infinitely many points. This is impossible. The strict witness above is
therefore asserted only for the explicitly specified finite-label task.

#### Margins, certificate fields, and finite Pareto frontier

Every entry of `candidates` has `matrix`, `row_support_squared`,
`row_radius_bounds`, `transformed_points`, `cells`, `viewport_margin`,
`grid_margin`, `conorm_inf`, and `cost`. The independent checker recomputes the
matrix inverse, supports, transformed points, floor cells, cell collisions,
and each metric from the input and this matrix.

`grid_margin` is the minimum distance, over all task points and coordinates,
to the two endpoints of the cell interval assigned on that axis. It includes
the outer viewport boundaries. A point exactly on a cell boundary has margin
zero even if distinct-label cells are different. `viewport_margin` is the
minimum of `h_i-max(radius_bound_i,max_task_abs_i)`; the squared radius bound
must dominate the exact support square. For a nonsingular `A`, the infinity
co-norm is exactly `1/||A^-1||_infinity`.

Costs are minimized componentwise:

\[
(\mathbf1_{A\ne I},\ -\operatorname{conorm}_\infty(A),\ -\mathrm{grid\_margin}).
\]

`frontier_indices` is exactly the set of candidate indices for which no listed
candidate has all three costs no greater and at least one strictly smaller.
Equal cost vectors do not strictly dominate each other. The checker performs
all comparisons independently. The scope is
`listed_finite_rational_affine_catalogue`: no global optimality over all rational
or real matrices follows from this finite frontier.

`point_quadratic_values` records the exact quadratic values of the task
displacements, independently of what strings the user assigned as labels.
`STRICT_AFFINE_SEPARATION` requires both a verified candidate and the universal
positive-diagonal obstruction. A successful affine candidate with unknown or
feasible diagonal status yields `AFFINE_GRID_CHART_FOUND`. No feasible candidate
yields `INCONCLUSIVE`, even when the diagonal family was proved impossible.
The budget bounds the number of base matrices examined; an exhausted search
does not negate already verified feasible matrices, and never proves that all
affines fail.



## VI. Executable validation

The final package was tested with Python 3.12.16 using only the standard
library. The integrated test command passes **68 tests**. The probe runner
synthesizes and independently checks **25 requests**: **21 positive
certificates** and **4 explicit INCONCLUSIVE results**. The latter assert no
existence or nonexistence theorem. Exact inputs, outputs and checker results
are written to the chosen output directory, including a summary in `PROBE_RESULTS.json`.

Run from this engine directory:

```sh
python test_suite.py
python run_probes.py --output /tmp/spatial-repair-probes
python engine.py evidence/01_claim_only_spatial_incidence.request.json -o result.json
python checker.py result.json --request evidence/01_claim_only_spatial_incidence.request.json
```

| Probe group | Count | Independently checked outcome |
|---|---:|---|
| Claim-only spatial incidence families | 2 | Depth 5, 26 nodes each; the specified one-parameter family includes every real parameter value. |
| Claim-only quadric metric section | 1 | Depth 7, 15 nodes; tangent sphere is discovered from the cone, plane and vertex. |
| Six requested quadric primitives | 6 | Exact constructions, including isolated irrational line-intersection roots. |
| Convex multi-constraint intersections | 3 | Continuous retractions, seam identities and rational interior radii `1/2`, `1/8`, `1/2`; the last uses ordered algebraic coefficients. |
| Cubic and quartic curves | 5 | Complete real-affine coverage, singularity or fold classification, monotone sheets and enriched retractions. |
| Oblique affine grid | 1 | Six exact candidates; the full finite frontier and universal positive-diagonal obstruction are checked. |
| Positive topology certificates | 3 | Product-sphere minimum cut, unique-lift cup obstruction and homology-inclusion obstruction. |
| Explicit nondecisions | 4 | Degree-five curve, general higher-degree request, undetected rational topology and rational-homology limitation. |

The unit and property tests additionally cover coordinate renaming and
permutation, rational resultants, ordered-field signs, degree specialization,
complete exceptional fibers, and exact formula domains. They independently
check that cancellation does not discard the undefined inputs of expressions
such as `1/(1/t)` and `(1/t)^0`, and that a tangent-plane certificate requires a
symmetric quadric matrix. Geometric identifiers equal to any of the six arithmetic operator names
are checked as names, using schema-directed scalar traversal. These are
mathematical validity tests.

All universal conclusions depend on the proofs and checked hypotheses above;
passing a finite probe list is not used as a substitute for those arguments.
