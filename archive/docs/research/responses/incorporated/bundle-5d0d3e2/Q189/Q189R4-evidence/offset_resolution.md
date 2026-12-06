# The shifted six-value control: derived parts, public constants and a limit on type erasure

This is the diagnostic explicitly disclosed in request 04. It is not the
independent subject-selection exercise. Every finite calculation below is
reproduced by `python3 offset_control.py`; the program writes
`offset_results.json`, the public kit, native expansion certificates and an
exact SVG diagram.

## 1. What the native evidence directs the designer to inspect

The native set is \(X=\mathbb Z/6\mathbb Z\), with equality of the same native
values across ports and the rule

\[
R(x,y,z,w)\iff w=x-y+z+1.
\tag{1}
\]

The only construction resources are fresh copies of this rule, identity
agreement, renaming and existential hiding. A supplied native value can be
queried; it is not a singleton constructor. Native counts count assignments to
actual native field identities, including hidden identities. All arithmetic
in this note is modulo six.

Every proper projection is full: fixing any three native entries uniquely
determines the fourth. All 24 role orientations fail heap recognition because
\(R(a,a,a,a)\) is false for every \(a\), whereas a heap graph would make it true.
This rejection identifies a failed hypothesis, not a reason to stop designing.

The completed input/output law still says something useful. Fixing two inputs
and varying a third supplies an actual map from native values to native values.
The program enumerates these native sections before assigning an algebraic name:

\[
\begin{aligned}
A_{xy}(t)&=R\text{'s output at }(x,y,t),\\
B_{xz}(t)&=R\text{'s output at }(x,t,z).
\end{aligned}
\]

Deduplication by equality of functions produces two different six-value families.
The first includes the identity and is closed under composition and inverse.
Composing two maps of the second family returns a map of the first; composing
one of each returns a map of the second. This observed change of output family
is evidence for two public types, rather than for one untyped family of parts.

Only after computing these facts do the coordinate descriptions become useful:

\[
T_a(t)=t+a,\qquad S_b(t)=b-t.
\]

Let \(G=\{T_a\}\) and \(P=\{S_b\}\), as sets of actual functions on \(X\).
The native selectors are

\[
\alpha(x,y)=T_{x-y+1},\qquad
\gamma(x,z)=S_{x+z+1}.
\tag{2}
\]

Thus there are already two correct private factorizations, each with a unique
helper:

\[
R(x,y,z,w)
\iff\exists!g\,[\alpha(x,y)=g\land g(z)=w]
\iff\exists!p\,[\gamma(x,z)=p\land p(y)=w].
\tag{3}
\]

Both preserve actual native assignments and their counts. Their public reuse
requires the further derivations below.

## 2. The offset is a native operation, not a chosen origin

The diagonal section gives a single native permutation

\[
c(x)=R\text{'s output at }(x,x,x)=x+1.
\tag{4}
\]

Its graph is the native formula \(R(x,x,x,u)\). Its order, obtained by iterating
the computed permutation, is six. The six powers \(1,c,\ldots,c^5\) are exactly
the six functions in \(G\). In particular, **all six translation constants are
justified by the native law**, not merely the identity.

The normalized native operation is also definable:

\[
H(a,b,d,e)
\iff\exists v\,[R(a,b,d,v)\land R(e,e,e,v)].
\tag{5}
\]

It says \(e=a-b+d\). Each satisfying \(H\)-tuple has exactly one auxiliary
\(v=e+1\), so this normalization introduces no extra multiplicity. Define
\(\delta(x,y)=T_{x-y}=c^{-1}\alpha(x,y)\). The cut from the request then reads

\[
R(x,y,z,w)
\iff c\,\delta(x,y)=\delta(w,z).
\tag{6}
\]

The enumeration checks all three pair cuts. Each has six disjoint compatibility
classes and therefore admits an exact deterministic equality interface. Naming
a compatibility class is only a preliminary factorization; the section
functions give the operational meaning at the cut in (6).

Neither normalization nor the canonical successor chooses an element of \(X\).
Every translation \(x\mapsto x+t\) preserves the original law. These are exactly
its automorphisms: any automorphism must commute with the definable six-cycle
\(c\), and a bijection commuting with a full cycle is one of its powers.
Consequently no native point is fixed by all native automorphisms.

The reflection functions transform under a native change of coordinates as

\[
T_t S_b T_t^{-1}=S_{b+2t}.
\tag{7}
\]

No individual \(P\)-value is fixed by all these automorphisms either. Thus
neither a native \(X\)-constant nor a particular \(P\)-constant is definable
without a further premise. This is an intrinsic obstruction, independent of a
chosen drawing convention. It does not apply to \(G\)-constants: conjugation
fixes every translation, and (4) actually constructs each of them.

A supplied native point \(o\) changes the situation. It licenses native
addition \(x*_o y=H(x,o,y)\), and the reflection \(t\mapsto 2o-t\); composing
that reflection with \(c^k\) yields every reflection constant. Without \(o\),
the proposed native operation \(x+y\) is not equivariant under simultaneous
translation of its two inputs and output, so it cannot be published as a native
operation.

## 3. Public types and native definitions of their operations

The two function families have the composition table

\[
\begin{array}{c|cc}
\text{left after right}&G&P\\\hline
G&G&P\\
P&P&G
\end{array}
\]

and explicit laws

\[
\begin{aligned}
T_aT_b&=T_{a+b}, & T_aS_b&=S_{a+b},\\
S_aT_b&=S_{a-b}, & S_aS_b&=T_{a-b}.
\end{aligned}
\tag{8}
\]

Translations invert by negating their parameter; each reflection is its own
inverse. These are equality statements about the computed functions, not a
proposed extra validation table.

### Pair interpretations

A \(G\)-value has native representatives \((a,b)\) denoting \(T_{a-b}\), with

\[
(a,b)\sim_G(c,d)\iff H(a,b,d,c).
\tag{9}
\]

A \(P\)-value has native representatives \((a,b)\) denoting \(S_{a+b+1}\), with

\[
(a,b)\sim_P(c,d)\iff H(a,c,b,d).
\tag{10}
\]

Both domains are all native pairs. Each equivalence class has exactly six
representatives. Equality of \(G\) and \(P\) values is therefore grounded in
the native law. The sorts remain different despite having the same number of
values.

For representatives \(g=(a,b)\in G\) and \(p=(a,b)\in P\), basic public rules
have native definitions:

| Public statement | Native definition |
|---|---|
| \(\alpha(x,y)=g\) | \(R(x,y,b,a)\) |
| \(\delta(x,y)=g\) | \(H(x,y,b,a)\) |
| \(g(x)=y\) | \(H(a,b,x,y)\) |
| \(\gamma(x,z)=p\) | \(H(x,a,z,b)\) |
| \(p(x)=y\) | \(R(a,x,b,y)\) |
| \(g=1_G\) | \(a=b\) |
| \(g=c\) | \(R(b,b,b,a)\) |
| \(g=c^k\) | A length-\(k\) native successor path from \(b\) to \(a\); for \(k=0\), equality |

The four product rules are native too. Let the two inputs have representatives
\((a,b),(c,d)\) and the output \((e,f)\), interpreted in the respective sorts:

| Product type | Native formula |
|---|---|
| \(GG\to G\) | \(\exists u\,[H(c,d,f,u)\land H(a,b,u,e)]\) |
| \(GP\to P\) | \(\exists u\,[H(a,b,c,u)\land H(u,e,d,f)]\) |
| \(PG\to P\) | \(\exists u\,[H(a,c,b,u)\land H(u,e,d,f)]\) |
| \(PP\to G\) | \(\exists u\,[H(a,c,b,u)\land H(u,d,f,e)]\) |

Every displayed auxiliary is determined by its native inputs. Identity-only
fields can be introduced by \(\exists s\,R(x,x,x,s)\), which is true at every
native \(x\) with one determined \(s\). There is no unsupported free native
value constructor.

Substitute (5), (9), (10), and the tables into any finite correctly typed
assembly. Use one pair per actual \(G/P\)-identity and the same pair at every
reference. Rename private identities apart between independent instances.
The result is an expression using only the original native rule, equality and
hiding. Conversely (3) expands every native rule. Therefore the native
\(X\)-output relation range of this public calculus is **exactly** the native
range specified before selecting these parts.

### A bijective compiler when an actual native frame exists

For an existing \(r:X\), record \(u_g=g(r)\) and \(v_p=p(r)\). Evaluation at
\(r\) is a bijection on each of the two families separately. The native compiler
uses the following local equations:

| Public operation | Native equation in frame \(r\) |
|---|---|
| \(\alpha(x,y)=g\) | \(R(x,y,r,u_g)\) |
| \(\delta(x,y)=g\) | \(H(x,y,r,u_g)\) |
| \(g(x)=y\) | \(H(u_g,r,x,y)\) |
| \(\gamma(x,z)=p\) | \(R(x,r,z,v_p)\) |
| \(p(x)=y\) | \(H(v_p,x,r,y)\) |
| \(gh=k\) | \(H(u_g,r,u_h,u_k)\) |
| \(gp=q\) | \(H(u_g,r,v_p,v_q)\) |
| \(pg=q\) | \(H(v_p,u_g,r,v_q)\) |
| \(pq=g\) | \(H(v_p,v_q,r,u_g)\) |

This is a bijection on full assignments, including actual private native
identities in expanded macro certificates. The frame can be private. It need
not be an exported attachment, and its value need not be a distinguished point.

If no actual native identity exists, a new free frame introduces exactly six
native assignments per canonical typed assignment. Retaining the frame allows
a conditional observation at a supplied native value. Counting all native
assignments retains the factor. Erasing it is an explicitly different quotient
count promise. Supplying a native point removes the factor constructively.
The empty assembly stays the empty native assembly, with count one; it needs
no frame at all.

## 4. Exact native range and exact count constraints

The original relation (1) is the affine equation

\[
w-x+y-z=1.
\]

Equality is a homogeneous linear equation. Thus every native expression is a
finite affine linear system over \(\mathbb Z_6\), with each equation's
coefficients summing to zero. Projection of an affine solution set is an affine
solution set or the empty set.

**Native relation theorem.** For \(n\geq1\), a relation on \(X^n\) is native
definable exactly when it is empty or an affine coset invariant under simultaneous
translation of all its coordinates.

Here an affine coset means \(b+U\), where \(U\) is a subgroup of
\(\mathbb Z_6^n\). Because scalar multiplication is repeated addition, these
subgroups are exactly its \(\mathbb Z_6\)-submodules.

**Proof of completeness.** The Chinese remainder decomposition
\(\mathbb Z_6\cong\mathbb F_2\times\mathbb F_3\) splits \(U\) into two vector
subspaces. Every vector subspace is the common kernel of its annihilating linear
forms. Lifting these forms back to \(\mathbb Z_6\) presents \(b+U\) by affine
equations. Simultaneous-translation invariance says that the diagonal vector
\((1,\ldots,1)\) belongs to \(U\), so every lifted equation has coefficient
sum zero.

For an equation \(\sum_i a_ix_i=k\), take \(r=x_1\). Form the translations
\(\delta(x_i,r)\), multiply their powers \(a_i\), and compare the result with
the native constant \(c^k\). The equation is equivalent because
\(\sum_i a_i=0\). All these operations have native definitions above. Their
intermediate values are determined. Conjoin the equations for all annihilating
forms. The empty relation is supplied by \(R(r,r,r,r)\), which has no native
assignment. Full native domains are supplied by the successor graph with its
determined output hidden. This proves constructive coverage. ∎

The same argument describes the **support** of mixed public interfaces. In
temporary coordinates, native points transform with weight 1, \(G\)-values
with weight 0, and \(P\)-parameters with weight 2 under a common native
translation. Their definable relations are the affine cosets invariant under
that weighted translation. Introduce a common native frame, convert each
public value to its evaluation there, and apply the theorem. This statement
is about support; extra frame and decoder witnesses still carry the counts
specified by their actual constructions.

### Counting theorem

For fixed retained native values, write the remaining system as
\(A y=b\) on \(m\) actual hidden native identities. Its count is zero when
inconsistent. Otherwise it is

\[
2^{m-\operatorname{rank}(A\bmod2)}
3^{m-\operatorname{rank}(A\bmod3)}.
\tag{11}
\]

The code checks this independent calculation against direct native-table
enumeration. The count is constant on all lawful retained boundary tuples:
the consistent fibers are cosets of the same kernel.

For a nonempty native boundary, every constant weight \(2^a3^b\) over a
native-definable support is attainable. Add \(a\) independent hidden
translation variables constrained by \(2g=0\), and \(b\) constrained by
\(3h=0\), using an existing retained native value as frame. These constraints
have respectively two and three choices, and all compiler witnesses are
determined.

An unconditional closed native expression with at least one actual native
identity has either zero assignments or a count
\(6\cdot2^a3^b\). Both field kernels include the diagonal direction, so both
exponents in (11) are positive. All these nonzero counts are attained by a
free frame and the preceding torsion constraints. The empty expression, if
admitted as the unit, has count one. No other closed raw count is possible.

For example, \(g^2=1_G\) has two canonical transport solutions. Its compilation
with a free native frame has twelve assignments. A supplied observation at a
retained frame gives conditional count two; an unpointed unconditional native
expression cannot have count two.

## 5. A real obstruction: do not erase the two public types

The twelve actual functions \(G\cup P\) physically compose to a nonabelian
group: for example \(T_1S_0=S_1\), whereas \(S_0T_1=S_5\). This fact does
**not** authorize publishing a single native-interpreted group type with an
unknown choice of translation or reflection as one of its values.

**Affine interpretation obstruction.** Every group interpretable by the
original native primitive-positive constructors is abelian.

**Proof.** A nonempty native-definable domain in a power of \(X\) is an affine
coset. After a temporary coordinate choice it is an abelian group \(A\).
A native-definable equivalence relation on it is affine and reflexive. Its
graph therefore includes the diagonal subgroup, and
\((a,b)\) is equivalent exactly when \(a-b\) belongs to a fixed subgroup
\(N\). Its quotient is an affine copy of \(A/N\).

A native-definable operation on the quotient has an affine graph. If it is a
total binary operation, it has the form
\(\mu(u,v)=L(u)+M(v)+d\), with additive maps \(L,M\). If \(e\) is a group
identity, the two identity laws force \(L=M=\mathrm{id}\) and \(d=-e\).
Consequently \(\mu(u,v)=u+v-e\), which is commutative. ∎

The twelve-function group is nonabelian, so it cannot be such a public group.
This is stronger than saying its particular proposed tuple encoding failed.
It rules out every native primitive-positive quotient interpretation of
that group under the existing resources.

There is also a direct native-output obstruction, without assuming a particular
interpretation format. If one unknown value \(f\in G\cup P\) may be reused at
two inputs, then
\[
\exists f\,[f(x_1)=y_1\land f(x_2)=y_2]
\iff y_2-y_1=\pm(x_2-x_1).
\]
This relation has 360 native four-tuples: 288 have one function witness and 72
have two, for 432 typed assignments in total. A nonempty affine relation over
\(\mathbb Z_6\) has cardinality \(2^a3^b\); 360 has a factor five. Thus this
new native conclusion is outside the original authoring range. The code
enumerates it directly from the twelve derived permutations. The separate
\(G\)- and \(P\)-typed contexts each remain native; silently allowing the
unknown type supplies a previously unavailable union of their relations.

The completed justified language keeps \(G\) and \(P\) as separate sorts and
uses the four typed products (8). The type of an attachment is structural
information in the authored expression; it is not a new variable whose value
chooses a branch. This language already has exact coverage of the original
native authoring range.

If the authoring need requires a single varying tag selecting translation or
reflection, add an explicit native tagged-sum and case-dependent application
resource. That is a precise change of native capability. It cannot be supplied
by silently identifying the existing sorts or by declaring all twelve physical
wirings to be values of a new freely composable native group. A point alone
licenses reflection constants, but it does not supply this nonlinear case
operation.

## 6. A rival that is correct on every single rule and fails on a new use

The raw selector \(\alpha(x,y)=T_{x-y+1}\) correctly explains every original
native rule by (3). A rival keeps that correct local interpretation but
publishes the cancellation law

\[
\alpha(x,y)\alpha(y,z)=\alpha(x,z).
\tag{12, false}
\]

The actual composite is

\[
\alpha(x,y)\alpha(y,z)=c\,\alpha(x,z).
\tag{13}
\]

For a new native context, let one completed move be applied after another:

\[
\exists u\,[R(x,y,t,u)\land R(y,z,u,w)].
\tag{14}
\]

It has \(w=x-z+t+2\). The rival reduces it to \(R(x,z,t,w)\), giving
\(w=x-z+t+1\). The two relations on \((x,y,z,t,w)\) are disjoint. At supplied
\(x=y=z=t=0\), the lawful native result is \(w=2\); the rival gives \(w=1\).
Both designs agreed on every familiar one-rule construction. The false
conclusion enters specifically when the completed part is freely composed.

The executable exercise promotes the correct move to a four-argument weighted
interface, discards its old private transport identity, instantiates the export
twice with fresh private names, and then expands its certificates. It obtains
1,296 native assignments and 1,296 public tuples of weight one, exactly matching
the two original native rules. The native compiler rejects a false interface
certificate rather than treating successful table evaluation as admission.

### Equal total counts can also conceal a reflection constraint

The native birth \(p=\gamma(x,x)\) gives the three odd reflection parameters,
each with two private native choices of \(x\). Its total native count is six.
A rival export allowing all six reflections once each also has total count six.
Attach the new continuation \(p(t)=t\). The true export has no solution, because
\(2(t-x)=1\) is impossible modulo six. The rival has six solutions, from the
three even reflections and their two fixed points each. The exact joint
weighted export retains the missing parity restriction and its multiplicities.

## 7. Drawings and the choices they offer

A six-strand bundle displays an actual native-value permutation. Serial
connection performs (8), reversal gives inverse, and endpoint equality checks
the resulting map. Full bundles carry \(G\) or \(P\) type marks. Crossings do
not join strands. Only complete bundles are attachment ports; individual
display positions are not new native variables and add no multiplicity.

For the cut (6), the diagram visibly inserts the derived successor bundle
\(c\). The supplied figure traces \(\delta(2,5)=c^3\), then \(c\), giving
\(c^4=\delta(2,4)\); hence the native tuple \((2,5,4,2)\) is lawful.

Two display styles serve the same mathematical work:

- Six paths expose the complete functions on the actual native values and
  permit checking composition by tracing endpoints.
- A cyclic six-position dial describes a translation by its number of successor
  steps and a reflection by reversal plus displacement. Addition or subtraction
  of those steps performs (8); the native labels give the readback dictionary.

Both require the type and the offset to remain explicit. The dial is a compact
algebraic display; the full paths show every input/output correspondence. No
human reading-speed or optimality claim follows from those different displays.

The whole native-rule stamp is still exact. The best native pair factorization
has six compatibility values at each cut. A hand-prepared affine notation can
use exactly the same parts. The discovered calculus earns its place because
it derives which constants and compositions are legal, diagnoses the rival's
new error, and supports reflection/translation reuse. It does not claim to
beat an already prepared version of itself on description length.

Input reading and section deduplication, comparisons of function families,
native interpretation checks, the public value dictionary, and each endpoint
trace are costs. An explicit six-strand map has six endpoint entries. Following
a word of \(L\) segments takes \(6L\) path steps. General native feasibility
and counts can alternatively be computed by the two finite-field linear
systems in (11). No original whole validator is hidden in an uncharged node.

## 8. Delivered checks

`offset_control.py` is a complete standard-library implementation. It derives
the kit from the native rows, rather than importing group or reflection tables.
Its outputs include:

- 216 native rows and fifteen full proper projections.
- All 24 heap-orientation failure witnesses.
- The two derived six-function families and the four composition result sorts.
- The native successor, its six powers and the exact six native automorphisms.
- Twenty-one native compiler controls, compared both by native table enumeration
  and by independent ranks over \(\mathbb F_2\) and \(\mathbb F_3\).
- The certified two-instance macro handoff and the rival's disjoint wrong result.
- The equal-total-count reflection separator and rejection of its false
  expansion certificate.
- Every one of the 216 three-field affine equations whose coefficients sum to
  zero, including inconsistent equations, with their constructive typed
  programs and native count checks.
- Refusal of unsupported native-point, reflection-point and native-binary-sum
  constructors.
- The 360-tuple non-affine native relation introduced by erasing the two
  function types, including its exact 288/72 witness-weight split.
- The exact `offset_diagram.svg` figure.

The proofs above cover arbitrary finite native expressions and arbitrary
finite admitted typed assemblies. The finite checks verify their implementation
on the disclosed control. They do not replace the independent brief required
elsewhere in request 04.

Reproduce the complete calculations and SVG from this directory:

```sh
python3 offset_control.py
```

To regenerate the supplied PNG preview as well, use Inkscape:

```sh
inkscape offset_diagram.svg --export-type=png --export-filename=offset_diagram.png
```

The PNG was visually inspected. Inkscape is not needed for any mathematical,
native-count, macro-certificate or affine-coverage check.
