# Q191 resolved: deriving a geometric model for questions chosen after construction

## 1. Result and scope

The request has a constructive resolution on two independently specified classes of sources:

1. **Complete finite abelian presentations.** An integer relation matrix determines a translation quotient, its cyclic seams, its free directions, and its generator displacements. The resulting model realizes addition, inverse, equality, and every finite composition of these operations exactly. Adding the native generator word metric requires a different geometric structure: a graph with unit generator edges.
2. **One fixed function with certified Lipschitz observation access.** Observations determine an exact region of possible graph heights. Its successive polygonal refinements support later evaluation, integration, maximization, threshold tests, and repeated application of the function. The model provides exact finite-evidence bounds and proved convergence rates.

The constructions were implemented, frozen before fresh source selection, and tested by different agents acting as source designers and readers. The readers chose their questions after the corresponding geometry was frozen. Every selected question has been answered to its declared semantics, including a later request for eight function iterations to error less than `1/1000`.

The unrestricted promise—arbitrary mathematical sources, limited access, fixed finite physical resources, and terminating exact recognition of every native relation—is impossible. Sections 8 and 9 identify the conflicting requirements and construct the models available under justified changes. This result makes no claim of a canonical best geometry across all possible encodings or of a new Smith or Lipschitz extension theorem.

### What the reader receives

| Source and access | Native structure promised | Constructed geometry | Readback and limits |
|---|---|---|---|
| A matrix designating exactly an abelian presentation | Zero, addition, inverse, named generator moves, equality | Integer ticks in a quotient of Euclidean translation space | Exact group element; every finite word is supported subject to the resources needed to address and execute it |
| The same presentation, with its designated-generator word metric | The preceding operations, plus shortest generator distance | Unit-edge Cayley graph on those same ticks | Exact path length when graph search completes; explicit resource refusal otherwise |
| A stable Lipschitz function, justified bound `L`, interval observations | Point values, integrals, maxima, threshold claims | Exact lower and upper polygon boundaries | Exact possible-value ranges relative to the observations; some native truths remain undecided |
| A Lipschitz self-map of `[0,1]` | Repeated application at any later rational initial point and finite iteration count | The same polygon band, its midpoint polygon, and the diagonal | Certified native iterate enclosure; no claim that the displayed midpoint polygon equals the native function |

Inputs do not provide spatial axes, cyclic periods, seam identifications, generator arrow displacements, polygon vertices, or a renderer. Native integer coefficients in a presentation and native real inputs in a function domain remain legitimate source data. The construction supplies their spatial interpretations.

The exact result covers all finite integer matrices with a nonempty finite generator list, including rectangular, redundant, zero-rank, finite, infinite, and trivial-group presentations. The function theorem covers every function satisfying its stated access contract; the executable acquisition fixtures use a separately checked rational piecewise affine instrument. The function model compiler sees only observation intervals and the certified bound.

## 2. Exact construction from native laws

### 2.1 Source designation and applicability

Let `R` be an integer `n × m` matrix, with `n ≥ 1`. Its columns are relation vectors on named generators `e_1,...,e_n`. The source designates

\[
G=\mathbb Z^n/R\mathbb Z^m.
\]

This is a presentation **in the category of abelian groups**. Commutativity and completeness of the relation presentation are part of the designation. A separately accessed group that merely satisfies the supplied relations does not meet this condition: it might satisfy additional undisclosed relations. Checking a few commuting moves also does not establish the designation.

This scope is recognizable before choosing a geometry: the input is a finite list of integer vectors interpreted by this explicit quotient definition. Every such list is admissible. The constructor does not first search for a successful drawing in order to decide whether the source qualifies.

A native element is an equivalence class `[x]`, with `x ∈ Z^n`. Different vectors can denote the same native element. The reader may supply any finite word, or its integer exponent vector, after construction.

### 2.2 Deriving the space and its identifications

Construct the discrete subgroup

\[
\Lambda=R\mathbb Z^m\subseteq\mathbb R^n
\]

and the translation quotient

\[
X=\mathbb R^n/\Lambda.
\tag{1}
\]

Represent `[x]` by the point `x + Λ`. This map is injective because

\[
x+\Lambda=z+\Lambda
\iff x-z\in R\mathbb Z^m
\iff [x]=[z].
\tag{2}
\]

Equation (2) is the no-extra-identification warrant. In particular, the construction quotients by the **integer relation subgroup**, not its real linear span. For the relation `2a=0`, quotienting by the real span would incorrectly identify `a` with zero; quotienting by `2Z` retains its two native ticks.

To obtain usable charts, compute Smith data

\[
URV=D,\qquad
U\in GL_n(\mathbb Z),\quad V\in GL_m(\mathbb Z),
\tag{3}
\]

where `D` has positive diagonal entries `d_1,...,d_r`, each dividing the next, and all remaining entries zero. Integer inverses for `U,V` are supplied. Existence and effective computation of this normal form are established results; polynomial bit algorithms including multiplier matrices are available [1]. The shipped implementation uses SymPy 1.14.0 [2]; the polynomial worst-case bound of [1] is not asserted for that particular implementation.

The linear map `U` sends `Λ` exactly to `D Z^m`. Thus it derives a rectangular fundamental region with the seam

\[
y_i\sim y_i+d_i\quad(1\le i\le r)
\]

in each periodic direction. Directions `i>r` remain unbounded. The native points are precisely integer ticks. The reduced native geometry is

\[
M=\prod_{d_i>1}\mathbb Z/d_i\mathbb Z\;\times\;\mathbb Z^{n-r},
\tag{4}
\]

drawn as cyclic tick directions and integer lines. A period-one direction has only one native tick; deleting it loses no native distinction. It is restored as zero during readback.

Real points between integer ticks, continuous arcs, perspective crossings, and projected intersections have no additional native denotation. In a display of several coordinate panels, one token denotes one point of the product; every coordinate belongs to that same token. The panels are charts of one constructed geometry, not unrelated answers to separate questions.

### 2.3 Operations and complete readback

For the formulas and stored point addresses, retain all `n` coordinates, with every period-one coordinate fixed at zero. This full-coordinate set is canonically bijective with the displayed product (4): only the renderer omits period-one axes. Let `red_D` reduce each positive-period coordinate modulo its period and retain each free coordinate. Define

\[
E([x])=\operatorname{red}_D(Ux),
\qquad
B(y)=[U^{-1}y],
\tag{5}
\]

where `y` is this full `n`-tuple, using the residues `0,...,d_i−1` in periodic coordinates. Reading a displayed tuple first restores its omitted period-one coordinates as zero. All vector additions below are between `n`-tuples.

The geometric operations are

\[
p\oplus q=\operatorname{red}_D(p+q),
\qquad
\ominus p=\operatorname{red}_D(-p),
\qquad
T_j(p)=\operatorname{red}_D(p+Ue_j).
\tag{6}
\]

They are translation and seam traversal. On a cyclic factor they rotate by an integer number of ticks. Their source-dependent displacements are fixed at construction. No later word-problem solver or source operation is invoked.

**Theorem 1.** `E` and `B` are inverse maps on native elements. All operations in (6) read back to the corresponding native operation, and equality of all tick addresses is equivalent to native equality. These statements hold for every finite expression chosen after construction.

**Proof.** Modulo reduction respects addition and negation, so linearity of `U` gives

\[
E([x]+[z])=E([x])\oplus E([z]),
\qquad E(-[x])=\ominus E([x]).
\]

Reduction changes `Ux` by an element of `D Z^m=UR Z^m`, so applying `U^{-1}` changes `x` by a native relation vector. Hence `B(E([x]))=[x]`. Conversely, every allowed full tick vector is the image of the integer vector `U^{-1}y`, so `E(B(y))=y`. Finally,

\[
E([x])=E([z])
\iff U(x-z)\in D\mathbb Z^m
\iff x-z\in R\mathbb Z^m.
\]

Induction over the finite expression tree establishes the composition claim. The base cases are zero, input elements, and named generators; the induction steps are addition and inverse. ∎

Readback returns a group element and a chosen integer representative. It does not claim to recover the reader's original word from its endpoint.

### 2.4 Native evidence for comparisons

For an equality comparison, put `w=U(x−z)`. If all free coordinates vanish and every positive `d_i` divides `w_i`, choose `t ∈ Z^m` with `t_i=w_i/d_i` for nonzero diagonal entries and zero elsewhere. Then

\[
x-z=RVt.
\tag{7}
\]

The model therefore supplies native relation coefficients `Vt`. A reader can multiply the original relation matrix by these coefficients to check the geometric identification.

If the endpoints differ, a nonzero residue or free coordinate is a separating homomorphism. The corresponding row of `U` certifies that the native elements differ. Physical overlap of two screen pixels is never used as a positive equality test.

The standalone checker verifies matrix dimensions, integer entries, both inverse identities, (3), the Smith divisibility conditions, every compiled generator displacement, and source binding. It does not rerun the compiler's Smith algorithm.

## 3. Models, the long-relation control, and a change of native structure

### 3.1 A finite example beyond the disclosed controls

Take

\[
R=\begin{pmatrix}8&4\\4&8\end{pmatrix},\quad
U=\begin{pmatrix}0&1\\-1&2\end{pmatrix},\quad
V=\begin{pmatrix}1&-2\\0&1\end{pmatrix}.
\]

Direct multiplication gives `URV=diag(4,12)`. The constructed geometry has 48 native ticks in two periodic directions, with

\[
a\mapsto(0,-1),\qquad b\mapsto(1,2).
\]

For example, translating by `3a+2b` reaches `(2,1)`. Every other reader-chosen integer combination uses these same two translations and the same two seams. No operation table on the 48 elements is supplied or synthesized.

The package also exhibits a free plane, a cyclic direction times a free line, a cyclic group with redundant generators, and a fresh presentation selected independently after the method freeze. Coordinate orientation depends on valid multiplier choices; the invariant factors and the semantic isomorphism are certified. Algebra alone does not impose a unique drawing scale or orientation.

### 3.2 The first disclosed control

For independent reversible commuting moves, `R` has no columns. The model is the integer plane, and the two walks end at

\[
a^N\leadsto(N,0),\qquad b\leadsto(0,1).
\]

For the source with precisely the extra relation `b=Na`,

\[
R=\begin{pmatrix}-N\\1\end{pmatrix}.
\]

The map `(x,y) ↦ x+Ny` has kernel exactly `Z(−N,1)`: if `x+Ny=0`, then `(x,y)=y(−N,1)`. The reduced geometric model is consequently an integer line, with `a` translating one tick and `b` translating `N` ticks. Both reader-chosen walks reach tick `N`, and no other independent relation has been introduced.

Before deletion of the period-one direction, the quotient in (1) is a cylinder with the exact seam vector `(−N,1)`. Deleting that direction identifies no distinct native ticks.

The shortest nonzero relation vector has generator length `N+1`. If `N>2r+1`, the labeled induced radius-`r` neighborhoods agree: no vertex collision or new labeled adjacency can be witnessed by words this short. Thus fixed-radius sampling cannot establish this global seam. The complete source laws supply the missing information.

### 3.3 Adding the native word metric changes the model

Let the source additionally promise the word metric for its named generators. Geometric distance in the previously chosen circles or lines is not automatically that metric.

For the source `12a=0`, `b=5a`, the compiler's retained cyclic coordinate has 12 ticks, with

\[
a\mapsto7,\qquad b\mapsto11\pmod{12}.
\]

One `a` move has native word length one, but the shorter circle arc from 0 to 7 traverses five tick intervals. Calling that arc length the native metric would be false.

Construct instead a graph with one vertex for every native tick and one unit edge

\[
p\longleftrightarrow p+E(e_j)
\]

for each named generator at each vertex. Keep labels and endpoint incidence; preserve loops or parallel labeled edges where appropriate. Distinct drawn curves that cross do not gain a graph junction.

**Theorem 2.** Shortest graph-path length equals the designated-generator word metric for every pair of native elements.

**Proof.** A path of `k` unit generator edges gives a signed native generator word of length `k`, with the same endpoint by Theorem 1. Conversely, each such native word gives a path of length `k`. Taking the minimum over either set gives the same integer. ∎

For a finite group of order `M`, full expansion uses `M` vertices and at most `2nM` directed labeled arcs. For an infinite group, the edge rule is still finitely specified. Breadth-first exploration terminates for any selected pair when resources can grow, since the named generators generate the group. A finite budget can stop the search; that is reported as a resource limit, not as an inequality or an infinite distance.

This is a change in promised native structure, not an aesthetic replacement of one drawing by another. The source matrix and the requested metric suffice to derive the additional incidence data.

## 4. Deriving a function geometry from limited observations

### 4.1 Access contract

The source designates one stable function `f:[0,1]→R`, supplies a justified **rational upper bound** `L≥0`, and provides rational interval observations

\[
f(x_i)\in[\alpha_i,\beta_i],\qquad
|f(x)-f(y)|\le L|x-y|.
\tag{8}
\]

Both domain endpoints are observed. Native rational input points, rational thresholds, rational interval endpoints, positive rational tolerances, and finite iteration counts are selected later. The theorem concerns all real values of the fixed function, including nonrational iterates.

The analytic inequalities also hold for real `L`; the rational polygon algorithm specifically requires the supplied rational bound. An unspecified real constant is not sufficient input for the claimed exact rational construction.

The global Lipschitz bound cannot be certified from finitely many samples alone. It must follow from source laws, a separately checkable proof, or an explicitly trusted instrument contract. The supplied piecewise affine source adapter checks ordered rational knots, range, and every segment slope before exposing sample answers. This proves a global bound by partitioning any interval at the knots and summing its segmentwise bounds. The polygon compiler receives no knot list or formula.

The fixtures expose their full definitions separately for reproducibility and post-reading truth audits. This is a controlled observation interface, not a claim of cryptographic hiding. Independent readers did not read those definitions before freezing their results.

### 4.2 Constructing the complete finite-evidence band

Define

\[
\ell(x)=\max_i\{\alpha_i-L|x-x_i|\},\qquad
u(x)=\min_i\{\beta_i+L|x-x_i|\}.
\tag{9}
\]

These are derived from (8): each observation bounds every other ordinate above and below by a cone. Intersecting all cones gives

\[
\mathcal B=\{(x,y):0\le x\le1,\ \ell(x)\le y\le u(x)\}.
\tag{10}
\]

The exact-data construction is the extremal Lipschitz extension construction of McShane and Whitney; [3] gives the formulas and their extremality. The interval-data warrant needed here follows directly below.

**Theorem 3.** The intervals in (8) are compatible with an `L`-Lipschitz function if and only if

\[
\alpha_i-\beta_j\le L|x_i-x_j|\quad\text{for every ordered pair }i,j.
\tag{11}
\]

If compatible, `ℓ` and `u` are themselves compatible functions, every compatible function lies between them, and the possible values at a selected `x` are exactly `[ℓ(x),u(x)]`.

**Proof.** A compatible `g` gives

\[
\alpha_i\le g(x_i)\le g(x_j)+L|x_i-x_j|\le\beta_j+L|x_i-x_j|,
\]

proving necessity. The maximum or minimum of finitely many functions with Lipschitz bound `L` retains that bound: compare each term at two inputs, take the same extremum, then reverse the inputs. At `x_j`, the `j`th term gives `ℓ(x_j)≥α_j`; (11) gives every term at most `β_j`, so `ℓ(x_j)≤β_j`. The dual argument verifies `u`. Applying (8) between each sampled point and arbitrary `x` proves `ℓ≤g≤u`. Every convex combination `(1−t)ℓ+tu`, `0≤t≤1`, is compatible and traverses the entire ordinate interval at that fixed `x`. ∎

For a certified self-map `f:[0,1]→[0,1]`, first intersect sample intervals with `[0,1]`, then replace `ℓ` by `max(0,ℓ)` and `u` by `min(1,u)`. Reject empty intervals or inconsistent cones. The same proof gives exact feasible extrema with this extra range constraint.

Every individual point of the band is possible for some compatible function. Arbitrarily choosing one height in every vertical fibre need not produce a Lipschitz function. The model never identifies that arbitrary selection with the fixed native specimen.

### 4.3 Building the entire polygon

Sort the sample abscissae. On a gap `[x_i,x_(i+1)]`, put

\[
\begin{aligned}
A_i&=\max_{j\le i}(\alpha_j+Lx_j),&
B_i&=\max_{j>i}(\alpha_j-Lx_j),\\
C_i&=\min_{j\le i}(\beta_j-Lx_j),&
D_i&=\min_{j>i}(\beta_j+Lx_j).
\end{aligned}
\]

Then

\[
\ell(x)=\max(A_i-Lx,B_i+Lx),\qquad
u(x)=\min(C_i+Lx,D_i-Lx).
\tag{12}
\]

Range restrictions add the horizontal faces 0 and 1. Four prefix/suffix passes derive the constants. Intersect the constant number of affine faces in each gap, retain their rational intersection abscissae, and evaluate the active extrema there. This produces the full piecewise affine boundaries, including every necessary kink.

There are `O(m)` polygon vertices and `O(m)` rational arithmetic operations after sorting `m` observations. Sorting takes `O(m log m)` comparisons. These are operation counts, not constant-time claims for unbounded numerators or for physical measurements.

The general independent checker enumerates all affine intersections and tests the submitted polygon against them. For the large exact-sample refinement, a separate linear-pass checker uses a distinct certificate: adjacent sample inequalities imply that only the nearest left and right sample cones can determine a gap. Within a gap, the lower boundary is convex and the upper boundary concave. A proposed affine edge that agrees at both ends and its midpoint agrees throughout that edge; a missing genuine kink cannot pass these checks. It also verifies inclusion of consecutive polygons by scanning the union of their vertices.

## 5. Readings and compositions chosen after construction

Define the midpoint polygon and its exact uniform uncertainty radius by

\[
p(x)=\frac{\ell(x)+u(x)}2,\qquad
\varepsilon=\frac12\max_{x\in[0,1]}(u(x)-\ell(x)).
\tag{13}
\]

The maximum in (13) is attained at a polygon vertex. For the actual fixed specimen, `||p−f||∞≤ε`.

### 5.1 Exact finite-evidence readings

A later vertical cut at `x` returns precisely `[ℓ(x),u(x)]`. For any later rational `s≤t`, polygon areas and support-line heights give

\[
\int_s^t f\in\left[\int_s^t\ell,\int_s^tu\right],
\qquad
\max_{[s,t]}f\in[\max_{[s,t]}\ell,\max_{[s,t]}u].
\tag{14}
\]

These ranges are exact over all functions satisfying the exposed observations. Pointwise order proves the bounds. The two feasible functions `ℓ,u` attain both endpoints. Convex combinations attain every intermediate integral; their maxima vary continuously and monotonically between the endpoint maxima, so the maximum range has no omitted value.

The native claim `f(x)>c` is certified true if `ℓ(x)>c`, and certified false if `u(x)≤c`. Otherwise that point claim is intrinsically ambiguous, since the two feasible extrema give different answers. The corresponding test using the exact maximum range is also complete as a test of what the finite evidence forces.

This three-valued procedure is not an exact total decision procedure for the actual native predicate. It states explicitly which native truths the available evidence determines.

For linear combinations of selected values, oriented interval addition gives sound enclosures, with error at most `ε Σ|c_j|` for `Σ c_j f(t_j)`. Such enclosures can lose dependencies. Repeated identical inputs must not be treated as different native values: `f(x)−f(x)=0` is an exact identity even if separate interval subtraction yields a wider interval. No sharpness claim is made for this general interval-arithmetic procedure.

### 5.2 Consequential composition: iterate one fixed native function

For a self-map, draw the diagonal `y=x` with the midpoint polygon. Starting from a reader-chosen `x`, alternate a vertical intersection with the polygon and a horizontal move to the diagonal. This constructs `p(x),p²(x),...,p^k(x)` using one fixed graph.

**Theorem 4.** For every initial `x∈[0,1]` and every finite `k`,

\[
|p^k(x)-f^k(x)|\le\varepsilon S_k,
\qquad S_k=\sum_{j=0}^{k-1}L^j.
\tag{15}
\]

**Proof.** Let `e_k=|p^k(x)−f^k(x)|`. It starts at zero, and

\[
\begin{aligned}
e_{k+1}
&\le |p(p^k(x))-f(p^k(x))|
 +|f(p^k(x))-f(f^k(x))|\\
&\le\varepsilon+Le_k.
\end{aligned}
\]

Induction gives (15). Because both iterates remain in `[0,1]`, the implementation can also clip each error bound at one. ∎

Thus `S_k=k` for `L=1`, and `S_k=(L^k−1)/(L−1)` otherwise. If `L<1`, the bound `S_k≤1/(1−L)` permits one fixed refinement to handle every iteration count at a selected tolerance. If `L>1`, the guaranteed accuracy requirement can grow exponentially in `k`.

A second useful geometric reading propagates a vertical strip:

\[
I_0=\{x\},\qquad
I_{j+1}=\left[\min_{z\in I_j}\ell(z),\max_{z\in I_j}u(z)\right].
\tag{16}
\]

If `f^j(x)∈I_j`, then the native Lipschitz graph lies between the boundaries at that point, so `f^(j+1)(x)∈I_(j+1)`. This induction is valid for the same fixed specimen at every step. Minima and maxima are read from clipped polygon vertices. The enclosure can be sharper than (15), but it is not asserted to be the exact feasible orbit set: independent choices of heights at successive steps can lose correlations.

An inconclusive bound from (15) is therefore described as **unresolved by this enclosure**, not as proof of intrinsic ambiguity. The independent trial below exhibits the difference.

## 6. Refinement, correspondence, accuracy, and physical cost

### 6.1 What changes when new evidence is acquired

Use the full dyadic meshes

\[
x_{j,i}=i2^{-j},\qquad0\le i\le2^j.
\]

The old abscissa `i/2^j` is the identical rational point `2i/2^(j+1)`. New abscissae have odd indices. Retain every old constraint; intersect repeated measurement intervals when greater precision is available. Then

\[
\ell_{j+1}\ge\ell_j,\quad
u_{j+1}\le u_j,\quad
\mathcal B_{j+1}\subseteq\mathcal B_j.
\tag{17}
\]

The correspondence of marks is equality of native abscissae and inclusion of allowed ordinate intervals. The midpoint polygon can move in either direction; nestedness is asserted for the uncertainty band, not for the midpoint values.

Let `h` be the maximum mesh gap, and assume every observation interval has radius at most `η`. A nearest observation is at distance at most `h/2`. Its two cones imply

\[
u(x)-\ell(x)\le2\eta+Lh,
\qquad
\boxed{\|p-f\|_\infty\le\eta+Lh/2.}
\tag{18}
\]

Consequently exact reusable observations on level `j` guarantee error at most `L/2^(j+1)`. For `k` iterates and tolerance `τ>0`, select the first `j` satisfying

\[
LS_k/2^{j+1}\le\tau.
\tag{19}
\]

With adjustable observation errors, choose `η≤τ/(2S_k)` and `h≤τ/(LS_k)` when `L S_k>0`. Zero Lipschitz bound and zero iterations are handled separately by their constant or identity semantics. No local orbit point is sent to the source to obtain a decorated answer: the same complete next mesh is acquired regardless of the selected initial point.

Exact reusable observations cost `2^j+1` distinct measurements through level `j`. If every mesh must instead be remeasured to improve noisy values, levels `0,...,j` cost `2^(j+1)+j` observations, each charged at its required precision. For an instrument cost `C(x,η)`, the actual observation charge is the sum of `C` over those acquisitions; it is not replaced by the number of dots drawn.

If `h→0` and `η→0`, (18) gives uniform convergence. For every fixed `k`, (15) then converges uniformly in the initial point. Nonzero threshold margins eventually yield verdicts. Exact boundary cases can remain unresolved. A fixed measurement floor can prevent a requested accuracy even with arbitrarily many locations.

### 6.2 Exact verdicts and persistent ambiguity

A finite band forces `f≡0` exactly when both boundaries are the zero function. For `L>0`, finitely many exact zero samples on a nondegenerate interval never force this: an unsampled gap admits a nonzero tent. For `L=0`, one exact zero value is sufficient mathematically; the executable endpoint-based schema records both endpoints.

Finite data can force other exact graph portions. If two endpoint values differ by exactly `Lh`, every intermediate value is forced to the affine segment of slope `L` or `−L`, since both endpoint Lipschitz inequalities coincide. The test suite includes this exact-collapse case.

For a strict point threshold, a noncollapsed exact fibre proves ambiguity precisely when the threshold separates feasible values. For iterated-function bounds, failure of one enclosure does not establish this: one must exhibit two complete compatible functions with opposite answers, or make only the narrower statement that the chosen bound has not settled the question.

### 6.3 Choosing display scale and charging physical precision

The exact model is a discrete or rationally specified geometric model. Screen pixels are its rendering, not its mathematical equality relation. Integer or rational arithmetic determines token identities, seam transitions, polygon intersections, and all certified numerical claims. Floating-point conversion only positions the marks.

For a purely physical reading, clip the initial coordinate and every rounded intermediate coordinate to `[0,1]`. This keeps every input in the self-map domain and cannot increase its distance from the true native iterate. Let the initial point error be at most `δ`, and let one complete graph-reading and diagonal-transfer action have native error at most `ρ`. The same induction gives

\[
|\widehat x_k-f^k(x)|\le L^k\delta+(\varepsilon+\rho)S_k.
\tag{20}
\]

For example, horizontal input error `δ_x`, vertical curve-reading error `δ_y`, and diagonal-transfer error `δ_t` give the sufficient bound `ρ=Lδ_x+δ_y+δ_t`. If `σ_x,σ_y` are pixels per native unit, a calibrated half-pixel reading contributes `1/(2σ_x)` or `1/(2σ_y)` to the corresponding error budget. Choose scales or local viewports so that the desired parts of (20) fit the requested tolerance. Increasing scale can reduce reading error; it cannot reduce `ε` without new observations or stronger source laws.

In the delivered digital readers, exact rational addresses implement the readback, so mathematical arithmetic has `ρ=δ=0` for rational input. Fine bands can be narrower than a screen pixel; the certified interval is still given explicitly. Such an interval is not presented as a distinction resolved by unaided vision. Dense sample dots may be thinned at display scale, while the polygon and its computations retain all observation constraints.

For a cyclic direction of period `d`, drawing every individually distinguishable tick costs `Ω(d)` marks; specifying the seam and an individual tick needs `O(log d)` address bits. A free direction needs addresses whose length grows with the selected integer. A display with at most `B` reliably distinguishable bits has at most `2^B` distinguishable configurations, so it cannot injectively distinguish every element of an infinite group. Infinite examples are exact finite specifications with expandable finite views, not fixed finite pictures of all their elements.

### 6.4 Explicit implementation budgets

The interactive reader permits up to 1,000 iterations per request, draws a complete generator graph only through 160 vertices, and limits its breadth-first search to 10,000 discovered vertices. The Python graph function accepts an explicit vertex budget. Its failure status is separate from mathematical inequality. Group coordinates use arbitrary-length integers until actual machine resources are exhausted.

The compact function reader exposes stored stages 0–6. The extended reader exposes stages 0–15 for the independent function. These are offline files: all stored observations were acquired during construction or the recorded later acquisition. Moving the stage slider reveals evidence already stored; it does not claim a fresh instrument call. The extension's 32,704 new calls are separately recorded.

## 7. Independent source selection and questions after construction

### 7.1 Sequence and separation

The contract, compiler, and general checker were frozen by SHA-256 at `2026-12-05T15:07:31Z`. Two different agents then selected fresh sources, without selecting reader questions. Their models were built and frozen at `15:09:58Z`. Different reader agents froze the group questions at `15:10:51Z` and function questions at `15:11:03Z`, before executing their independent readers.

The group reader used compiled tick displacements, seams, and graph incidence. The function reader used only polygon coordinates and proved bounds. Their scripts do not import the compiler or source sampler. During acquisition, the source designers used the definitions and slope certificates. The independent readers did not open the source files or invoke native solvers; the original relation matrix was available in the group certificate for checking equality witnesses, while the function formula was absent from the polygon files. A separate native-truth audit used the full source definitions after the relevant readings were frozen. All chronological records and hashes are supplied under `evidence/`.

This is an independent-agent evaluation with reproducible arithmetic and action traces. It is not a human usability study or evidence of a human speed advantage.

### 7.2 Fresh exact source

The designer chose native generators `c=cedar`, `f=flint`, with relation columns

\[
R=\begin{pmatrix}8&4&16\\-8&2&-4\end{pmatrix}.
\]

The third column is the first plus twice the second. The first two columns have determinant 48. The compiler derived the geometry `C₂×C₂₄`, with

\[
c\mapsto(0,1),\qquad f\mapsto(1,-2).
\]

After this model was frozen, the reader chose

\[
W=(17c-7f)-(5c+11f)+3f,\quad
V=20c+f,\quad
T=8c+f.
\]

| Later question | Geometric result | Native evidence |
|---|---|---|
| Is `W=V`? | Both reach `(1,18)` | `W−V=R(1,−4,0)^T=(−8,−16)^T` |
| Is `W=T`? | `T` reaches `(1,6)` | The row `(1,−2)` sends the difference to `36 ≡ 12 (mod 24)` |
| What is the order of `W`? | Successive sums `(1,18),(0,12),(1,6),(0,0)` | First positive return is at four |
| What is its distance from zero? | Three `f` edges reach `(1,18)` | Complete earlier breadth-first layers have 1, 4, and 8 vertices and exclude it |

The shortest-path reader discovered 22 vertices through its complete third layer. The independent native audit later checked the original relation lattice directly and tested all 21 signed native words of lengths zero, one, and two. These calculations confirm the answer without using Smith coordinates.

### 7.3 Fresh observation source

The other designer chose a rational piecewise affine self-map with Lipschitz bound `L=7/5`, with six knots. Its slope certificate is

\[
7/5,\quad -7/27,\quad 32/27,\quad-4/7,\quad5/6.
\]

The reader received neither these slopes nor the knot list; it received the seven compiled polygon stages and their observation counts. The original build acquired 65 values.

The reader then chose the following questions.

| Question | Reading from the frozen geometry |
|---|---|
| Is `f(5/13)>1/2`? | Stage 0 permits `[0,48/65]`, with two full feasible polygon witnesses giving opposite answers. Stage 6 permits `[383/1170,6443/18720]`, certifying false. |
| Approximate `f³(5/13)` within `1/16` | Midpoint cobweb: `25043/72000`, error at most `3379/72000 < 1/16`. |
| Is that third iterate greater than `1/3`? | The uniform bound alone is inconclusive. Strip propagation on the same stage-6 polygon gives `[1447/4320,3083/8640]`; the lower endpoint exceeds `1/3` by `7/4320`. No new observations are used. |
| Is `∫_(1/7)^(5/6) f > 1/5`? | Exact feasible polygon-area interval `[4233861419/13655900160,1722674545/5462360064]` certifies true. |
| Is `max_[2/7,6/7] f > 2/3`? | Exact feasible range `[3/5,2717/4480]` certifies false. |
| Approximate `f⁸(5/13)` within `1/1000` | Completed by the additional whole-domain refinement described next. |

For the strip calculation, the three intervals are

\[
I_1=[383/1170,6443/18720],\quad
I_2=[2929/8640,1559/4320],\quad
I_3=[1447/4320,3083/8640].
\]

This is a concrete example of an independent reader deriving a stronger native conclusion from the same already-built geometry.

### 7.4 Completing the finer request with actual new evidence

The stage-6 uniform bound did not meet the eight-iterate tolerance. The construction therefore acquired complete dyadic meshes through level 15, retaining the original 65 values. It acquired **32,704 new native observations**, giving **32,769 total**. It did not sample the selected orbit or query point specially. The seven original model records are unchanged.

The new level-15 polygon has 88,943 stored vertices and

\[
\varepsilon_{15}=31/1474560.
\]

The independent reader, still without the source formula, obtained

\[
p_{15}^{\,8}(5/13)=\frac{42647}{122880},
\]

with the guarantee

\[
\left|f^8(5/13)-\frac{42647}{122880}\right|
\le\frac{1735411}{2400000000}
\approx0.000723088
<\frac1{1000}.
\tag{21}
\]

The exact enclosure is

\[
\left[\frac{1108285077}{3200000000},
\frac{3338738519}{9600000000}\right].
\]

The extension was independently checked over every polygon edge and every refinement transition. Its reader recomputed the maximum band width and checked preservation of the original stages. The extended interactive reader exposes this same geometry and meets the same request using its unchanged geometric operations.

After all readings were frozen, direct source arithmetic gave

\[
f(5/13)=592/1755,\quad
f^3(5/13)=443188/1279395,\quad
f^8(5/13)=1274258429173/3671583974253,
\]

and integral `1891/6048`, maximum `3/5`. Every claimed enclosure and strict verdict passed. This native-truth audit validates the selected specimen; Theorems 3–4 and the polygon checkers separately establish the warrants for every compatible specimen.

## 8. Sharp information limits and attainable changes

### 8.1 The second disclosed control

For finitely many exact zero samples of a continuous real-valued function, choose an unsampled gap `(a,b)`. A continuous tent supported on that gap, of any selected height, gives the same sample transcript as zero. Thus no finite such transcript establishes identity or any finite uniform upper bound based on continuity alone.

With a known Lipschitz bound `L`, zero endpoints and gap width `h=b−a` imply

\[
|f(x)|\le L\min(x-a,b-x)\le Lh/2.
\]

The positive and negative tents attain the extremal heights. This is exactly the geometry produced by the cones in (9). A mesh can therefore certify a uniform tolerance while leaving identity undecided.

The argument also applies to a deterministic adaptive finite sampler: follow its all-zero answers, then place the tent in a gap left after its last query. More clever placement of finitely many measurements cannot remove that obstruction.

### 8.2 A sharp whole-function sample comparison

For `m≥2` exact samples including both endpoints, some gap has width at least `1/(m−1)`. On the zero transcript for real-valued functions, the two opposite tents are at sup-distance at least `L/(m−1)`. Any single approximating function has worst-case error at least half that distance:

\[
\text{worst-case uniform error}\ge L/[2(m-1)].
\tag{22}
\]

A uniform mesh attains (22) using (18). Dyadic refinement requires fewer than twice as many subintervals as an arbitrary uniform mesh selected for the same positive error bound.

For each particular feasible transcript, the midpoint polygon is a minimax sup-norm approximation with radius exactly `ε` from (13). Every compatible function is within `ε`; conversely the feasible extrema have distance `2ε`, so no center can put both within a smaller radius.

The zero-transcript signed-tent lower bound concerns real-valued functions. With a known range `[0,1]`, range clipping can improve it. The transcript-specific minimax statement using the clipped feasible extrema remains exact.

### 8.3 Changing access changes the warranted geometry

| Available evidence | Attainable model and conclusion |
|---|---|
| Continuity and finitely many samples | Exact marks at sampled points; unbounded possible heights in unsampled gaps for real-valued functions. No finite certified uniform error follows. |
| Continuity plus a known range | The range bounds the unobserved heights but does not force their uncertainty to vanish from finite values alone. |
| Certified Lipschitz bound and refinable measurements | Cone intersections give the finite polygon band and the uniform stopping guarantee (18). |
| Measurement radius permanently at least `η` | Compatible constant functions differing by `2η` can remain indistinguishable; a uniform guarantee below `η` can be impossible. |
| Complete rational piecewise affine definition | The knots specify an exact polygon graph; the whole source can be used to evaluate and compose that graph exactly. This is strictly stronger access than the observation-only experiment. |
| Certified polynomial degree at most `d` plus `d+1` distinct exact samples | Polynomial interpolation determines the full graph. A polynomial difference with more than `d` roots is zero; this proves uniqueness and turns enough zero samples into an exact identity verdict. |

The final two rows do not license inferring a structural certificate from a suggestive picture. They require that certificate in the source. The requested material geometric change is already exhibited operationally in Section 3.3; this table additionally identifies how access changes the warranted function model.

### 8.4 Even computable access does not make every exact relation decidable

For a program `P`, let `ψ(x)=min(x,1−x)`. Define `f_P=0` if `P` never halts; if it first halts at step `t≥1`, define `f_P(x)=2^(−t) ψ(x)`. Every such function is a self-map with Lipschitz bound at most one.

There is a uniform computable observation procedure: for requested error scale `2^(−k)`, simulate `P` for `k` steps. If it halts, return the exact rational value at the rational input. Otherwise return `[0,2^(−k)]`; any later halt gives a smaller value. This is certified approximate evaluation access for a stable function.

A procedure always deciding whether `f_P≡0` from this access would decide whether `P` halts. Such a halting decider contradicts the diagonal program that halts precisely when the decider predicts that the same program does not halt. Thus even the global Lipschitz promise and computable refinement cannot give a total exact zero-identity test. The attainable change is the certified approximation and positive-witness procedure already constructed, with persistent ambiguity permitted on unresolved equality cases.

## 9. Comparisons on equal access and resources

### 9.1 Direct symbolic calculation

For abelian presentations, direct symbolic Smith reduction performs essentially the same arithmetic as this construction. Encoding an exponent vector costs `O(n²)` integer multiply/add operations; later compiled translations cost `O(n)` additions and reductions per move. Their bit costs depend on coordinate and matrix-entry lengths. A manually executed walk with `K` unit moves requires `K` native moves; the reader's integer-count accelerator charges integer arithmetic instead of pretending those moves are free.

No faster group algorithm is claimed. The result is a fixed geometric action and a proved interpretation supporting every later composition. Source equations need not be solved afresh for each query.

For functions, direct sampling at a known chosen point can cost much less than constructing a uniformly accurate whole graph. A complete dyadic level costs exponentially many locations in the level, and the eight-iterate demonstration used 32,769 total samples. This charge is retained even if the native source happens to have a short hidden formula.

Query-specific integration methods can exploit a known requested integral and instance structure; adaptive integration has substantially stronger comparison results than a generic uniform grid [4]. The present theorem is about a reusable full-domain model and queries withheld during its initial construction. It does not claim per-query sample optimality for integration or iteration.

### 9.2 Bounded drawings and neighborhoods

A bounded generator neighborhood gives only the relations it can witness; Section 3.2 proves why it misses a long global identification. A fitted function curve gives no bound between samples without a law such as (8); Section 8.1 proves why zero samples do not exclude a hidden excursion. Magnifying either fixed picture supplies no new native information.

### 9.3 Strong authored geometric realizations

An expert given the same complete abelian presentation can author the same Smith quotient and generator graph. The automatic construction matches that exact semantics; it does not surpass the strongest authored result by redefining the comparison target.

For arbitrary group presentations, an authored presentation 2-complex is a stronger baseline than a finite neighborhood. Use a based oriented loop for each generator and attach a 2-cell along each relator. Its fundamental group is the presented group [5]. Native multiplication is loop concatenation and inverse is path reversal. This gives an exact geometric interpretation, but exact equality means based homotopy, whose recognition need not terminate.

There are finite presentations with undecidable word problem [6]. A general compiler offering a guaranteed terminating exact geometric equality test for every such presentation would decide that word problem. The attainable general construction keeps the presentation complex and relaxes the recognition promise: enumerate finite relator derivations or van Kampen disk witnesses. Every true equality eventually has a finite witness; unequal words need not receive a terminating negative verdict. The abelian hypothesis permits the stronger point-and-seam model with decidable equality.

For an observation-only Lipschitz source, an expert can author exactly the envelopes (9). Theorem 3 shows that no strictly narrower pointwise band can be sound for all sources compatible with the same evidence. This construction meets that strongest evidence-based pointwise baseline. If the expert instead receives the full knot list, an exact graph is appropriate, but the access is then stronger.

### 9.4 Relation to the four supplied project references

At the pinned revision, Q97 treats discovery relative to specified finite geometric profiles and explains why unrestricted mixed encodings permit table-like universality [7]. The continuous-state engine constructs candidates using supplied representation families [8]. Parametric zoom builds quotient hierarchies and records which questions survive a reduction [9]. Q161 gives exact affine-observation and refinement results while explicitly excluding discovery of instruments [10].

The present construction has a different operative input/output contract: a complete abelian law presentation determines its quotient geometry without a search over the earlier finite profiles; certified function access determines a complete graph-uncertainty model. Each delivered model supports new native combinations and readings. The restriction is justified by independently checkable source structure, not by success on the selected examples. The classical mathematical ingredients remain classical.

## 10. Artifacts and validation

The complete package includes:

- `Q191-models.html`: compact interactive reader with six exact group models and two observation-model sequences.
- `Q191-models-extended.html`: the same reader with the independently chosen function's entire acquired sequence through level 15.
- `q191_model.py`: complete construction, native readback, comparison evidence, graph paths, band construction, integration, maxima, iteration, and accuracy scheduling.
- `q191_verify.py`: independent general certificate checker, importing neither the compiler nor SymPy.
- `q191_verify_exact_refinement.py`: independent exact-sample checker suited to the large refinement.
- Independent readers, source fixtures, native-truth audit, tests, figures, and immutable chronology/hash records.

The model constructors accept fresh input files. The reader builder reads compiled geometry files; it does not read source definitions. The compact and extended HTML files are standalone and make no network calls.

Validation established:

- **42 unit test methods passed**, including forged inverse/matrix/move certificates, missing polygon kinks, corrupt observations, false counts, range clipping, negative moves, huge periods, and refinement guarantees.
- **96 generated presentation cases**, with six comparisons each, passed a separate Hermite-lattice check within the group tests.
- **1,120 independent trials over 140 further matrix sources** checked addition, readback, signed moves, and native relation witnesses against a Hermite-based oracle.
- The original independent function model passed **10,331 independently selected envelope probes** in the general checker.
- All **16** levels of the large refinement passed the separate exact-sample checker, including edge semantics and polygon inclusion.
- The compact and extended JavaScript readers passed Node DOM-action/SVG and exact-arithmetic checks, including **60** group action cases and **196** pointwise envelope comparisons per run. The extended run executed the original eight-iterate request and reached the certified level-15 result.
- Independent readers established the post-construction answers in Section 7; a later direct native-source audit confirmed every asserted value enclosure and strict verdict.

The environment did not have a usable Chromium binary. The recorded interface checks are Node DOM/SVG execution checks and inspection of the separately rendered scientific figure; they are not claimed as full-browser layout testing. No human usability result is asserted.

### Reproduce the principal checks

Run in the extracted `Q191` directory with Python 3.10+ and SymPy 1.14.0 for the construction and checks. The complete pinned environment in `requirements.txt`, including the optional figure generator, requires Python 3.11+ because of its NumPy version. The standalone HTML files need no Python installation; the JavaScript replay checks use Node 18+.

```sh
python3 -m unittest discover -p 'test_*.py' -v
python3 q191_group_independent_audit.py
python3 q191_verify.py models/holdout_group.json --source sources/holdout_group.json
python3 q191_verify.py models/holdout_map.json --source sources/holdout_map.json
python3 q191_verify_exact_refinement.py models/holdout_map_extended.json
python3 q191_truth_audit.py
node test_reader.js
node test_reader.js --extended
```

To compile the independent source afresh without changing the frozen delivered model:

```sh
python3 q191_model.py compile-group sources/holdout_group.json -o replay-group.json
python3 q191_verify.py replay-group.json --source sources/holdout_group.json
python3 q191_model.py walk replay-group.json 12 -15
python3 q191_model.py iterate models/holdout_map_extended.json --level 15 --x 5/13 --steps 8
python3 q191_model.py accuracy --L 7/5 --steps 8 --tolerance 1/1000
```

The acquisition replay script refuses to overwrite recorded evidence. Its source, cache logic, and complete acquisition receipt remain available for inspection; the already acquired observations are sufficient to reproduce the geometric readings without resampling.

## 11. Disposition of the request's obligations

| Obligation | Resolution |
|---|---|
| Specify what designates the native subject and the available evidence | Sections 2.1 and 4.1; complete quotient designation versus certified observations of one stable function |
| Derive the spatial interpretation and global identifications | Equations (1)–(6) and (9)–(12); no coordinates, periods, seams, or polygon vertices supplied as geometric input |
| Realize native operations and relations uniformly | Theorems 1–4; exact group equality, exact evidence ranges, and explicit approximate iteration semantics |
| Explain quotients, auxiliary marks, inaccessible readings, and composition | Sections 2.2–2.4, 5, and 6; continuous auxiliary points, projected crossings, finite resource refusals, and error propagation |
| Support choices made after construction | Independent source/model/query freezes and all later readings in Section 7 |
| Pass the commuting-moves control | Section 3.2, exact kernel proof, and executable large-`N` tests |
| Pass the finite-zero-sample control | Sections 6.2 and 8.1, sharp tent construction and tests |
| Derive refinement and correspondence | Dyadic identity maps, preserved observations, nested bands, uniform stopping bounds, and actual level-15 acquisition |
| Exhibit a material change of native structure | Section 3.3: unit-edge generator graph required for the word metric |
| Make applicability recognizable before designing the figure | Native abelian-presentation schema; independent Lipschitz/range certificates; fresh sources selected after method freeze |
| Compare fairly with symbolic, local, and authored alternatives | Section 9, with identical source access and all observation/arithmetic costs charged |
| Resolve overly ambitious promises and provide attainable alternatives | Sections 6.3, 8, and 9.3: finite-information, physical-capacity, halting, and word-problem obstructions; exact scoped or partially decidable replacement models |
| Leave no selected reader request unfinished | All group and function questions answered, including the newly acquired refinement satisfying (21) |

## References

[1] Ravindran Kannan and Achim Bachem. *Polynomial Algorithms for Computing the Smith and Hermite Normal Forms of an Integer Matrix*. SIAM Journal on Computing 8(4), 499–507 (1979). [Publisher and abstract](https://epubs.siam.org/doi/10.1137/0208040). Used for existence of polynomial bit algorithms including multiplier matrices, not for a complexity claim about the shipped SymPy routine.

[2] SymPy 1.14.0, [Matrix Normal Forms documentation](https://docs.sympy.org/latest/modules/matrices/normalforms.html). The installed multiplier API was inspected and executed; independent certificates are checked without SymPy.

[3] Fernando Charro. *Explicit Solutions of Jensen's Auxiliary Equations via Extremal Lipschitz Extensions*. Electronic Journal of Differential Equations 2020, no. 37, pp. 1–6, especially pp. 1–2. [Primary paper](https://ejde.math.txstate.edu/Volumes/2020/37/charro.pdf). Gives the McShane–Whitney extremal formulas and their Lipschitz and domination properties. The interval-data formulation in this report is proved in Theorem 3.

[4] Ilya Baran, Erik D. Demaine, and Dmitriy A. Katz. *Optimally Adaptive Integration of Univariate Lipschitz Functions*. Algorithmica 50(2), 255–278 (2008). [Authors' paper page and abstract](https://erikdemaine.org/papers/Integration_Algorithmica/).

[5] Allen Hatcher. *Algebraic Topology*, Chapter 1, Corollary 1.28, p. 52; also the Cayley-complex discussion. [Author's Cornell text](https://pi.math.cornell.edu/~hatcher/AT/ATch1.pdf).

[6] William W. Boone. *The Word Problem*, Proceedings of the National Academy of Sciences 44 (1958), pp. 1061–1065, Result a. [Primary paper](https://aemea.org/math/Word_Problem.pdf). The later full treatment is *Annals of Mathematics* 70 (1959), 207–265, [DOI](https://doi.org/10.2307/1970103).

[7] Project Q97, [Carrier discovery within specified finite model grammars](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/05228d4/archive/docs/research/addressed/Q97.md), pinned revision `05228d4`.

[8] Project engine, [Continuous states in supplied representation families](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/05228d4/tools/engines/continuous_carrier_discovery/README.md), same revision.

[9] Project engine, [Schematic diagrams and their fibres](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/05228d4/tools/engines/parametric_zoom/README.md), same revision.

[10] Project Q161, [Recovering native information from refinable observations](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/05228d4/archive/docs/research/addressed/Q161.md), same revision.
