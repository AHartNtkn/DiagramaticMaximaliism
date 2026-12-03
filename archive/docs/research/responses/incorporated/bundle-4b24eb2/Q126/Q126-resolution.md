# Q126 resolution — Discovering spatial measurements and their reading rules

## 1. Result and scope

**There is a constructive positive answer for rational quadratic scalar laws.** One procedure first discovers which quadratic measurements of planar coordinates satisfy a declared geometric symmetry policy. It then discovers affine point placements and an additive reader that establish the source judgment for every admissible input. Neither the measurement formula, a source-specific scene constructor, a collinearity template, an area-comparison template, nor a subject-to-engine table is an input to discovery.

The common procedure actually recovers these methods:

| Source scalar law; requested judgment is zero | Synthesized point placements, with a local origin for each measurement | Recovered reading rule |
| --- | --- | --- |
| $xy-z$ | $U=(x,1),\ V=(z,y)$ | The origin, $U$, and $V$ are collinear. |
| $x^2+y^2+z^2-1$ | $U_0=(x,1),\ V_0=(1,x)$; $U_1=(y,z),\ V_1=(-z,y)$ | The two signed double areas sum to zero. Equivalently, reverse the first triangle and compare its area with the second. |
| $x^2+y^2-z^2-1$ | $U=(1+x,y+z),\ V=(-y+z,-1+x)$ | The origin, $U$, and $V$ are collinear. |

The second method has a proved nontransfer property: **no finite Boolean reader of coordinate order, point equality, orientation, and segment intersection can recognize the sphere judgment after any fixed affine planar placement**, even with arbitrarily many points. The proof is in §8. Thus the difference is not merely a different number of marks.

The structural scope is unbounded: source dimension, expression length, coefficient size, quadratic rank, and instance length have no fixed bound. For the family

\[
F_d(x)=x_1^2+\cdots+x_d^2-1,
\]

the exact minimum number of three-point additive measurements is

\[
\boxed{\lceil d/2\rceil}.
\]

This is proved for every $d\ge1$, not inferred from the three displayed runs.

The result does **not** derive a unique spatial language from bare semantics. The geometry's symmetry policy and the restrictions on loading and inspection are explicit inputs to the research contract. The compiler is complete for exact scalar-identity explanations in its stated grammar; it is not an optimizer over every explanation of an equivalent truth set. Sections 11 and 13 give precise limits, including a counterexample within quadratic equations and an impossibility theorem for unrestricted effective sources.

All implementation files, exact inputs, certificates, scenes, results, and figures accompany this document. The main command is:

```bash
python replay.py --out output
```

The mathematical replay uses only Python's standard library. The figures use Matplotlib and are already included.

![Two recovered methods, each on true and false inputs](figures/discovery.png)

## 2. What the source language supplies

### 2.1 Syntax and denotation

A source supplies a list of $d$ coordinate names and one expression. Its constructors are exact rational literals, coordinate projections, addition, subtraction, negation, and multiplication. Constants are integer-or-fraction strings, such as `"-7"` or `"2/3"`; floating-point values and decimal strings are outside the file grammar. Coordinate indices must be in range. Every subexpression has syntactic degree at most two, where constants have degree zero, projections degree one, addition takes the maximum, and multiplication adds degrees.

For example, the complete first input is:

```json
{
  "name": "multiplication",
  "variables": ["x", "y", "z"],
  "expr": ["sub", ["mul", ["var", 0], ["var", 1]], ["var", 2]]
}
```

The name is an ignored label. The expression denotes the scalar polynomial

\[
f:\mathbb R^d\longrightarrow\mathbb R
\]

given by the usual ordered-field arithmetic. The promised judgment is

\[
J_f(a)\quad\Longleftrightarrow\quad f(a)=0.
\]

The subject supplies the scalar map as well as its zero judgment. This matters: the output exposes a decomposition of that scalar map. A complete answer must not silently identify all different scalar maps having the same zero set; §11.3 shows exactly where that distinction affects this compiler.

A fresh instance is an arbitrary finite indexed table

\[
A=(a_0,\ldots,a_{n-1}),\qquad a_i\in\mathbb Q^d.
\]

A query is an index $i<n$, asking $J_f(a_i)$. Soundness is proved over all real tuples; executable files use rationals for exact storage and arithmetic. Arbitrarily long tables give reuse, while unbounded $d$ and quadratic rank give the unbounded structural parameter. No composition across different rows is inferred or promised.

An instance also supplies a rational viewport bound $R>0$, with $|a_{ij}|\le R$. Loading checks it. This bound controls fixed spacing, not the source judgment. The replay uses $R=2$. The mathematical identity is independent of $R$.

### 2.2 What is deliberately absent

The source has no geometric vocabulary, no target-medium field, no reader expression, no diagram constructor, no theorem name, and no solver-selection annotation. In particular, the source files do not request triangles, incidence, area, or a sphere drawing. The sphere's familiar name is unnecessary; renaming it to `multiplication` leaves the generated program unchanged.

The source builds in field arithmetic and a degree restriction. It does not supply continuity of arbitrary trajectories, physical interpretation of a crossing, region coverage, or additive measure laws for a pictured union. Those require additional semantic information and are not inferred from coordinate values.

## 3. Common geometry, reading, and rendering contract

### 3.1 Low-level data and operations

The substrate supplies labeled planar point records, exact coordinates, subtraction of coordinates, rational scalar arithmetic, and straight strokes joining identified records. Two records can have equal coordinates without being the same record. A displayed triangle is ultimately a cyclic list of three point references; its area semantics is derived below, rather than included as a scene-construction primitive.

Each basic measurement has a source-independent anchor. Design selects two displacement vectors $U,V$ and loads the three points $O,O+U,O+V$. Before fixed panel translation, the anchor is $O=(0,0)$. Each scalar coordinate of a displacement vector is selected from

\[
\mathcal L_{d,B}
=\left\{\sum_{j=0}^{d}c_j u_j:
u_0=1, u_j=x_j,
c_j\in\mathbb Z, |c_j|\le B,
\#\{j:c_j\ne0\}\le2\right\},
\tag{1}
\]

The palette bounds apply to the displacements, not to absolute coordinates after panel translation; an independently variable source-dependent anchor is not part of this search grammar. The coefficient budget $B\ge1$ is a common design setting. All reported discovery runs use $B=1$. Every coordinate is affine; loading cannot multiply two instance coordinates, evaluate the source polynomial, inspect its truth value, or branch on that value.

The basic measurement footprint is at most three identified points. This is a supplied arity bound on raw coordinate inspection; no source-to-coordinate assignment or interpretation of those points is supplied. Subtracting the first point's coordinates from the other two removes translation. Before any particular source is considered, discovery searches **all scalar polynomials of total degree at most two in these relative coordinates**.

The following symmetry policy is supplied uniformly:

\[
H_s(x,y)=(x+sy,y),\qquad
V_t(x,y)=(x,y+tx).
\tag{2}
\]

A measurement must be unchanged when either transformation is applied to all of its relative vectors, for every real (s,t). It must be zero when all relative vectors are zero. No formula for the measurement is supplied.

This policy is substantive. It chooses shear-invariant scalar measurements and excludes Euclidean length as a basic measurement. The procedure discovers what follows from the policy; it does not discover why a designer should want that policy. Changing the policy is a different synthesis contract.

### 3.2 Reader grammar

After measurement discovery, a reader may evaluate finitely many copies of a discovered basic measurement, add their values, and test the sum against zero. The number of copies, their point-coordinate expressions, and the sum's operand list are synthesized. The implementation stores the derived measurement polynomial and the generated reader expression in the scene; the reader executes those data. It does not substitute a separately supplied area-reading routine.

The one-measurement zero test can subsequently be read as collinearity. Two measurements summing to zero can be read as equality after reversing the orientation of one triangle. These are consequences of the derived formula, not source-to-rule entries in a dispatcher.

The optimization objective is the number of basic three-point measurements in an exact additive identity. Every measurement costs coordinate access and arithmetic. Calling a larger polynomial expression one measurement does not make its coordinate access or multiplication free.

### 3.3 Rendering and independent inspection

The exact scene is the indexed coordinate data, plus point and stroke identifiers. Raster figures illustrate it. A reader can inspect the exact vertex coordinates and execute the derived arithmetic. Exact zero tests are not inferred from pixels.

For each fixed schema and supplied $R$, loading uses fixed translations to place each three-point list in a separate panel. The translation spacing is computed from the schema's coordinate coefficients and $R$; it is independent of row values. It therefore supplies no nonlinear side channel. Identifiers remain available when points coincide.

A geometry-only renderer that rounds coordinates need not preserve exact judgments. For example, rounding vertices to the nearest 1/100 makes the multiplication scenes for $(1/2,1/2,1/4)$ and $(1/2,1/2,251/1000)$ identical, although only the first satisfies the law. A renderer that computes and prints a verdict adds a separate information channel. This result uses exact coordinate inspection and charges it; no perceptual-accuracy or instantaneous whole-diagram-reading assumption is used.

## 4. Discovery of the spatial measurement

Write $k$ relative vectors as $(x_i,y_i)$. Every polynomial of total degree at most two has the form

\[
P=c+a^Tx+b^Ty+x^TAx+x^TCy+y^TDy,
\]

where (A,D) can be taken symmetric.

**Theorem 1 — Discovered measurement space.** The polynomials satisfying (2) and $P(0)=0$ are exactly

\[
P=\sum_{i<j}\lambda_{ij}(x_i y_j-y_i x_j).
\tag{3}
\]

**Proof.** Substitute $x+sy$ for $x$. The coefficient of $s^2$ is $y^TAy$, so $A=0$. In the coefficient of $s$, the degree-one part gives $a=0$, and the degree-two part gives $y^TCy=0$, so $C$ is skew-symmetric. Substitute $y+tx$ for $y$. Its quadratic coefficient gives $D=0$, and its linear degree-one part gives $b=0$. Finally $P(0)=0$ gives $c=0$. A skew-symmetric matrix gives exactly (3), and direct substitution verifies both shear identities. □

For one relative vector there is no nonzero measurement. For two there is a one-dimensional space; normalizing its first nonzero coefficient to one gives

\[
\omega(U,V)=U_xV_y-U_yV_x.
\tag{4}
\]

With anchor $O$, the discovered rule is $\omega(U-O,V-O)$. This is the signed double area of the oriented triangle $O,U,V$. In particular, it is zero exactly when the three points are collinear, including coincident-point cases. This last interpretation can be checked directly: if $U-O\ne0$, one of its coordinates is nonzero, and (4) vanishes exactly when $V-O$ is a scalar multiple; if $U=O$, the determinant and the triangle's area are both zero.

`invariants.py` implements the discovery itself: it enumerates every monomial of degree at most two, substitutes both symbolic shears, obtains linear equations in the unknown coefficients, and computes their rational nullspace. Its discovery code has no determinant formula or area template.

The executed dimensions are:

| Relative vectors | Candidate monomials | Constraint rank | Discovered dimension |
| ---: | ---: | ---: | ---: |
| 0 | 1 | 1 | 0 |
| 1 | 6 | 6 | 0 |
| 2 | 15 | 14 | 1 |
| 3 | 28 | 25 | 3 |
| 4 | 45 | 39 | 6 |
| 5 | 66 | 56 | 10 |

The calculation for larger $k$ also matters conceptually: arbitrary higher-arity measurements satisfying the same quadratic policy are combinations of the same pairwise terms. The elementary formula is derived from a uniform invariant-space calculation, not selected because a source mentioned multiplication or squares.

## 5. Uniform synthesis and its coverage theorem

### 5.1 The single procedure

1. Discover (4) by the coefficient calculation above.
2. Expand the source expression exactly. Clear denominators, divide by the gcd of integer coefficients, and fix the sign by the first nonzero coefficient in a fixed monomial order. Obtain a primitive integer polynomial $F$ and a nonzero rational $\rho$: $f=\rho F$. For the zero polynomial use $F=0,\rho=1$.
3. Generate every scalar affine form in (1). Generate every ordered pair of planar vectors (U,V) with coordinates from that set.
4. Substitute those forms into the **discovered** polynomial. Quotient candidate placements by the resulting source polynomial, retaining an explicit placement for each nonzero result.
5. Search sums of one candidate result, then two, then three, and so on, until the sum is exactly $F$. Repetition is permitted. Search is over formal polynomials, before any instance exists.
6. Emit the affine placement program, the discovered measurement polynomial, the sum-and-zero-test reader, and the certificate

\[
f(x)=\rho\sum_{j=1}^{m}\omega(U_j(x),V_j(x)).
\tag{5}
\]

There is no branch on a source name or on a recognized subject family. The optimization of product enumeration is also generic: the derived polynomial has two monomials using disjoint scalar-coordinate slots, so one may quotient each product's factor assignments independently without losing any polynomial effect.

For $d=3,B=1$, this is a finite search over 33 affine scalar forms and $33^4=1{,}185{,}921$ raw assignments to four scalar coordinates. Quotienting products reduces the executed combination loop to 74,529 pairs of product effects, yielding 23,674 distinct nonzero measurement polynomials. These counts are reproduced in `output/results.json`.

### 5.2 Positive theorem

**Theorem 2 — Terminating synthesis on the declared unbounded class.** For every admissible source expression and every integer budget $B\ge1$, the procedure terminates with a universally sound and complete zero-judgment reader. If

\[
F=\sum_\alpha c_\alpha x^\alpha,
\]

then it needs at most

\[
K_B(F)=\sum_{\alpha:c_\alpha\ne0}
\left\lceil\frac{|c_\alpha|}{B}\right\rceil
\tag{6}
\]

basic measurements. It finds the minimum measurement count among exact sums in the finite placement grammar (1).

**Proof of coverage.** Put $u_0=1$. Every monomial of degree at most two is $u_i u_j$, allowing $i=0$ or $j=0$. Split its integer coefficient into signed chunks $a$ with $|a|\le B$. The raw coordinate assignment

\[
U=(a u_i,0),\qquad V=(0,u_j)
\]

belongs to (1), and substitution into the discovered formula yields $a u_i u_j$. Summing all chunks gives $F$, using (6) measurements. This construction is used in the proof; it is not a source-specific constructor supplied to the search.

**Proof of termination and minimum count.** The catalogue is finite. At each count the search exhausts all multisets of that size, using nondecreasing catalogue indices to remove order duplicates. Equation (6) guarantees a solution at a finite count. All smaller counts have been exhausted before return. This proves minimum count within the stated exact-identity grammar. The implementation does not claim a secondary layout optimum, particularly after count two.

**Proof of judgment correctness.** Equation (5), together with $\rho\ne0$, gives

\[
f(a)=0\quad\Longleftrightarrow\quad
\sum_j\omega(U_j(a),V_j(a))=0
\]

for every real $a$. Fixed panel translations disappear when coordinates are made relative to each anchor. Applying the same program to any number of rows establishes the promised equivalence independently at every queried index. □

The constant and zero cases are included: a zero polynomial has an empty sum; a nonzero constant has a constant nonzero measurement sum. Those degenerate cases do not claim informative instance-dependent witnesses.

This theorem is about reusable programs. Neither instance values, table length, nor requested row index enter design search. It is not an enumeration of bounded drawings of one tuple.

## 6. Separate design, loading, and query execution

**Design** consumes the source expression and $B$. It performs invariant discovery, exact polynomial normalization, catalogue construction, and additive program search. Its output is reusable for arbitrary fresh rows and table lengths.

**Loading** consumes the certified affine program, a fresh table, and $R$. `scene.load_scene` validates arity and the coordinate bound, evaluates affine coordinates, supplies fixed panel translations, and writes vertex records. It does not evaluate the source expression, multiply two source values, evaluate the measurement polynomial, or store verdict bits.

**Reading** receives only the exact scene, its stored discovered measurement polynomial, its reader program, and a row handle. It locates that row's referenced vertices, subtracts anchors, evaluates the stored sparse polynomial, and follows the generated sum-and-zero-test expression. It does not receive the source rows or the source expression.

`check_certificate.py` is independent of the synthesizer. It interprets the source AST directly and checks the geometric identity using a separately written shoelace calculation. It also checks that the emitted measurement polynomial equals that independently evaluated geometric quantity and that the emitted reader sums all certified measurements exactly once. Thus the certificate binds the derived rule to the rule actually executed.

## 7. The decisive pair and the changed source law

### 7.1 Multiplication: incidence gives a proportionality witness

For $f_A(x,y,z)=xy-z$, the procedure emits

\[
O=(0,0),\quad U=(x,1),\quad V=(z,y).
\]

Its derived measurement is

\[
\omega(U,V)=xy-z.
\]

Consequently,

\[
xy=z\iff O,U,V\text{ are collinear}.
\]

Because $U_y=1$, $U\ne O$ on every source tuple. When the reader establishes collinearity, the recovered relation is the stronger explicit equality

\[
V=yU.
\tag{7}
\]

The scale $y=V_y/U_y$ can be independently recovered. Relation (7) can be reused to transport any linear functional: for every $\ell:\mathbb R^2\to\mathbb R$, $\ell(V)=y\ell(U)$. The line through (O,U) also gives the product construction: its intersection with horizontal level $t$ is ((xt,t)). Performing that additional intersection or reading its coordinates has an additional charged cost; it is not part of the one-sign decision rule used in the separation theorem.

The displayed true row is $(1/2,2/3,1/3)$. Changing only $z$ to $1/2$ changes the signed double area to $-1/6$. The same source law and same translated program handle both.

### 7.2 Sphere: additive measurement gives a reusable decomposition

For $f_B=x^2+y^2+z^2-1$, the emitted measurements are

\[
\begin{aligned}
a_0&=\omega((x,1),(1,x))=x^2-1,\\
a_1&=\omega((y,z),(-z,y))=y^2+z^2.
\end{aligned}
\tag{8}
\]

The recovered rule is $a_0+a_1=0$. Reverse the first triangle's orientation and translate it away from the other triangle; the same equation becomes equality of their signed areas. On the subfragment $|x|<1$, both displayed triangles have nonnegative orientation, so ordinary unsigned area equality also suffices there.

The independently recoverable intermediate witness is

\[
(1+a_0,a_1)=(x^2,y^2+z^2).
\tag{9}
\]

It does more than repeat the verdict. For example:

| Row | $a_0$ | $a_1$ | Original judgment | New judgment $x^2>1/2$ |
| --- | ---: | ---: | --- | --- |
| $(2/3,1/3,2/3)$ | $-5/9$ | $5/9$ | True | False |
| $(6/7,2/7,3/7)$ | $-13/49$ | $13/49$ | True | True |

A reader obtains the last column from $1+a_0$, without receiving the original row. A display exposing only the original Boolean verdict cannot distinguish these two cases.

The program did not build a sphere, compute a norm during loading, or receive a template for a Pythagorean diagram. It discovered an affine realization and an additive use of the measurement derived from the substrate policy.

### 7.3 Change one sign: the recovered warrant changes

Change the source to

\[
f_C=x^2+y^2-z^2-1.
\]

The same search, with the same $d=3,B=1$ catalogue, now finds one measurement:

\[
\begin{aligned}
U&=(1+x,y+z),\\
V&=(-y+z,-1+x),\\
\omega(U,V)
&=(1+x)(-1+x)-(y+z)(-y+z)\\
&=x^2+y^2-z^2-1.
\end{aligned}
\]

Thus incidence again suffices. The change is semantic, not a source-name choice.

At $(2/3,1/3,2/3)$, $f_B=0$ but $f_C=-8/9$. At $(5/7,5/7,1/7)$, $f_C=0$ but $f_B=2/49$. Both disagreements are checked exactly in the replay.

![A changed sign yields a new collinearity construction](figures/changed-law.png)

## 8. Why the incidence rule cannot be reused for the sphere

The following is stronger than a failure of the particular multiplication picture.

**Theorem 3 — Sign-only obstruction.** Let every point in a finite planar scene have coordinates affine in (x,y,z), with arbitrary real coefficients. A reader may use any finite Boolean combination of:

- coordinate comparisons;
- equalities between points;
- orientations of triples of these points;
- intersections of segments joining these points.

It cannot recognize $x^2+y^2+z^2=1$ throughout $D=(0,1)^3$. The same conclusion holds for either strict or non-strict side of the sphere.

The conclusion also applies to any terminating computation whose only input is this finite collection of signs: its answer is a Boolean function of finitely many observations. It does not apply to numeric coordinate readings followed by additional arithmetic, new nonlinear point constructions, or additional metric predicates.

### 8.1 Every permitted atom has a restricted quadratic form

Coordinate comparisons are signs of affine polynomials. Point equality is a conjunction of two such tests. Orientation is the sign of

\[
p=\ell_1\ell_4-\ell_2\ell_3,
\]

where the $\ell_i$ are affine functions of the source tuple. Exact segment intersection expands into a Boolean combination of orientations and coordinate-order tests, including endpoint, collinear, and degenerate cases. Keep those signs separate; multiplying them together and treating the resulting quartic as quadratic would be invalid.

Homogenize to degree two using $t$, so each $\ell_i$ becomes a homogeneous linear form $L_i$. Then

\[
4p^h=(L_1+L_4)^2+(L_2-L_3)^2
      -(L_1-L_4)^2-(L_2+L_3)^2.
\tag{10}
\]

Therefore $p^h$ has no positive-definite subspace of dimension more than two. Indeed, on a positive-definite subspace the map to the first two squared linear forms in (10) must be injective: a nonzero vector in its kernel would have $p^h\le0$. The same reasoning bounds negative-definite subspaces by two. Affine atoms have the stronger bound one on each side, using $4tL=(t+L)^2-(t-L)^2$.

By contrast,

\[
q^h=x^2+y^2+z^2-t^2
\]

is positive definite on the three-dimensional subspace $t=0$. A negative nonzero multiple is negative definite there. Thus **no nonzero permitted atom polynomial is proportional to** $q=x^2+y^2+z^2-1$.

### 8.2 A finite sign formula requires an atom vanishing on a sphere patch

Remove identically zero and constant atoms. At any point $s\in S=D\cap\{q=0\}$, suppose every remaining atom were nonzero. Continuity would make all their signs, hence the whole Boolean formula, constant in a small neighborhood of $s$.

The requested judgment is not constant there. Small radial perturbations stay in $D$, and

\[
q((1+\varepsilon)s)=2\varepsilon+\varepsilon^2.
\]

Consequently the sphere patch $S$ must be covered by the zero sets of the finitely many atom polynomials. At least one has nonempty relative interior in $S$: if every closed zero set had empty relative interior, successively removing them from a nonempty open sphere patch would leave a nonempty open patch after every finite step, contradicting the cover.

### 8.3 Elementary patch lemma

**Lemma.** A polynomial $p$ of degree at most two that vanishes on a nonempty open patch of $S$ is a constant multiple of $q$.

**Proof.** Write

\[
p=A(x,y)+B(x,y)z+cz^2,
\]

with $\deg A\le2$, $\deg B\le1$, and constant $c$. On $S$, $z=\sqrt{r}$, where $r=1-x^2-y^2>0$. Put $a=A+cr$. The patch equation is $a+B\sqrt r=0$, so $a^2=B^2r$ on an open planar set. Hence this is a polynomial identity: an open rectangle and the univariate polynomial identity principle, applied successively in $x$ and $y$, suffice.

If $B\ne0$, choose $y_0\in(-1,1)$ for which $B(x,y_0)$ is not the zero polynomial. The two distinct roots of $1-y_0^2-x^2$ cannot both be zeros of this nonzero affine polynomial. Choose one, $x_0\ne0$, with $B(x_0,y_0)\ne0$. The identity gives $a(x_0,y_0)=0$. Differentiating it in $x$ at that point gives

\[
0=-2x_0B(x_0,y_0)^2,
\]

a contradiction. Thus $B=0$, then $a=0$, and $p=c(z^2-r)=cq$. □

Some nonzero atom must therefore be proportional to $q$, contradicting §8.1. This proves Theorem 3.

### 8.4 Rational inputs do not evade the obstruction

The real theorem matches the stated semantic contract. It also applies if one asks correctness only on rational instances. Rational sphere points are dense on the positive patch, as follows from

\[
(u,v)\longmapsto
\left(\frac{2u}{1+u^2+v^2},
\frac{2v}{1+u^2+v^2},
\frac{1-u^2-v^2}{1+u^2+v^2}\right).
\]

Use positive rational (u,v) with $u^2+v^2<1$. At each rational sphere point, some atom must vanish; otherwise a sufficiently small rational radial perturbation gives the same signs and a different correct answer. The finite union of atom zero sets is closed, so density extends the cover to the whole patch. The preceding proof applies unchanged.

This is the required nontransfer result under common assumptions. Reusing the multiplication reader's sign-only language is inadequate. Adding more affine points, more segment intersections, or more Boolean cases cannot repair it. Reading magnitudes and adding them changes the permitted information and incurs the charged inspections in §12.

## 9. An unbounded family with an exact minimum

**Theorem 4.** For $F_d=\sum_{i=1}^d x_i^2-1$, the minimum number of additive three-point measurements is $\lceil d/2\rceil$. The lower bound allows arbitrary real affine placements; the upper bound already uses the integer palette $B=1$ with support at most two.

**Lower bound.** Equation (10) expresses each measurement as a difference of two sums of two squares of linear forms, up to a positive scale. A sum of $m$ measurements can have a positive-definite subspace of dimension at most (2m): the map to its (2m) positive squared forms must be injective on such a subspace. Homogenized $F_d$ is positive definite on the $d$-dimensional subspace where the constant coordinate is zero. Thus $d\le2m$.

**Upper bound.** Each pair $a^2+b^2$ is

\[
\omega((a,b),(-b,a)).
\]

For odd $d$, pair the first (d-1) variables and use

\[
\omega((x_d,1),(1,x_d))=x_d^2-1
\]

for the last term. For even $d$, pair the first (d-2) variables and use

\[
\omega((x_{d-1}+1,x_d),(-x_d,x_{d-1}-1))
=x_{d-1}^2+x_d^2-1
\]

for the last pair. Every coordinate is in $\mathcal L_{d,1}$, and the count is exactly $\lceil d/2\rceil$. □

The theorem supplies the unbounded distinction absent from a finite gallery. It does not assert that the minimum for every rational quadratic can be read off from signature alone, or that the exact reader found here is optimal among arbitrary human explanations.

## 10. Designer freedom and alterations that destroy the warrant

For any nonsingular planar affine map $T(p)=Ap+b$, direct expansion gives

\[
\omega(TU-TO,TV-TO)=\det(A)\,\omega(U-O,V-O).
\]

Therefore all terms may undergo the same such map without changing a zero-sum judgment. Independent translations are also harmless. More generally, independent affine redraws are valid when their determinants are all the same nonzero factor. Stroke color, panel order, labels, and unused decorative marks can change if the reader still identifies the certified vertex records and orientation.

The multiplication rule has additional freedom: collinearity survives a nonsingular projective transformation wherever all relevant images remain finite. The area-sum rule does not have this freedom.

For example, apply

\[
h(u,v)=\left(\frac{u}{1+u},\frac{v}{1+u}\right)
\]

to the unshifted vertices. On the true sphere row $(4/5,3/5,0)$, the original signed double areas are $-9/25,9/25$. Afterwards they are

\[
-1/10,\quad9/40,
\]

whose sum is $1/8\ne0$. The same projective map preserves the multiplication collinearity on $(1/2,1/2,1/4)$. Conversely, the nonlinear redraw $(u,v)\mapsto(u,v^2)$ changes that multiplication scene's determinant from zero to $-1/8$. These exact alterations are checked in the replay.

There is also an orientation condition. After reversing the first sphere triangle, unsigned area equality is valid on $|x|<1$. If that restriction is dropped, it can fail. At

\[
(x,y,z)=(5/4,9/20,3/5),
\]

the two reversed/displayed signed areas are $-9/32$ and $9/32$. Their unsigned areas agree, but the squared norm is $17/8$. The certified signed-area rule still gives the correct negative answer.

Overlapping filled polygons are never silently interpreted as a union. The reader adds the measurements of the identified oriented vertex lists. If a designer changes the interpretation to the area of their geometric union, a new proof is required. Overlap then changes the quantity being measured.

Changing the palette budget $B$, the measurement arity, the symmetry policy, or the permitted coordinate operations is also possible. It changes the search contract; one reruns discovery and verification. A visual edit that does not preserve the certified equation has no inherited warrant.

## 11. Meaning, names, encodings, and exact limitations

### 11.1 Executed invariance tests

The replay performs six additional runs through the same synthesizer:

1. Rename every coordinate in each of the three main inputs and deliberately swap misleading source names. All three geometric programs remain byte-for-byte identical.
2. Replace the sphere expression by
   $-7((x+y)^2-2xy+z^2-1)$. The program remains identical; the recorded source scale becomes $-7$.
3. Apply the invertible affine source reencoding $x=u+v,\ y=v,\ z=w$. Discovery again finds two measurements; its certificate is checked independently.
4. Permute the multiplication source's actual coordinate indices, not just its labels. Discovery still finds one measurement and produces a correct program for the permuted data.

These test coefficient meaning rather than theorem names or source strings.

### 11.2 What transports under affine reencoding

In the larger class allowing arbitrary affine coordinates, composing a placement with an invertible rational affine source change gives another valid placement. The sphere obstruction also transports: the homogenized quadratic undergoes invertible substitution, preserving the dimensions of positive- and negative-definite subspaces.

The **finite** palette (1) is not closed under every affine source change: support may exceed two or coefficients may exceed $B$. Thus unrestricted affine invariance of minimum program size is not claimed for that palette. The executed shear is one verified encoding change within it.

The sphere is symmetric in its coordinate names, but the compact two-triangle construction selects one coordinate for the complement term. No semantic fact singles out that coordinate. Search makes a deterministic tie choice; another ordering can yield a transported or equally valid construction. The theorem concerns a warranted method and a necessary distinction in reader capabilities, not a uniquely privileged drawing.

### 11.3 A precise limit even within quadratic equations

Normalization is complete for equality of scalar polynomials up to nonzero rational scale. It is not a complete canonicalization of zero sets.

For positive integers $N$, all equations

\[
x^2+Ny^2=0
\]

have the same real solution set $x=y=0$. Nevertheless, in an exact identity using palette budget $B$, one determinant contributes at most $2B^2$ to the coefficient of $y^2$. Hence the compiler's identity grammar needs at least

\[
\left\lceil\frac{N}{2B^2}\right\rceil
\]

terms, whereas $x^2+y^2$ has a one-term realization. Thus the compiler follows the supplied scalar semantics and decomposition obligation, not solely the truth set of the requested equality.

This is an established limitation, not an omitted claim of full semantic invariance. The positive theorem remains an answer to the requested scoped synthesis problem because every source in the declared language receives a reusable, exact reader, and the decisive sphere nontransfer theorem applies even to readers concerned only with the equality judgment.

## 12. Costs and comparison with a verdict display

### 12.1 Design cost

For $h=d+1$, the palette has

\[
L=1+2Bh+4B^2\binom h2
\]

forms. The raw placement search has $L^4$ assignments; each effect has $D=(d+1)(d+2)/2$ rational/integer coefficients. Product quotienting reduces duplicates but does not create an uncharged oracle. At term count $m$, the number of catalogue multisets is at most $\binom{K+m-1}{m}$, where $K$ is catalogue size. Search can be expensive; no polynomial-time synthesis claim is made. Larger source coefficients can require many terms at a fixed small $B$.

Design is paid once per source schema and palette. It is not repeated per row or query.

### 12.2 Loading, storage, locating, and inspection

Let $m$ be the returned measurement count. Let $\beta$ bound the bit length of loaded exact coordinates, including source numerator/denominator lengths, coefficient lengths, and layout offsets. Let $A(b)$ denote the charged cost of a normalized exact rational arithmetic operation on operands of at most $b$ bits.

| Phase | Charged work |
| --- | --- |
| Read and validate an instance | (nd) rational values and their arity/bound checks. |
| Prepare the loader | Scan the dense certificate coefficients once and compile sparse instructions: $O(md)$ coefficient visits per load call. |
| Evaluate placements | Four affine scalar expressions per measurement per row, each with at most two nonzero terms: $O(nm)$ arithmetic operations after that preparation. |
| Store geometry | Three labeled vertex records per measurement in the implemented separated panels: $O(nm\beta)$ coordinate bits, plus identifiers/references. Source rows and verdicts are not stored in the scene. |
| Locate one query's evidence | Array access after reading the row handle, then $m$ measurement records. On a word RAM this is constant row lookup plus $O(m)$ record accesses; identifiers themselves have logarithmic bit length. Without the index, a linear scan can inspect $n$ row labels. |
| Inspect one query | (3m) vertex records in this implementation; anchor subtraction; two scalar products and a subtraction per derived measurement, plus (m-1) additions and a zero comparison, after simplifying the derived polynomial. |
| Exact arithmetic bound | Individual measurements have $O(\beta)$-bit operands; summing $m$ rational values can produce $O(m\beta)$-bit numerators/denominators. A safe bound is $O(mA(m\beta))$ after location. |
| Render | Charge every rendered stroke/label and the rasterization work for visible pixels. Panning, zooming, and looking up exact coordinates are not free. |

The generic polynomial interpreter may perform extra multiplications by powers zero or one; they are a constant overhead per fixed basic measurement. The table gives the normalized arithmetic rule and a bound that covers the interpreter.

For the decisive pair, $m=1$ and $m=2$. Reading magnitudes for the sphere adds inspections and arithmetic. The separation proof does not model exact area comparison as a constant-time perceptual miracle.

### 12.3 The solver baseline

A fair baseline evaluates the same source polynomial exactly and displays its Boolean result. It can precompute one verdict per row, store $n$ bits plus an index, and answer an indexed original query with one bit access. Alternatively, it can retain raw rows and compute at query time. Its polynomial evaluation, original-data storage, and locating costs must be charged consistently.

The diagrams do not establish a general runtime or storage advantage over that solver. Their proved additional capability is the recoverable intermediate witness (9). A verdict-only display maps both witness rows in §7.2 to `True`; no function of that bit can answer $x^2>1/2$ correctly for both rows. The scene distinguishes them through the exact area measurement it already supports.

A solver that also prints the same intermediate values provides the same information and may be a preferable interface. Likewise, a solver retaining source data can recompute them at a charged cost. The claim is an explicit explanatory capability relative to a verdict-only display, not an intrinsic information-theoretic superiority of pictures over symbolic records.

## 13. Limits on what a source can justify

### 13.1 Exact observational criterion

Let $S$ be possible source states and $O:S\to E$ everything the permitted source interface exposes. Suppose design, loading, and reading factor through $O$. A Boolean judgment $J(s,q)$ can have an exact observation-only reader only if

\[
O(s)=O(t)\implies J(s,q)=J(t,q)
\quad\text{for every }q.
\tag{11}
\]

**Proof.** Equal exposed inputs cause the same deterministic procedure to return the same result. Opposite required answers cannot both be correct. Conversely, (11) defines a set-theoretic judgment on observation classes; computability is an additional requirement. □

For witness sets $W(s,q)$ in one fixed output type, the stronger necessary condition is

\[
\bigcap_{s:O(s)=e}W(s,q)\ne\varnothing.
\tag{12}
\]

The extractor must return one witness valid for every state compatible with the exposed input. Agreement of Boolean verdicts does not imply (12). This explains the verdict-display failure without appealing to aesthetics.

For example, endpoint values $-1,1$ alone are compatible both with $h(t)=2t-1$, which reaches zero, and with $h(t)=-1$ for $t<1/2$, $h(t)=1$ otherwise, which does not. A source exposing only those endpoints cannot warrant a meeting merely by drawing a connecting stroke. A continuity assumption changes the source semantics and can change the warranted judgment; geometry cannot manufacture that assumption.

### 13.2 Why unrestricted complete optimization cannot replace the scope

The undecidability of the halting problem gives a direct obstruction [3]. For a machine description $e$, define the **total** predicate

\[
p_e(0)=0,\qquad
p_e(n+1)=
\begin{cases}
1,&e\text{ halts within }n\text{ steps},\\
0,&\text{otherwise}.
\end{cases}
\]

Every evaluation uses only bounded simulation. A single constant Boolean display answers every input correctly exactly when $e$ never halts. A terminating compiler deciding whether this constant-output method exists—a budget allowing no instance-input probes—would therefore decide nonhalting. Such a compiler cannot be both sound and complete on an effective source language permitting these predicates.

The same reduction excludes a computable **complete** semantic normal form for arbitrary total predicates: comparing the normal form of $p_e$ with that of the zero predicate would decide nonhalting. It does not prohibit useful computable invariants, sound incomplete searches, or the complete quadratic compiler proved here.

This gives a precise endpoint: complete synthesis in a declared effective fragment, together with exact information and computability limits on extending the claim.

## 14. Reproduction, independent proof checks, and provenance

### 14.1 Files and commands

| File | Role |
| --- | --- |
| `invariants.py` | Derives measurement polynomials by exact nullspace calculation. |
| `synthesis.py` | Normalizes source arithmetic, generates raw affine placements, and searches additive identities. |
| `scene.py` | Loads fresh data using affine operations and executes the emitted measurement and reader. |
| `check_certificate.py` | Independently checks degree, geometry, universal identity, emitted sensor, and reader binding. |
| `replay.py` | Runs the decisive examples, encoding changes, fresh instances, witnesses, and invalid alterations. |
| `make_figures.py` | Produces the included PNG and SVG figures. |
| `inputs/` | The three exact source specifications. |
| `output/` | Generated certificates, exact scene data, and verification results. |

Run from this directory:

```bash
python replay.py --out output
python check_certificate.py output/multiplication.certificate.json output/sphere.certificate.json output/changed_sign.certificate.json
python invariants.py 3
```

To synthesize a new source in the same language:

```bash
python synthesis.py inputs/sphere.json --coordinate-bound 1 --output sphere-new.json
python check_certificate.py sphere-new.json
```

To regenerate the illustrations, with Matplotlib available:

```bash
python make_figures.py
```

### 14.2 Why the independent finite check proves a universal identity

For $d$ source coordinates, the checker evaluates the source and geometric sides at

\[
0,\quad e_i,\quad -e_i,\quad e_i+e_j\quad(i<j).
\tag{13}
\]

There are $(d+1)(d+2)/2$ points. Before evaluating, it independently verifies the source's degree bound and the affine coordinate grammar. The difference is therefore

\[
c+\sum_i a_i x_i+\sum_i b_i x_i^2+\sum_{i<j}d_{ij}x_ix_j.
\]

The zero point determines $c$. Both signs of each unit vector determine $a_i,b_i$. Each pair-sum determines $d_{ij}$. Agreement at (13) therefore proves the polynomial is identically zero over the reals. This is interpolation with a checked degree bound, not empirical extrapolation from samples.

The discovered sensor is separately checked against an independent shoelace calculation at the analogous 15 points in four relative coordinates. Reader metadata is checked to be a zero test of the sum of all certified measurements exactly once. Changed sensor coefficients and omitted/duplicated indices are rejected.

The identity checker does not independently certify that search found a minimum, that a candidate respects the search palette, or that normalization is canonical. Those are separate algorithmic claims proved in §5 and exposed by the search trace. The decisive global nontransfer lower bound is the mathematical proof in §8, not failure to find a candidate in a finite test.

### 14.3 Executed checks

The replay reports:

- measurement counts (1,2,1) for the main laws;
- nine universally checked source certificates, including six encoding/name variants;
- exact reader agreement on 375 supplementary grid rows;
- 25 rationally parameterized sphere points and 25 scaled non-sphere points;
- loading and indexed reading of a fresh 1,000-row instance using the same program;
- recovery of the two distinct witnesses in §7.2;
- exact changed-law and invalid-redraw counterexamples;
- rejection of coordinate, source-scale, sensor, and reader mutations;
- rejection of a cubic interpolation trap, an omitted cross term, and an omitted negative-axis condition.

The cube-grid and parameterized-row tests supplement the universal certificates; they are not the basis of universal soundness. `output/results.json` records the inputs, results, and program formulas needed to reproduce the distinction.

### 14.4 Relation to the supplied reference implementations

The supplied display-discovery implementation maps source profiles to named specialist engines [1]. The supplied proof/repair entry point dispatches according to a `kind` field [2]. Their results can be valid within those contracts; the unresolved issue here is the derivation of the spatial measurement and reader within one common source language.

This implementation does not invoke those engines. Its measurement basis is obtained from coefficient constraints, and its source-specific stage performs the same polynomial-effect matching on every input. Names appear in test orchestration and output metadata, never in discovery decisions. The finite catalogue is generated from low-level affine coordinates and a derived measurement, rather than supplied as subject-specific scene templates.

## 15. Requirement ledger

| Requested obligation | Resolution |
| --- | --- |
| One effective source language for an unbounded class | Quadratic arithmetic ASTs; unbounded dimension, coefficient size, expression length, rank, and table length (§2). |
| Explicit common geometry and built-in assumptions | Points, affine placements, exact coordinate operations, two shear symmetries, and charged inspection (§3). |
| Withhold subject constructors, target templates, and engine annotations | Neither source files nor discovery code supplies them; the scalar measurement is itself derived (§§4–5). |
| Translation for fresh instances and a reusable reading rule | Universal affine programs, generic emitted readers, and independently checked identities (§§5–7). |
| Soundness and coverage or a scoped obstruction | Terminating coverage theorem, exact certificates, and the all-affine sign-reader obstruction (§§5, 8). |
| Design/load/query separation | Different implementations and explicit input access (§6). |
| Safe and unsafe alterations | Affine/projective distinction, nonlinear redraw, orientation loss, and domain change (§10). |
| Charge construction, storage, locating, and inspection | Explicit phase and bit-cost accounting (§12). |
| Comparison with a verdict display | Exact recoverable decomposition, a two-input impossibility for verdict-only reuse, and fair symbolic simulation (§12). |
| Same procedure on two materially different methods | Multiplication incidence versus sphere area aggregation; both executed (§7). |
| Prove the other's rule inadequate or costly | No finite affine incidence/order/intersection sign reader can recognize the sphere (§8). |
| Closely related changed law | Negating the last square restores a one-measurement incidence rule (§7.3). |
| Encoding/name tests | Six additional runs and precise invariance limits (§11). |
| More than a finite gallery | Complete quadratic synthesis and exact $\lceil d/2\rceil$ family theorem (§§5, 9). |
| Limit on what the source can distinguish | Observation-class criterion, witness intersection condition, and bounded-simulation impossibility (§13). |

Every obligation is discharged within the declared contract. The stronger claims excluded in §§11–13 are explicitly false or outside that contract; they are not left as conjectures required by this resolution.

## References

1. Anthony Hart, `task_display_discovery/display_contract.py`, commit `90b430f`: [source-profile dispatch](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/90b430f/tools/engines/task_display_discovery/display_contract.py).
2. Anthony Hart, `lemmatized_proofs_repair/engine.py`, commit `90b430f`: [proof/repair entry point](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/90b430f/tools/engines/lemmatized_proofs_repair/engine.py).
3. A. M. Turing, *On Computable Numbers, with an Application to the Entscheidungsproblem* (1936), especially §8: [primary paper](https://theory.stanford.edu/~trevisan/cs172-07/turing36.pdf). The bounded-simulation reduction in §13.2 is stated and proved here.

All constructive identities, discovery counts, examples, and execution claims are backed by the accompanying runnable files. The mathematical proofs in this document supply the generalization beyond the finite executed examples.
