# Q148 follow-up: deriving joint support and a native graphical inference

## 1. Result, scope, and what changes from the first answer

Homomorphic witness transport alone does not answer the follow-up. It explains
how a selected network witness survives a change of instance. It does not show
why several evaluations of a real function exclude a negative interior value.

A common construction does cover both examples: **derive a nonnegative linear
identity, its necessary joint constraints, and its supported native observations
or choices**. The construction below computes its coefficients and conditional
panels from raw native equations and tests. The native translations do not
provide interpolation weights, selected walks, sufficient subgraphs, face
partitions, or a successful proof invariant.

There are two precise levels of scope.

1. A general theorem constructs a finite list of guarded conic certificates from
   polynomial matrices. With exact semialgebraic decision procedures it also
   decides whether their regions cover a specified parameter domain. This is an
   exact characterization of the positive-linear argument class, not a theorem
   about every conceivable graphical proof.
2. The delivered executable uses exact rational matrices, polynomial targets,
   exact elimination, and checked nonnegative-product certificates. It succeeds
   uniformly on two independently specified growing native classes: finite
   positive network walk diagrams, and separately affine functions on boxes.
   It also derives a growing concave-quadratic repair. A guarded result outside
   these classes is not reported as a false claim.

The same consequential decision is computed in both applications: **which joint
contributions are needed, which equalities must be preserved, and which zero
contributions can disappear**. Ignoring joint constraints gives an explicitly
wrong native readback in each subject.

## 2. The common constructive theorem

### 2.1 Input mathematics

Let `D` be an exactly described semialgebraic parameter domain. Let

\[
A(t)=[a_1(t)\ \cdots\ a_n(t)]\in\mathbb R^{m\times n},
\qquad b(t)\in\mathbb R^m
\]

have polynomial entries with rational or real-algebraic coefficients. More
general coefficient presentations require effective equality, ordering and the
decision operations used below. The native interpretation of
the columns and target is specified separately. It must support one of the two
faithful interpretations in §3. This is a substantive hypothesis about the
source mathematics, not an assumption that the desired cases or proof have
already been supplied.

The algebraic question is whether

\[
A(t)\lambda=b(t),\qquad \lambda\ge0.
\tag{1}
\]

The *positive support* is `{j: λ_j>0}`. Equal column vectors mean equal tests or
equal linear observations. They do not, by themselves, mean equal native
vertices, edge records, or spatial points. Native identities remain explicit.

### 2.2 Derive the panels and their guards

For every subset `J` of at most `m` column indices, form

\[
G_J=A_J^T A_J,\qquad
\delta_J=\det G_J,\qquad
v_J=\operatorname{adj}(G_J)A_J^T b.
\]

Derive its validity region

\[
R_J=\{t:\delta_J>0,\ A_Jv_J=\delta_J b,\ v_J\ge0\}.
\tag{2}
\]

On that region set `λ_J=v_J/δ_J`, with all other coefficients zero. Include
the empty support on the region `b=0`. These are explicit polynomial guards;
no division occurs before its denominator has been proved positive.

Order supports by size and then by a fixed index order. The sets

\[
C_J=D\cap R_J\setminus\bigcup_{I\text{ earlier}}R_I
\tag{3}
\]

form disjoint successful cases. The construction derives the regions, their
coefficient identities, and their support; none is an input. There are at most

\[
\sum_{q=0}^{\min(m,n)}\binom nq
\tag{4}
\]

candidate panels. A zero coefficient is removed when reading a particular
instance. If a native equality identifies two displayed positions, their
native denotations are identified; equality of column vectors alone merely
permits choosing one observational alternative.

### 2.3 Completeness and minimum support

Suppose (1) has a solution whose positive-support columns are linearly
dependent. Choose a nonzero dependence vector `d` on that support, changing its
sign so that some `d_i>0`, and put

\[
\tau=\min_{d_i>0}\lambda_i/d_i.
\]

Then `λ−τd` is nonnegative, has the same image under `A`, and has fewer positive
coefficients. Repeating this finite reduction produces an independent support.
On an independent support the solution is unique, and (2) computes it. Therefore

\[
\bigcup_J R_J
=\{t:b(t)\in\operatorname{cone}(a_1(t),\ldots,a_n(t))\}.
\tag{5}
\]

Every minimum-cardinality feasible support is independent: otherwise the
reduction would shrink it. Thus (3) selects a minimum positive support, not just
some sufficient support. Zeros, coincidences and rank changes are covered by the
same formula. When one set of columns becomes dependent, its determinant guard
fails and an independent smaller support can take over.

An exact emptiness test for

\[
D\setminus\bigcup_JR_J
\]

decides coverage. Such tests are decidable for semialgebraic input over the
rationals or real-algebraic numbers by
[quantifier elimination over real closed fields](https://www.math.purdue.edu/~sbasu/raag_survey2011.pdf).
The executable does **not**
claim to implement unrestricted real quantifier elimination: §4 states its
implemented certificate fragment and the native classes on which it completes.

### 2.4 Exact obstruction for positive-linear arguments

At a fixed parameter, put `C=cone(a_1,…,a_n)`. If `b∉C`, there exists `c` such
that

\[
a_j\cdot c\ge0\quad(1\le j\le n),\qquad b\cdot c<0.
\tag{6}
\]

Here is a proof of the needed finite-dimensional separation fact. The support
reduction above expresses `C` as a finite union of cones on independent column
sets. Each such cone is closed: the inverse of an injective linear map on its
image is continuous, so a convergent sequence of images has nonnegative limiting
coefficients. Thus `C` is closed. It is also convex. Let `p` be a nearest point
of `C` to `b` and put `c=p−b`. For every `v∈C`, the points `p+sv`, `s≥0`, remain
in `C`; differentiating the squared distance at `s=0` gives `c·v≥0`. Varying the
scale of `p` in both directions near one gives `c·p=0`. Hence

\[
c\cdot b=-\|c\|^2<0.
\]

This proves (6). Conversely, (6) is incompatible with (1), since their dot
product would give `b·c=Σ_j λ_j(a_j·c)≥0`.

Consequently the computed cone is the **largest target region justified by
these nonnegative linear observations for the free coefficient source**. There
is no stronger positive-linear reading using the same observations. The result
is the usual [cone duality/Farkas alternative](https://web.stanford.edu/~boyd/cvxbook/bv_cvxbook.pdf), here used to derive the native
support and the displayable inference rather than merely a feasibility verdict.

## 3. Two native interpretations of the same certificate

### 3.1 A universal judgment

A native model supplies a linear functional `ℓ_c(v)=c·v`. Its hypotheses say
`ℓ_c(a_j)≥0`. The synthesized identity gives

\[
\ell_c(b)=\sum_j\lambda_j\ell_c(a_j)\ge0.
\tag{7}
\]

This relates several evaluations in **one model**. It is not transport of a
chosen witness between models. When every coefficient vector satisfying the
encoded inequalities is a legal native model, separator (6) is an actual native
countermodel. A source equality `c·u=0` is encoded by including both observation
columns `u` and `−u`, asserting `c·u≥0` and `c·(−u)≥0`.

### 3.2 A compatible native witness

Enumerate a finite set `W` of complete candidate native choices. Do not filter
out incompatible choices. Let `v_i(w)∈{0,1}` report violation of the `i`th
required label, incidence or identity condition. Form

\[
a_w=(1,v_1(w),\ldots,v_s(w))^T,
\qquad b=(1,0,\ldots,0)^T.
\tag{8}
\]

Then (1) holds exactly when a complete compatible choice exists. The first row
gives `Σ_w λ_w=1`, so some coefficient is positive. Each remaining row is a
nonnegative sum equal to zero. Therefore every positively supported candidate
satisfies **all** requirements. Conversely, a valid candidate supplies its
unit-vector certificate.

Thus one core operation has two native consequences: it selects a whole
compatible witness in (8), and proves a universal linear judgment in (7).
Neither interpretation supplies a successful support in advance.

### 3.3 The derived graphical vocabulary and reader

A certificate panel has nodes for the selected native contributions and the
native target, arrows labelled by the derived coefficients, and explicit
incidence/identity marks required by the selected native choices. Its asserted
relation is the checked identity (1), not spatial closeness on the page.

For a fresh instance the reader:

1. Instantiates the native parameters and evaluates the derived guards.
2. Selects a feasible panel, removes its zero contributions, and preserves every
   required identity.
3. Uses (8) to recover a complete native choice, or uses (7) to evaluate the
   weighted sum and establish the universal judgment.
4. Returns native edge records or an exact native evaluation/sign statement.

The automatic layouts only place the selected evidence on the page. Selection,
weights, compatibility, zero cases and the reading inference have already been
computed by the common construction.

## 4. Implemented common construction

`cone.py` receives a constant rational matrix `A`, a polynomial target `b(t)`,
parameter names, and the raw nonnegative domain polynomials. It contains no
network labels, native path constructors, or native function evaluation routine.
Its generic polynomial cube identity is a common algebraic step, specified
below; no function-specific interpolation rule is supplied by an adapter.

It performs these common operations:

- If a target row is identically zero and every entry of that matrix row is
  nonnegative, it excludes every column with a positive entry in that row.
  This is a derived face restriction: a nonnegative sum can equal zero only
  when every supported summand is zero.
- It records equal columns as observational alternatives. It retains their
  original native indices; it does not assert equality of their native meanings.
- It computes rank and enumerates bases of the remaining column span. Every
  independent feasible support extends to such a basis, with zero coefficients
  on the added columns, so this gives the same pointwise coverage as §2.
- It derives polynomial coefficients and residual equations by exact rational
  elimination. A nonzero residual is retained as a guard, never silently ignored.
- It factors candidate coefficients and checks nonnegative-product identities
  against the supplied domain inequalities. It verifies the polynomial identities
  exactly, not at selected numerical samples.
- When no single basis proves global coverage, it can combine independently
  derived corner certificates for a target polynomial of coordinate degrees at
  most one. It checks the combined polynomial identity and a sum of
  nonnegative-product certificates, as proved below.
- At a fresh rational point it checks every feasible basis and selects the one
  with minimum positive support, with a deterministic tie-break.
- Its checker recomputes the face restrictions, matrix identities, residuals
  and product certificates. A separate exact separator routine can return (6).

The common code's use of domain generators such as `t_i` and `1−t_i` comes from
the input box inequalities. No product choosing one factor for each coordinate
is supplied by the affine adapter.

The combination step is a statement about the raw polynomial target map,
independent of its native interpretation. Suppose each entry of `b(t)` has
degree at most one in each parameter. For every `ε∈{0,1}^d`, first derive a
nonnegative solution `λ^ε` to `Aλ^ε=b(ε)` using the complete basis atlas. Set

\[
\Lambda_j(t)=
\sum_{\epsilon\in\{0,1\}^d}
\left(\prod_{\epsilon_i=1}t_i
\prod_{\epsilon_i=0}(1-t_i)\right)\lambda^\epsilon_j.
\tag{4a}
\]

Every scalar polynomial of coordinate degrees at most one equals its
corresponding corner combination: check a monomial `∏_{i∈S}t_i` by summing over
the corner bits outside `S`, obtaining the factors `t_i+(1−t_i)=1`.
Applying this coefficientwise gives `AΛ(t)=b(t)`. The implementation also
checks that identity directly. It accepts the signs only when each summand
has a checked product proof from the supplied domain generators. Thus the
certificate is sound on the supplied domain, including any additional
restrictions; it does not assume without checking that the domain is a cube.
Failure to find solutions at all cube corners is merely failure of this
sufficient global-certification step when the actual domain is smaller.

This step proves global coverage for the additive two-coordinate example,
whose minimum supports vary with the parameter and whose individual basis
coefficients are not uniformly nonnegative. The combined certificate may use
more positive columns than necessary. The reader still selects a minimum
positive support from the original atlas at its point.

The implemented uniform sign-certificate search is sufficient for the full
multiaffine and concave-quadratic classes proved below. On arbitrary additional
input it may return a guarded atlas without a global coverage certificate.
That status means **coverage not established by this implementation**, not
mathematical falsity. Pointwise atlas evaluation remains exact when the atlas
enumeration is complete. Resource limits and unsupported syntax are separate
from a checked countermodel.

All arithmetic in executable examples is rational. The polynomial certificates
are identities over the reals and prove the stated real-domain claims. Exact
numerical readback or zero/strict-sign classification for arbitrary externally
encoded real numbers requires a presentation supporting those operations;
the executable reader accepts exact rational instances. Nonnegativity itself
can be read from the symbolic certificate without deciding which weights vanish.

## 5. Network application

### 5.1 Native class and translation

The source is a finite positive labelled-edge premise with named vertices and
edge records. The conclusion is a nonempty finite conjunction of fixed,
nonempty finite word walks, with named endpoint positions and named edge
positions. Repeated names
require equal native assignments. Walk lengths, numbers of edges, and numbers
of overlapping walks are unbounded across inputs. This is a decidable syntactic
class; it does not restrict membership by whether synthesis succeeds.

Recipient graphs are arbitrary finite labelled directed graphs. Edge IDs name
actual records; parallel records can be distinguished. Relational graphs are
the special case with one record per source-label-target triple. Only public
vertex names are fixed between premise and conclusion.

If the premise has `E` edge records and the conclusion has `r` edge positions,
the adapter generates all `E^r` edge tuples. Each tuple supplies one whole
candidate assignment to the walk positions. It computes only primitive tests:

- exact edge-label equality;
- source/target incidence of consecutive edges;
- required public endpoints;
- agreement of repeated vertex names;
- equality of repeated edge-position names.

These raw test columns, including every failing tuple, form (8). The adapter
does not select the successful tuple or infer the common intermediate vertex.
The common solver excludes incompatible columns, chooses the support, and
supplies the certificate that permits native extraction.

### 5.2 Coverage and completeness

Make the canonical premise graph with one vertex per premise variable and one
edge record per premise edge. This is a mechanical free-model construction from
the native syntax; no conclusion-specific representative choice is required.
Every supplied premise match maps this graph to its recipient while preserving
labels, incidence and recorded identities.

If the common solver selects a tuple in the canonical graph, map each of its
edge IDs through the supplied premise map. All required equalities survive,
including equal edge IDs. Distinct vertices and records may become identified.

Conversely, the canonical premise graph is itself a legal finite recipient.
Any conclusion match there assigns its finitely many edge positions to premise
edge records, so it is one of the generated tuples. If no tuple works, this
graph is a genuine countermodel. Thus the application is complete on the native
class, not merely a search for a preferred proof template.

The free-model fact justifies coverage; it does not supply the conclusion
witness or the decisive agreements. Those remain the common solver's output.
The construction enumerates candidate assignments, not all graph instances.

### 5.3 Required shared-edge probe

The premise records are

\[
e_a:x\xrightarrow a u,\qquad
e_b:x\xrightarrow b u,\qquad
e_d:u\xrightarrow d y.
\]

The conclusion asks for an `ad` walk and a `bd` walk from `x` to `y` whose last
edge positions are equal. Its four positions generate `3^4=81` raw tuples.
The solver selects

\[
(e_a,e_d,e_b,e_d).
\]

The native reader returns `[m(e_a),m(e_d)]` and `[m(e_b),m(e_d)]`. The same
actual last-edge ID is used twice. The figure draws that edge once with both
walk memberships marked. The common endpoint of the two incoming premise
records and the source of the *one* outgoing premise record license the reading.

Now change the source to four distinct vertices `x,u,v,y` and records

\[
x\xrightarrow a u\xrightarrow d y,
\qquad x\xrightarrow b v\xrightarrow d y.
\]

There are `4^4=256` raw tuples. Both walks exist, but no tuple satisfies the
shared-edge condition. For a two-edge `ad`/`bd` witness using a common last edge,
that edge's source would have to equal both `u` and `v`. This particular graph
has no additional edges and `u≠v`, so it is a countermodel.

Dropping only the shared-edge requirement changes the claim and admits
`(e_a,d_u,e_b,d_v)`. The same core discovers that support. A diagram which drew
these two records as one edge would make a false native inference. Extra edges
in some other recipient might satisfy the stronger conclusion; the countermodel
refutes the universal claim, not every individual recipient.

### 5.4 What is supplied and what is discovered

The native semantics supplies the meanings of labels, incidence, repeated names,
and record identity. A human choosing that semantics is declaring the source,
not supplying a proof. The translation computes all primitive violation entries.
The common construction discovers which whole candidate is jointly valid, which
native records it needs, and which changes destroy its validity. The reader's
record lookup is the inverse of a source interpretation, not a hidden witness
search.

### 5.5 Growing class and fresh native records

The generator is not restricted to the three-edge probe. A saved independently
specified source has two incoming records labelled `a,b` and a two-edge suffix
labelled `d,e`. Its two requested walks have six edge positions. The translation
passes all `4^6=4096` tuples and 17 rows to the same core, including 65,536
primitive violation-test entries. The selected tuple is
`[in0,tail0,tail1,in1,tail0,tail1]`, column 731 in the saved enumeration.

After the source and certificate are fixed, a recipient uses different native
vertex and edge IDs and supplies an additional irrelevant edge. The reader
returns the actual walks

- `[record_in0_41, record_tail0_41, record_tail1_41]`;
- `[record_in1_41, record_tail0_41, record_tail1_41]`.

These are six output references to four distinct native edge records. The
recipient inventory has five edge records; all five indexed records and the
four premise-record validations are charged. No recipient adjacency query is
needed after the premise map is supplied. A second readback identifies every
source vertex with one native vertex and maps each label to a native loop;
the same required edge identities still hold.

The delivered growth cases use one, two or three incoming routes and suffix
lengths one, two or three. The proof in §5.2 covers every finite size in the
stated class. The finite cases test the implementation, not the theorem's
quantification.

## 6. Separately affine application

### 6.1 Native description and normalization

An exact polynomial source gives a list of allowed exponents. For the multiaffine
class these are

\[
\alpha\in\{0,1\}^d,\qquad
f_c(x)=\sum_\alpha c_\alpha x^\alpha,
\tag{9}
\]

with arbitrary real coefficients. Degree at most one in each coordinate is a
native formation restriction; it is not a supplied interpolation invariant.

For an abstract function satisfying separate affinity, the reduction to (9)
requires a source lemma. On a normalized nondegenerate product of intervals,
write

\[
f(t_1,t')=g_0(t')+t_1g_1(t'),
\quad
g_0(t')=f(0,t'),\quad g_1(t')=f(1,t')-f(0,t').
\]

Both `g_0,g_1` are separately affine in the remaining coordinates. Induction
gives a polynomial with coordinate degrees at most one. Degenerate coordinates
are constant on the source domain and can be fixed before the induction.

This lemma identifies the native function space. It does not supply positive
weights or derive a bound from corner values; its coefficient differences can
have either sign. The source's separate-affinity law or a proof of membership
must be given. Finite samples cannot establish that law for an unrestricted
black-box function.

### 6.2 Raw equations passed to the common construction

The input claim supplies a box `a_i≤x_i≤b_i` and nonnegative evaluations at all
its corners. The corners are mathematical information in the premise. The
adapter does not declare them sufficient.

Put `φ(x)=(x^α)_α`. For each syntactically listed corner `p_ε`, form the raw
evaluation column

\[
a_\epsilon=\phi(p_\epsilon),
\]

and use target

\[
b(t)=\phi(q(t)),\qquad
q_i(t)=a_i+t_i(b_i-a_i),\qquad 0\le t_i\le1.
\tag{10}
\]

The observations mean `c·a_ε=f_c(p_ε)≥0`. No coefficient vector for a convex
combination is provided. The core solves

\[
A\lambda(t)=b(t)
\tag{11}
\]

and checks signs from the supplied domain generators `t_i` and `1−t_i`.

### 6.3 What elimination derives

On the unit cube the evaluation matrix is

\[
A_{S,\epsilon}=\prod_{i\in S}\epsilon_i
=\mathbf1[S\subseteq\operatorname{supp}(\epsilon)].
\]

Ordering subsets by inclusion makes it triangular with diagonal entries one,
so (11) has a unique solution. Expanding and matching coefficients gives

\[
\lambda_\epsilon(t)=
\prod_{\epsilon_i=1}t_i\,
\prod_{\epsilon_i=0}(1-t_i).
\tag{12}
\]

The adapter never writes (12). The generic elimination produces its polynomial,
and generic factor certificates establish its nonnegativity. The resulting
identity is

\[
f(q(t))=\sum_\epsilon\lambda_\epsilon(t)f(p_\epsilon).
\tag{13}
\]

For completeness, the coefficient of each `c_S` on the right is

\[
\sum_{\epsilon:S\subseteq\operatorname{supp}(\epsilon)}
\prod_{\epsilon_i=1}t_i\prod_{\epsilon_i=0}(1-t_i)
=\prod_{i\in S}t_i\prod_{i\notin S}(t_i+(1-t_i))
=\prod_{i\in S}t_i.
\]

Thus (13) is an exact source-law consequence, not a conclusion inferred from
checking a finite sample of target values. Every coefficient is nonnegative,
and the constant-monomial row gives `Σ λ_ε=1`. The visible weighted relation
therefore explains why a negative interior value is impossible.

For general nondegenerate boxes, the affine change (10) gives the same formula
in normalized parameters. The proof covers all real coefficients satisfying
the corner hypotheses and every real point of the box.

### 6.4 Boundaries, vanished arrows and coincident evaluations

The computed factors derive the active support:

\[
t_i=0\Rightarrow\epsilon_i=0,
\qquad t_i=1\Rightarrow\epsilon_i=1.
\tag{14}
\]

When exactly `k` noncollapsed coordinates are strictly interior, exactly `2^k`
native corner evaluations have positive coefficients. The face partition is
therefore a result of (11), not a list provided to the translator.

If `a_i=b_i`, the two syntactic corner positions have the same native coordinate.
The evaluation columns coincide and the rank drops. The same independent-basis
construction selects sufficient alternatives. For reading, choose `t_i=0` in
that coordinate; there is no division by zero. The native reader groups equal
coordinate tuples before fetching values. It does not infer point identity
merely from equality of column vectors.

With nonnegative corner values, (13) also gives

\[
f(q)>0\iff\exists\epsilon:
\lambda_\epsilon(q)>0\text{ and }f(p_\epsilon)>0,
\tag{15}
\]

and `f(q)=0` exactly when every positively weighted evaluation is zero. The
changed claim of strict positivity therefore requires support information that
the nonnegative conclusion did not need numerically. A positive corner with a
zero coefficient contributes nothing. For example, `f(t)=t` has a positive
corner but is zero at `t=0`.

### 6.5 Exact support necessity

For the nondegenerate multiaffine space, corner evaluation is invertible, so the
coefficients in (13) are unique. If a corner with positive coefficient is omitted
from an exact evaluation identity, assign it value `−1` and assign all remaining
corners value zero. The unique multiaffine interpolant then has negative target
value. Thus that observation cannot be omitted from an exact reading based on
independent corner data. The same argument shows necessity of each individual
nonnegative-corner premise when no replacement aggregate hypothesis is retained.

This is not a claim that a reader must numerically inspect every corner merely
to infer a sign. A trusted premise saying all corner values are nonnegative,
together with (13), permits the sign inference without fetching magnitudes.
Exact numerical readback requires the active values or an equivalent summary.

### 6.6 Unfamiliar native readback

Use

\[
B=[2,6]\times[-1,2]\times\{5\},\qquad
f(x,y,z)=\frac{xy+7x+2y-10}{6}.
\]

There are eight syntactic corner choices and four distinct native points. At
the fresh point `(3,1,5)`, the normalized active coordinates are `1/4,2/3`.
The common solver derives the following contributions:

| Native corner | Native value | Derived coefficient |
|---|---:|---:|
| `(2,−1,5)` | `0` | `1/4` |
| `(6,−1,5)` | `4` | `1/12` |
| `(2,2,5)` | `2` | `1/2` |
| `(6,2,5)` | `8` | `1/6` |

The reader obtains

\[
f(3,1,5)
=\tfrac14\,0+\tfrac1{12}\,4+\tfrac12\,2+\tfrac16\,8
=\tfrac83\ge0.
\]

The third coordinate has collapsed. No duplicate native evaluation or undefined
normalization is needed. The code checks both this weighted result and direct
evaluation of the native polynomial.

## 7. The same consequential design decision in both subjects

The common calculation must preserve joint constraints, not only individually
correct observations.

In the changed network, omitting the shared-edge row admits
`(e_a,d_u,e_b,d_v)`. All local walks work, but the two final records differ.

For the two-dimensional multiaffine space, the native feature rows are

\[
1,\quad x,\quad y,\quad xy.
\]

At the center, omitting `xy` permits weights `1/2` on the two diagonal corners,
or weights `1/2` on the two antidiagonal corners. Both choices reproduce the
constant and the two separate coordinates. They predict the value of `xy` as
`1/2` and `0`, respectively, although the native value is `1/4`.

Retaining the source's mixed row forces all four weights to be `1/4`. This is
exactly the same certificate condition `Aλ=b` that rejects the network's
incompatible last edges. The required joint support is computed, rather than
declared aesthetically preferable.

There is a further changed-source test. For the smaller additive-affine space
`span{1,x,y}`, two opposite corners suffice at the center. Allowing the additional
native monomial `xy` makes that earlier exact-evaluation drawing inadequate and
forces four positive contributions. The corner-nonnegativity implication remains
true for the enlarged multiaffine space; the earlier reading identity fails.
This is inadequacy of one drawing, distinguished from a false mathematical claim.

## 8. Changed quadratic law and the strongest supported repair

### 8.1 Failure derived from the same equations

For univariate quadratics the raw feature vector is `(1,t,t²)`. Endpoint columns
are `(1,0,0)` and `(1,1,1)`. Their span permits the target only when

\[
t^2=t.
\]

The common elimination retains this residual guard; it does not silently use
an affine identity. On `[0,1]`, the earlier endpoint-only identity covers the
endpoints and fails in the interior.

At `t=1/2`, the nullspace direction is the native polynomial `t²−t`. The generic
separator routine normalizes its target value to `−1` and adds half the constant
function. It returns

\[
f(t)=4t^2-4t+\tfrac12
=4(t-\tfrac12)^2-\tfrac12.
\]

Its two endpoint values are `1/2`; its midpoint value is `−1/2`. This is a false
claim under the changed source, not an unsuccessful rendering.

### 8.2 No finite fixed sign-sample gallery repairs all quadratics

Let `S` be any finite nonempty subset of `[0,1]`. Choose `q∈[0,1]\S`, and put
`δ=min_{s∈S}|q−s|>0`. Then

\[
g(t)=(t-q)^2-\delta^2/2
\]

is positive at every displayed sample and negative at `q`. The empty sample set
is refuted by the constant `−1`. Thus adding any finite collection of fixed
nonnegative sample tests alone cannot establish nonnegativity for unrestricted
quadratics on the whole interval.

### 8.3 A repair the same construction derives

Add the native coefficient law `c_2≤0`. This contributes the new nonnegative
observation `−c_2`, represented by the column `(0,0,−1)`. The same solver now
derives

\[
f(t)=(1-t)f(0)+tf(1)+t(1-t)(-c_2).
\tag{16}
\]

All three coefficients are nonnegative. A new visible curvature contribution
appears. It was not inserted as a special interpolation formula in the adapter.

This repair grows with dimension. If

\[
f(x)=m(x)+\sum_i c_{2e_i}x_i^2,
\qquad c_{2e_i}\le0,
\]

where `m` is any multiaffine polynomial, add the negative pure-square coefficient
columns. Elimination derives tensor corner contributions plus

\[
\sum_i (b_i-a_i)^2t_i(1-t_i)(-c_{2e_i}).
\tag{17}
\]

These terms vanish on the corresponding boundaries and on collapsed axes.
The raw feature matrix has `2^d+d` rows and that many corner/curvature columns
before degeneracies, so the construction remains finite for every `d`.

The nonpositive-curvature restriction is exact for the endpoint-only guarantee
with arbitrary nonnegative endpoint data: admitting any `c_2>0` admits
`c_2(t²−t)`, which is zero at both endpoints and negative between them. More
generally, §2.4 identifies the exact largest target set supported by any proposed
family of nonnegative linear observations. A stronger conclusion requires a new
source fact, a different observation, a smaller parameter domain, or an argument
outside this positive-linear class.

For a *given* unrestricted quadratic one can instead compute its actual minimum.
Writing it as `at²+bt+c`, endpoints suffice when `a≤0`, when `a>0,b≥0`, or when
`a>0,b≤−2a`. In the remaining case `a>0,−2a<b<0`, the minimum is at
`−b/(2a)` and is nonnegative exactly when `4ac−b²≥0`. This uses coefficient
information and a derived critical point, rather than a fixed sample gallery.
It is a separate usable repair; no completeness claim for such nonlinear
optimization is attributed to the implemented cone core.

## 9. What the native translations contribute

| Information | Network source | Function source |
|---|---|---|
| Supplied mathematical structure | Labelled edge records, variable incidence, public names, requested walk words and repeated positions | Allowed exponent list or separate-affinity law, box endpoints, observation/sign hypotheses, requested target evaluation |
| Required native operations | Label/source/target/record equality, tuple generation, premise-map evaluation | Exact monomial substitution, rational arithmetic; function evaluation when a numerical readback is requested |
| Source theorem needed for coverage | Positive matches factor through the mechanically constructed premise graph | Separate affinity gives the stated finite polynomial space; alternatively the exponent restriction is native syntax |
| Raw common input | All candidate violation columns, including failing choices | Raw evaluation/coefficient columns and target monomials, without weights |
| Common construction decides | Feasible joint support, preserved identities, failed correlation constraints | Feasible joint support, coefficient identity/signs, vanished contributions, rank/face distinctions |
| Native recovery | Actual edge IDs and one compatible vertex assignment | Exact evaluation or sign/equality/strictness justified by the computed weighted relation |

Choosing record identity instead of merely endpoint equality is a semantic choice
in the input, as is choosing coordinatewise affinity instead of quadraticity.
No method can infer an unspecified meaning for those words from a sketch. Once
the meaning is fixed, both translations here are mechanical; they contain no
human-selected sufficient cases or successful proof formulas.

## 10. Costs, reader access and comparison

### 10.1 Preparation is charged

The general atlas can have the number of supports in (4). Exact elimination,
polynomial expansion, guard construction, and any global semialgebraic coverage
decision are preparation costs. No small universal preparation bound is claimed.

For a network with `E` premise edges, `r` requested edge positions, and `ℓ`
explicit vertex/edge equality pairs, the translation constructs `E^r` columns
and `O(r+ℓ)` primitive checks per column. Its time and uncompressed storage are
consequently bounded by `O(E^r(r+ℓ))` elementary tests/entries, plus parsing the
source, before algebraic solving. Repeated supplied equality pairs are charged;
the implementation does not assume they were deduplicated. The source graph
is not enumerated over all possible recipient instances. The common zero-face
rule then eliminates candidates with a positive violation in a zero target row.

For `d` multiaffine coordinates there are `2^d` monomials and `2^d` corner
positions. A dense raw matrix has `4^d` entries. Generic exact Gaussian
elimination can take cubic time in its rank, with polynomial coefficient and
rational bit costs also charged. The implemented symbolic method is not claimed
to beat the tensor structure of ordinary interpolation.

### 10.2 Reading and output are charged separately

The network reader checks the supplied premise records, maps the selected tuple
to native IDs, checks the shared identities, and emits `r` edge references.
Repeated use of a common edge counts repeatedly in output. It does not search
unrevealed recipient adjacency. If the input file gives a larger edge inventory,
indexing that inventory is charged.

The displayed native-access counters begin after a certificate is available.
The command-line readers first recheck that certificate, repeating the charged
translation and algebraic work; that recheck is not counted as free native
reading. An application that retains a verified certificate can reuse it. For
a general atlas, selecting minimum support evaluates every listed panel's
guards and coefficients; that parameter-dependent work is also charged.
There is no constant-size or constant-time reader claim for a general atlas.

For an exact function value at a point with `k` interior active coordinates,
the multiaffine reader needs `2^k` distinct active corner values or an equivalent
summary, computes the coefficients, and sums their contributions. It caches
coincident native evaluation points. A sign proof from a trusted universal
corner-sign premise requires the symbolic identity and coefficient signs, not
numerical queries for all those magnitudes. Strictness or a numerical equality
requires the corresponding native sign/value information.

Every reread or search used to obtain missing native data is additional work.
Polynomial coefficients in the source code can serve as another access model:
the examples independently evaluate the native polynomial to check the weighted
readback. That check is recorded as verification work, not free reader evidence.

### 10.3 Symbolic comparison

For networks, ordinary compatible witness search can select the same whole edge
tuple. For functions, successive one-coordinate interpolation gives (13), and
the coefficient law gives (16). The graphical construction ties those methods
in inference content and can have greater preparation cost. Its result is the
derived joint support and an inspectable native relation, not an asymptotic
advantage obtained by drawing a solver's answer.

The mathematical corner-interpolation property is established independently in
[Belta and Habets, Section IV](https://calinbelta.com/wp-content/uploads/2023/12/Controlling_a_Class_of_Nonlinear_Systems_on_Rectangles.pdf);
it is not claimed as a new theorem here. The shared synthesis
principle and the explicit source/readback contracts explain why it belongs in
the same construction as a compatible witness argument.

## 11. Outcome distinctions and remaining scope

| Outcome | Required evidence |
|---|---|
| Valid claim, derived drawing rule | Checked identities and signs/guards, a coverage proof, and native readback |
| False claim | A native model satisfying the stated source and premises but refuting the conclusion; both changed-source probes provide one |
| Inadequate drawing or observation set | Its identity/coverage fails while the native claim can remain true; the additive-to-bilinear test is an example |
| Search has not decided | A resource cutoff or missing global guard/sign certificate, explicitly reported without a falsehood claim |
| Outside the implemented class | The source needs semantic operations or proof forms not implemented by this core |

The result leaves open a uniform synthesis theory for arbitrary nonlinear
observations, unprovided semantic laws, unrestricted black-box functions,
unbounded native witness languages beyond the stated finite walk diagrams,
general inductive/topological arguments, and automatic discovery of a faithful
native translation for every mathematical subject. The follow-up explicitly
does not require such a universal procedure. These limits do not leave an
unproved obligation in the two stated application classes.

The original proposed universalization by witness transport is repaired precisely:
it remains the network coverage theorem, while the common conic identity supplies
the additional same-model law needed for a universal numerical judgment. The
cone obstruction and the changed-source counterexamples state exactly when this
repair is sufficient and when it is not.

## 12. Delivered derivation, verification and obligation closure

The complete runnable package uses Python 3.12.16 and SymPy 1.14.0 in the
verified environment. `README.md` gives exact commands. `python3 verify.py`
reconstructs the common input from each saved native source, checks certificates,
replays native readbacks and checks the failures. `verification.json` records
the results. The certificate checker rejects source changes, false identities,
incomplete basis atlases, invalid positivity proofs and invalid native tuples.

| Executed check | Result |
|---|---|
| Common core, nine algebraic cases | PASS, including false-identity and false-positivity corruption rejection |
| Six principal network sources | Checked valid witnesses or checked native countermodel |
| Five growing network sources | Checked witness and native readback |
| Every single-row omission in the split probe | Five rows discovered whose omission admits an invalid full reading; all five witnesses checked |
| Twelve function source/certificate pairs | Eleven global certificates and the quadratic guarded atlas, with its separate checked native counterexample |
| Multiaffine dimensions 1–4; concave-square dimensions 1–3 | Exact polynomial certificates and native values checked |
| Interior, boundary, vertex of the collapsed box | Positive supports 4, 2, 1; values `8/3`, `4/3`, `0` |
| Zero-dimensional source; fully collapsed box; nonunit concave interval | Certified native values `3`, `3`, `27` |
| Altered native network tuple and readback | Both rejected |
| Explicit network translation cutoff | `UNKNOWN`, without a falsity claim |

The figures are `network-panels.html` and `affine-panels.html`, with standalone
SVG versions and PNG previews. Their rendering scripts recheck the certificates
and the displayed native readbacks. The network renderer draws each actual
native edge record once and marks its walk memberships. The function renderer
uses the derived weights, zero coefficients, exact sums and mixed-monomial row.
Both HTML files embed their figures; the complete package provides every linked
source, certificate and readback. No empirical claim about human reading speed
or understanding is inferred from these mechanical checks.

| Request obligation | Resolution |
|---|---|
| Construct a design from source and claim | Support/guard synthesis theorem, §§2–4; raw native adapters, §§5–6 |
| Different kinds of inference under one principle | Whole compatible witness, §3.2; same-model universal judgment, §3.1 |
| Derive a consequential common design decision | Minimum joint support and correlation preservation, §§2.3 and 7 |
| Explain coverage and legal variation | Canonical-source completeness, §5.2; exact evaluation law, §§6.1–6.4 |
| Fresh instance and native recovery | Exact edge IDs, §5.5; exact `8/3` function evaluation, §6.6 |
| Growing classes and changed sources/claims | §§5.3–5.5 and 7–8, plus saved executable cases |
| Coincidence, disappearance and boundaries | Noninjective native maps, §5.5; collapsed axes and zero weights, §6.4 |
| Compare symbolic reasoning and charge access | §10 and native readback counters |
| State obstruction and supported repair | Separation theorem, §2.4; quadratic counterexample and concavity repair, §8 |
| Separate falsehood, drawing failure and undecided search | §11 and distinct executable statuses |
| State further scope left open | §11, outside the proved application classes |

No requested obligation remains pending within the stated success classes.
The broader subjects explicitly excluded in §11 are limits of the result,
rather than cases silently declared solved.

## References and relation to the supplied project links

- Saugata Basu, *Algorithms in Real Algebraic Geometry: A Survey*, §2:
  https://www.math.purdue.edu/~sbasu/raag_survey2011.pdf. This supplies the
  effective real quantifier-elimination result used in §2.3; the executable
  implements the explicit certificate fragment described in §4.
- Stephen Boyd and Lieven Vandenberghe, *Convex Optimization*, §§2.5–2.6 and 5.8:
  https://web.stanford.edu/~boyd/cvxbook/bv_cvxbook.pdf. The support and separation
  proofs needed here are also given in §2 above.
- Calin Belta and Luc C. G. J. M. Habets, *Controlling a Class of Nonlinear Systems
  on Rectangles*, IEEE TAC 51(11), 1749–1759 (2006), Section IV, DOI
  https://doi.org/10.1109/TAC.2006.884957. Author-hosted text:
  https://calinbelta.com/wp-content/uploads/2023/12/Controlling_a_Class_of_Nonlinear_Systems_on_Rectangles.pdf.
- Candidate visual-proof checking at `c43868b`:
  https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/c43868b/tools/engines/free_visual_proofs/README.md.
  That task receives a candidate construction and observation.
- Proof transfer at `c43868b`:
  https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/c43868b/tools/engines/proof_transfer/README.md.
  That task receives two interpretations and native facts/laws and derives switch
  constraints. It is not itself the source-plus-claim design problem solved here.

The executable record and inspection figures accompanying this file give the
actual matrices, certificates, selected native support, changed-source failures,
and native readbacks. The proofs above establish the all-parameter results;
finite program checks corroborate the implementation.
