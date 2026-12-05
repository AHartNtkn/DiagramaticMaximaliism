# Q195 · A figure derived from two joint readings

## Resolution

Derive the **joint inverse** of the native readings before choosing the spatial organization. Determine which native selections the pair of readings identifies, which it leaves distinct, and whether the proposed literal readers can retain those distinctions. When they cannot, use the inverse branches to construct the additional geometry. Preserve a selected branch when the source identifies it; return the complete set of possible branches when the source does not.

For the first source below, two quadratic laws have four distinct native commands with the same pair of readings. Two literal planar distance readers cannot retain all four as distinct positions. Simultaneous diagonalization reveals exactly what is missing: two signs. Encoding each signed squared coordinate in its own signed direction produces one bijective plane with four regions. **Both laws have straight level segments in each region, and both judgments concern the same plotted point.** This is a constructed resolution, with an exact native inverse, rather than a preferred plot accompanied by an unrelated answer service.

The transformation changes native interpolation. The figure therefore draws the derived image of a selected native blend and distinguishes it from the incorrect straight chord. An independently supplied second source produces a different result: its laws admit a common metric but have different native centers. Ordinary circles around two derived anchors then give the joint answer. The independently chosen observations leave two possible native states; one additional actual observation selects one. Another pair of individually attainable observations has no common state.

A third source and use are independently chosen without prescribing a geometric branch. They require the complete feasible set along a native path, including an isolated feasible parameter. The unchanged construction selects the faithful native conic overlay; exact polynomial factorization certifies the singleton that no positive-error pixel inspection can certify. This gives a second transfer and an explicit case where the ordinary depiction and direct symbolic answer win.

There is no claim that the four-region figure outperforms a native conic overlay, properly linked views, or a one-row exact key. Those alternatives are admitted, implemented where relevant, and compared below. The result is a derivation and a verified construction, not a human-performance experiment.

## 1. Starting contract: subject, uses, access, and resources

### 1.1 Native subject

A native state is a planar command vector $p=(x,y)^T$. Two source laws assign exact readings

\[
q_i(p)=p^TA_ip+2b_i^Tp+c_i,\qquad A_i=A_i^T>0.
\]

All coefficients are rational. The legal domain is $D=\{p:q_1(p)\le M\}$, with $M$ above the first minimum. A finite list of named commands provides convenient source addresses; it does not replace the continuous legal domain. Native affine blending is the operation

\[
\operatorname{blend}(p,r,t)=(1-t)p+tr,\qquad 0\le t\le1.
\]

The source supplies vector coordinates and laws, not screen coordinates, a finished-picture correspondence, a permitted-distortion list, or a pointwise correction table.

### 1.2 Demanded answers and selection methods

The first use is a joint qualification query. After the coordinates have been constructed, the reader selects a native source ID, or two native IDs and an exact rational blend parameter, and supplies thresholds $R,C$. The answer is whether **that same native command** satisfies

\[
q_1(p)\ge R\quad\text{and}\quad q_2(p)\le C.
\]

A successful answer supplies the native vector as the common witness. A negative answer identifies at least one failed condition. Source selection remains active when depictions change. Selecting an ID is a charged action; the computer retains the ID.

The independently selected third use asks for every feasible parameter on one native blend, including equality endpoints and isolated parameters. Both endpoint IDs and the exact parameter domain are source data. The complete set is obtained by the displayed native path and the disclosed exact calculation of its two quadratic inequalities; the viewer's interactive readout certifies a selected parameter, not an undisclosed general interval-solving feature.

The second use, on the independently supplied source, starts with two anonymous exact readings. Source provenance states that both channels measured the same unknown native state. The demanded answer is

\[
J^{-1}(a,b)\cap D,
\qquad J(p)=(q_1(p),q_2(p)),
\]

including every possible native state. A two-element set is a complete answer when no further observation distinguishes its members. A candidate report pair may also be tested for consistency with the asserted exact same-state premise: an empty set rejects that premise for the pair. Without the common-state provenance, a nonempty inverse establishes only that the reports are *consistent with* a common state. It does not establish the identity of their actual subjects.

The mathematical construction covers every rational positive-definite planar pair; the executable requires finite drawable numeric coordinates. Its exact anonymous-value interface is restricted to the proportional-Hessian branch used by the second case. Threshold queries and native blends are supported by the applicable geometric branches. A general anonymous intersection algorithm for arbitrary conics is not claimed or needed by these specified uses.

### 1.3 Display and reader resources

Each diagram receives 600 × 600 CSS pixels, with a 55-pixel fitting margin. Narrow screens scroll the diagram instead of shrinking it. Solid blue and dashed orange boundaries remain distinguishable without relying on hue. The declared positional error is $\eta=1$ pixel **per localized point or boundary**; a relative point-to-boundary comparison therefore uses a conservative $2\eta=2$-pixel allowance. The mathematical guarantees below are conditional on this error model, not measured claims about readers.

The reader can distinguish the two boundary styles, compare a marked point with their permitted sides, follow an explicitly drawn curve, and use an exact source selector. The computer can perform rational arithmetic, square roots, planar matrix operations, and generalized eigendecomposition. These mathematical operations are disclosed design resources. The construction does not discover the underlying physical laws from data.

The HTML adds controls and exact readout beside or below the plot. That textual area is extra display space, available equally to the comparison modes. It is not included in a claim that a whole application occupies 600 × 600 pixels. The static SVGs isolate the fixed plot allowance. A 10× detail view is charged as one additional view action with the selection retained.

No finite-resolution picture can identify every exact real-valued command by pointer position alone. The exact selections here come from source addresses or exact observations. For pointer-only inspection the honest answer is a set, described in Section 6.

## 2. A constructive principle another designer can apply

The common step is to solve the simultaneous readout equations and retain exactly the native distinctions required by the use.

1. **Form the native joint map.** Write $J(p)=(r_1(p),r_2(p))$, the source domain, the selection mechanism, and the required answer relation. Determine when two different native selections have the same joint readings.
2. **Test the proposed literal readers.** If a candidate spatial reading map is $H:Y\to\mathbb R^2$, an identity-preserving depiction must supply an injective $F:D\to Y$ with $H\circ F=J$. A joint fibre of $J$ cannot have more distinguishable selections than the corresponding fibre of $H$, unless another channel retains the difference. Test operation preservation separately; injectivity alone does not preserve native interpolation.
3. **Construct from the inverse branches.** Solve the joint equations in source-derived coordinates. Keep the branch distinctions the demanded native answer requires. If the source does not identify a branch, display all possible branches. Derive their zero or equality cases, rather than assigning an arbitrary per-selection code.
4. **Transport demanded native operations.** For a native operation $o$, depict $F\circ o\circ F^{-1}$ on the selected arguments. Establish where this differs from a tempting literal spatial operation, and show the correct operation there.
5. **Check physical distinguishability and charge access.** Freeze the coordinate construction before the query, compute the actual scale, and separate algebraic identities from pixel margins. Charge selection, view changes, retained state, predicate tests, and arithmetic. If the available evidence leaves several possible native answers, return that set.

These conditions are recognizable before selecting a chart: source equations, equality of readings, fibre cardinalities, native operations, provenance, and allowed reader resources. They do not prescribe four quadrants or two circles in advance. The different geometries follow from the worked sources below.

For this quadratic source class, a complete executable construction begins by completing the square:

\[
h_i=-A_i^{-1}b_i,\qquad m_i=c_i-b_i^TA_i^{-1}b_i,
\qquad q_i(p)=m_i+(p-h_i)^TA_i(p-h_i).
\]

It then derives one of three cases:

| Source condition | Derived coordinates and simultaneous readings | Native meaning |
|---|---|---|
| $A_2=\alpha A_1$, $\alpha>0$ | Choose $L^TL=A_1$, plot $y=L(p-h_1)$; use anchors $0,L(h_2-h_1)$ | Both readings are calibrated squared radii in one affine plane |
| $h_1=h_2$, $A_2\ne\alpha A_1$ | Generalized modes followed by signed squaring | Both readings are affine within each of four signed regions; the map is bijective |
| Different centers and nonproportional Hessians | Native coordinates with both exact conic families | Native affine geometry is retained; no straight-contour or two-circle inverse shortcut is promised |

The first test is a mathematical compatibility condition, not a preference for a familiar chart. The third case is an attainable faithful answer when the two simpler reductions do not apply. Generalized symmetric definite eigendecomposition is a supplied mathematical method; LAPACK documents its reduction by a Cholesky factorization [S1]. The construction and inverse identities needed here are proved next.

## 3. Main source: derive the obstruction and the four-region figure

### 3.1 Source laws

The two-channel command has

\[
q_1(x,y)=x^2+4xy+5y^2,
\qquad q_2(x,y)=5x^2+28xy+41y^2,
\qquad q_1\le20.
\]

Both coefficient matrices are positive definite: their leading diagonal entries are positive and their determinants are $1$ and $9$. Both centers are the origin. The matrices are not proportional.

The readings might respectively be called response and disturbance, but no empirical physical interpretation is needed for the result. The laws and permitted operations are the exact subject of this constructed example.

### 3.2 Why two literal radial readings cannot retain the native selections

For an affine position map $F(p)=Lp+a$, a calibrated squared radial law has quadratic coefficient matrix proportional to $L^TL$. Two such laws therefore require proportional native matrices. The source violates that condition.

There is a stronger obstruction that does not assume an affine map. Four distinct native commands

\[
(7,-3),\quad(5,-1),\quad(-5,1),\quad(-7,3)
\]

all have joint readings $(10,26)$. If both plotted readings were literal calibrated squared distances to two distinct fixed anchors, these four positions would have to lie at the intersections of two circles. Subtracting the circle equations gives a line; intersecting that line with either circle gives at most two positions. An injective position encoding cannot place all four distinctly there.

Coincident anchors do not repair the conflict: then the two readings would be affinely dependent. Commands $J=(3,-1)$ and $K=(1,-1)$ have the same first reading $2$ but second readings $2$ and $18$. Thus the required dependence is false.

This impossibility uses the same planar, position-based, identity-preserving interpretation even at unlimited pixel precision. It does not prohibit labels, another view, a larger state channel, a set-valued answer, or nonradial contours. Those are changes in the interpretation or resources. The construction below keeps one plane and native identity while replacing both radial readings by explicit level families.

### 3.3 Simultaneous reduction reveals the necessary signs

For any common-center nonproportional positive-definite pair, derive generalized eigenvectors $V=[v_1\ v_2]$, with distinct eigenvalues $\lambda_1<\lambda_2$, such that

\[
V^TA_1V=\operatorname{diag}(w_1,w_2),\qquad
V^TA_2V=\operatorname{diag}(\lambda_1w_1,\lambda_2w_2),\qquad w_i>0.
\]

Existence follows by taking $L^TL=A_1$, orthogonally diagonalizing the symmetric matrix $L^{-T}A_2L^{-1}$, and mapping its eigenvectors back by $L^{-1}$. Fix each eigenvector's orientation by making its first nonzero native coordinate positive. Positive rescaling does not change the signed-square coordinates below. The proportional case is handled separately, avoiding an arbitrary choice in a repeated eigenspace.

With $t=V^{-1}(p-h)$, define

\[
u_i=w_i t_i|t_i|.
\]

Then

\[
q_1=m_1+|u_1|+|u_2|,\qquad
q_2=m_2+\lambda_1|u_1|+\lambda_2|u_2|.
\]

The exact inverse is

\[
p=h+V
\begin{pmatrix}
\operatorname{sgn}(u_1)\sqrt{|u_1|/w_1}\\
\operatorname{sgn}(u_2)\sqrt{|u_2|/w_2}
\end{pmatrix},\qquad \operatorname{sgn}(0)=0.
\]

Each scalar signed-square function is a continuous strictly increasing bijection of the real line, with the displayed continuous inverse. Consequently the complete map is a homeomorphism. Every native command has exactly one plotted position and can be recovered from exact plotted coordinates.

To see why the signs arise from the source, let $r=q_1-m_1$, $c=q_2-m_2$, and $z_i=\sqrt{w_i}t_i$. The two equations force

\[
z_1^2=\frac{\lambda_2r-c}{\lambda_2-\lambda_1},\qquad
z_2^2=\frac{c-\lambda_1r}{\lambda_2-\lambda_1}.
\]

The feasible joint-value set is $0\le r\le M-m_1$, $\lambda_1r\le c\le\lambda_2r$. A pair strictly between the two sloped boundaries leaves four sign choices; a nonzero pair on either sloped boundary leaves two; the origin leaves one. The upper domain cap does not itself merge signs. An unsigned contribution plot, or an ordinary $(q_1,q_2)$ plot, merges those native selections. The four signed regions retain the required distinctions by position. At a zero coordinate, the corresponding sign choices denote the same native state, so the regions meet exactly along the appropriate axis. No list pairing finished pictures or individual commands has been supplied.

### 3.4 The main map and a minimality statement

For the actual source, the derived quantities are

\[
V=\begin{pmatrix}3&1\\-1&-1\end{pmatrix},\quad
(w_1,w_2)=(2,2),\quad(\lambda_1,\lambda_2)=(1,9).
\]

Thus

\[
u=\frac{(x+y)|x+y|}{2},\qquad
v=-\frac{(x+3y)|x+3y|}{2},
\]

and both readers are

\[
\boxed{q_1=|u|+|v|,\qquad q_2=|u|+9|v|.}
\]

They are affine within each quadrant. Their two level families are different diamonds. The same selected point is compared with both boundaries.

Four regions are minimal in a specified class. Suppose a homeomorphism of an open source domain retaining a full generic four-point fibre is covered by finitely many closed convex regions with nonempty interior in the plotted domain, and both readers are affine on each region. Every region's two-reader matrix has rank two. To prove this, its inverse image includes an open native set. The native joint map has Jacobian determinant $4(\lambda_2-\lambda_1)z_1z_2\ne0$ on a dense open subset, so that set's joint image has nonempty planar interior. A rank-one affine reader map cannot have such an image.

A rank-two reader matrix admits at most one position for a specified pair of readings in a region. Four distinct native selections with the same pair therefore require at least four regions. The signed quadrants attain this bound and their formulas agree on the axes. This is a theorem about the disclosed piecewise-affine planar reader class. It is not a lower bound on all graphics, arbitrary labels, finite ordinal tasks, or exact tables.

## 4. A joint query chosen after coordinate construction

The compiler takes no selected ID and no $R,C$. After compilation the chosen query is $R=9$, $C=30$, with source selection $P=(7,-3)$. The plot shows the exterior of the solid $q_1=9$ boundary, the interior of the dashed $q_2=30$ boundary, and their green intersection within the legal domain. Probe names are neutral source IDs; a renaming check confirms that changing them changes no derived coordinate, reading, or inverse.

![Both requirements on the same native command](figures/joint-main.png)

| Native selection | Plotted coordinates | $q_1$ | $q_2$ | Joint answer |
|---|---:|---:|---:|---|
| $P=(7,-3)$ | $(8,2)$ | 10 | 26 | Passes both |
| $J=(3,-1)$ | $(2,0)$ | 2 | 2 | Fails response |
| $Z=(3,-3)$ | $(0,18)$ | 18 | 162 | Fails disturbance |

Neither reading alone settles this query: $J$ passes the disturbance condition but fails the response condition; $Z$ does the reverse. At $P$, both predicates are visible on one position and the exact source readout confirms the common native witness.

Equal scalar readings do not identify the source command:

| Native command | Signed position | Joint values |
|---|---:|---:|
| $(7,-3)$ | $(8,2)$ | $(10,26)$ |
| $(5,-1)$ | $(8,-2)$ | $(10,26)$ |
| $(-5,1)$ | $(-8,2)$ | $(10,26)$ |
| $(-7,3)$ | $(-8,-2)$ | $(10,26)$ |

Their signed coordinates distinguish them. If only the pair $(10,26)$ were observed, the correct native answer would be this four-element set. An arbitrary choice of its first member would discard source uncertainty.

## 5. A literal failure exposed and repaired locally

The signed-square map preserves native identity, both scalar laws, continuity, and exact inverse recovery. It does **not** preserve native lengths, angles, straight segments, or affine averages. Those losses follow from the derived formula; they were not granted in advance.

Select $J=(3,-1)$, $K=(1,-1)$, and native blend parameter $t$. Their native segment maps to

\[
\gamma(t)=\bigl(2(1-t)^2,2t^2\bigr),\qquad 0\le t\le1.
\]

Both reading laws still operate on this same curve:

\[
q_1(\operatorname{blend}(J,K,t))=4t^2-4t+2,
\qquad q_2(\operatorname{blend}(J,K,t))=20t^2-4t+2.
\]

For the later thresholds $R=3/2$, $C=11$, the true feasible parameters are exactly

\[
\boxed{0\le t\le\frac{2-\sqrt2}{4}\approx0.1464466.}
\]

Indeed the first inequality permits $t\le(2-\sqrt2)/4$ or $t\ge(2+\sqrt2)/4$. The second permits $t\le(1+\sqrt{46})/10\approx0.778233$ on $[0,1]$, eliminating the upper first-reading interval.

The tempting straight displayed chord is $(2(1-t),2t)$. Its readings are $2$ and $2+16t$, falsely permitting every $t\le9/16$ as an answer about the native blend. At the midpoint the error is concrete:

| Interpretation at $t=1/2$ | Plotted point | Native command | Readings | Joint verdict |
|---|---:|---:|---:|---|
| Native blend | $(1/2,1/2)$ | $(2,-1)$ | $(1,5)$ | Fails $q_1\ge3/2$ |
| Straight chart chord | $(1,1)$ | $(2\sqrt2,-\sqrt2)$ | $(2,10)$ | Passes both, for a different command |

The figure draws the correct purple curve and its filled midpoint, the incorrect chord and its hollow midpoint, and both reading boundaries. It explains the difference through the uniform native inverse. A “schematic” disclaimer alone would not provide this correction. The exact radical endpoint of the feasible parameter interval comes from solving the two displayed quadratics; the uncalibrated arc alone does not reveal it. The exact blend parameter is a source input, and this interval calculation is additional arithmetic beyond the geometric midpoint judgment.

For arbitrary native endpoints, each generalized mode is affine in $t$. Its signed square is quadratic between its zero crossings. Two modes have at most two distinct interior zero crossings, so the entire native segment is drawn exactly as at most three quadratic Bézier segments. This is a source-derived operation rule, not a stored answer for this pair of endpoints.

At the full-domain scale the midpoint marks are only $8.662$ pixels apart and their chosen marker shapes overlap. The supplied detail view uses the **same transformation at 10× magnification**, in another 600 × 600 viewport, with the selection retained. It costs one additional view action; the marks are then $86.621$ pixels apart. The exact source readout remains available at either scale. In an ordinary affine native view the blend is already a straight segment, so that baseline has an actual advantage for this use.

![The native blend curve and the different straight-chord command](figures/joint-blend-detail.png)

## 6. Physical guarantees and qualified answers

The main domain is $|u|+|v|\le20$. Its fitted scale is approximately $s=12.25$ pixels per coordinate unit, with a small recorded conservative shrink. The two readers are globally Lipschitz with constants $\sqrt2$ and $\sqrt{82}$. If a position is at least $d$ pixels from a relevant boundary and $d>2\eta$, the declared localization errors cannot reverse its side classification.

At $P=(8,2)$, the perpendicular distances to the active boundary segments are

\[
d_1=s\frac{10-9}{\sqrt2}\approx8.662\text{ px},\qquad
d_2=s\frac{30-26}{\sqrt{82}}\approx5.411\text{ px}.
\]

Both exceed 2 pixels. The closest pair among its four equal-reading sign variants is 49 pixels apart. These are geometric margins derived from the actual scale, not observations of human accuracy.

For any continuous source, threshold equality and sufficiently small slack remain ambiguous under positive pixel error. If a pointer supplies pixel position $z$ with radius-$\eta$ uncertainty, report

\[
\{p\in D:\|\operatorname{screen}(F(p))-z\|\le\eta\}.
\]

A predicate is visually established only when every state in that set gives the same answer, with any boundary-rendering allowance added. Otherwise the outcome is qualified. Exact source selection, additional precision, or an actual new observation can refine it. Merely declaring the closest branch does not.

The screen fit uses finite numeric coordinates; very ill-conditioned or extremely large inputs can exceed an implementation's floating-point range or the display's resolving power. The compiler rejects nonfinite coordinates. Algebraic equality proofs are separate from viewport and margin checks; the construction does not promise universal physical distinguishability for every accepted mathematical source.

## 7. Independent transfer: different binding, different geometry

### 7.1 Frozen construction and the new source

An independent agent selected the next coefficients within a prescribed structurally different regime: proportional positive-definite Hessians with different centers. The coefficients were withheld while the compiler was fixed. The compiler freeze, source bytes, compiled coordinates, and later selection are recorded with SHA-256 digests in the package. The anonymous observations were selected only after the compiled-coordinate digest existed, using the complete deterministic rule in `independent_select.py`. This is a reproducible mathematical transfer check with independent coefficient and query selection; it is not an unconstrained choice of problem class, a blinded human study, or a claim of statistical validation.

The fresh source is

\[
\begin{aligned}
q_1(x,y)&=2x^2+2xy+2y^2+3x+\tfrac32,\\
q_2(x,y)&=2x^2+2xy+2y^2-5x+2y+\tfrac{13}2,
\qquad q_1\le16.
\end{aligned}
\]

Both laws have the same matrix

\[
G=\begin{pmatrix}2&1\\1&2\end{pmatrix},
\]

but their derived centers are $a=(-1,1/2)$, $b=(2,-3/2)$. Both minima are zero. Completing the square yields $q_1=(p-a)^TG(p-a)$, $q_2=(p-b)^TG(p-b)$.

Choose

\[
L=\begin{pmatrix}\sqrt2&1/\sqrt2\\0&\sqrt{3/2}\end{pmatrix},\qquad L^TL=G.
\]

Plot $y=L(p-a)$. The source-derived anchors are $0$ and $L(b-a)=(2\sqrt2,-\sqrt6)$; their squared distance is $14$. Both readings are literal squared radii in this one affine plane. The four-region construction would add an unnecessary nonlinear transformation. The ordinary option wins.

This changes the source structure and binding task. The main source has independent sign ambiguities around a common center and a source-addressed command. The fresh source has a common metric, different centers, and anonymous observations whose joint inverse has a reflection ambiguity. It is not a coefficient-only rerun of the same display.

### 7.2 A complete two-state answer

The independently selected anonymous pair is

\[
(q_1,q_2)=\left(\tfrac{21}2,\tfrac{19}2\right).
\]

Two circles are drawn from those source readings around the derived anchors. Their complete native intersection set is

\[
\boxed{\left\{(1,1),\left(\tfrac3{14},-\tfrac{15}7\right)\right\}.}
\]

Neither vector is a lookup choice from the named probe list. The equations derive both.

For an exact calculation, let $d=b-a=(3,-2)$ and $n=(1,4)$. Then

\[
d^TGd=14,\qquad n^TGn=42,\qquad d^TGn=0.
\]

Subtracting the two reading equations fixes the longitudinal coordinate; substitution fixes the magnitude of the transverse coordinate. The full solution is

\[
p=a+\frac{15}{28}d\ \pm\ \frac{11}{28}n.
\]

The two signs give exactly the boxed vectors. Both have $q_1=21/2<16$, so the source-domain restriction removes neither. The figure shows both intersections and exact inverse formulas, rather than choosing an unjustified unique state.

![The independently selected readings leave two common native states](figures/joint-fresh.png)

### 7.3 What a genuinely additional observation repairs

For this constructed test, a source-side measurement of the same latent state reports

\[
\operatorname{sgn}\det(d,p-a)=+.
\]

The determinant is $11/2$ at $(1,1)$ and $-11/2$ at the other candidate. The equivalent native inequality is

\[
-2x-3y<\tfrac12.
\]

The refined figure plots the image of that half-plane boundary and crosses the excluded candidate. The remaining witness is $(1,1)$. This uses **one new observed bit**, plus its recorded provenance and one additional side test. Drawing a half-plane without obtaining that observation would provide no new evidence.

The impossibility of identifying the state from the original pair is information-theoretic under the same resources: both candidate native states produce exactly the same two supplied observations. Any deterministic or randomized display driven only by those observations has the same input in both cases. It cannot truthfully assert a different unique native state for each. Extra pixels do not repair absent source information; an observation that distinguishes the candidates does.

### 7.4 Joint exclusion although each reading is possible

For the later hypothetical report pair $(q_1,q_2)=(1,1)$, the two circle radii are both 1 but their anchor distance is $\sqrt{14}>2$. The common native set is empty by the triangle inequality. This rejects the hypothesis that those two numbers are exact observations of one legal native state under the supplied laws; it does not simultaneously assert that the inconsistent pair was an actual exact same-state measurement.

Each reading alone is attainable within the same legal source domain. A first-reading witness is $a+(1/\sqrt2,0)$. A second-reading witness is $b-d/\sqrt{14}$; at that vector, $q_2=1$ and $q_1=(\sqrt{14}-1)^2<16$. Thus the exclusion depends on the two observations together, not on either being individually impossible.

At the compiled scale $61.25$ pixels per metric unit, the two witnesses in the previous query are separated by more than $311.885$ pixels. Its external and internal circle-intersection slacks exceed $158.081$ and $219.489$ pixels. The exclusion query's circle gap exceeds $106.676$ pixels. With one-pixel endpoint errors, center distance and each measured radius have error at most 2 pixels; either triangle-condition error is at most 6 pixels. These margins establish robust non-tangency and separation under the declared model. Exact coordinates and equality still come from the source equations.

### 7.5 Complete inverse and degenerate cases

For proportional forms $A_2=\alpha A_1$, define adjusted observations $r=e_1-m_1$, $s=(e_2-m_2)/\alpha$, $d=h_2-h_1$, $D^2=d^TA_1d$, and $n=J_\perp A_1d$, where $J_\perp(x,y)=(-y,x)$. If $D^2>0$, put

\[
\tau=\frac{r-s+D^2}{2D^2},\qquad H=r-\tau^2D^2.
\]

Since $d^TA_1n=0$ and $n^TA_1n=\det(A_1)D^2$, the native solutions are

\[
h_1+\tau d\ \pm\sqrt{\frac{H}{\det(A_1)D^2}}\,n.
\]

Negative adjusted readings or violation of the first-reading domain bound give the empty set. Otherwise $H<0,=0,>0$ gives zero, one, or two states. If the anchors coincide, unequal adjusted readings give no state; equal zero readings give the center; equal positive readings give a complete ellipse. The executable handles these cases explicitly. A universal “at most two” statement would be false for coincident anchors.

### 7.6 Independently chosen source and use: a singleton on a native path

For an additional transfer, the independent designer chose both laws, centers, domain, endpoint IDs, and required use. Only the supported rational positive-definite quadratic source class was fixed; no geometric branch was prescribed. The source and use were fixed before compilation, and the query below was deliberately chosen after compilation to stress exact boundary behavior. This is an exact mathematical case, not a random performance trial.

The source is

\[
q_1(x,y)=x^2+y^2,\qquad
q_2(x,y)=2(x-1)^2+3(y+1)^2,\qquad q_1\le16.
\]

Its centers differ and its matrices are nonproportional. The unchanged compiler therefore retains the native affine plane with both conics. Since the first matrix is the identity, this is also the first-reading faithful plane. The demanded native path is the full blend from $V=(-3,0)$ to $W=(3,0)$:

\[
p(t)=(-3+6t,0),\qquad 0\le t\le1.
\]

Every point on this segment is legal because $q_1\le9<16$. After the coordinates were fixed, the independent designer chose $R=1,C=11$. The two exact inequalities factor as

\[
q_1(p(t))-1=4(3t-1)(3t-2),\qquad
q_2(p(t))-11=24(3t-1)(t-1).
\]

On the parameter domain, the first permits $[0,1/3]\cup[2/3,1]$, and the second permits $[1/3,1]$. Consequently the complete answer is

\[
\boxed{\{1/3\}\cup[2/3,1]},
\qquad
\boxed{\{(-1,0)\}\cup\{(x,0):1\le x\le3\}}.
\]

The second set lists the corresponding native commands. Both readings remain necessary: at $t=1/6$, readings $(4,21)$ fail only cost; at $t=1/2$, readings $(0,5)$ fail only response. The selected exact parameter $t=1/3$ gives $(-1,0)$ and readings $(1,11)$, satisfying both closed inequalities.

This selected feasible parameter is isolated. For every sufficiently small positive $\varepsilon$, $1/3-\varepsilon$ fails cost and $1/3+\varepsilon$ fails response. Any positive positional uncertainty along the path therefore includes failing selections. Pixels alone cannot certify the singleton. The exact source parameter and the two factorizations do certify it, and do not lose it through finite sampling or endpoint-only inspection. This is the attainable qualified outcome under the same physical assumptions.

![Native conics retain the straight path and its isolated exact feasible selection](figures/independent-third.png)

The interior witness $t=5/6$ gives native command $(2,0)$ and readings $(4,5)$. At the actual scale its first-boundary distance is approximately $61.25$ pixels. Throughout the convex ellipse $q_2\le11$, the gradient norm is at most $2\sqrt{33}$; the cost slack is 6. Integrating the gradient along a segment to the nearest boundary gives a distance of at least $3/\sqrt{33}$ native units, or more than $31.98$ pixels. Both margins exceed the two-pixel comparison allowance. This separates a robust interior judgment from the exact singleton judgment.

The source's changed centers invalidate the common-center signed-square identity, while its unequal matrices invalidate the common affine metric reduction to two circles. The required straight native path is preserved by the ordinary conic overlay. The changed demanded evidence is a complete continuum of parameters with an isolated member, not merely another selected command or a reflected pair. The native overlay wins the interpolation requirement. The factored symbolic answer wins exact full-set certification. Charge two endpoint selections, retained endpoint IDs, exact parameter access, two evaluations for an equality query, and factorization or quadratic root solving plus interval intersection for the complete set. The renderer receives no credit for a GUI interval solver it does not implement.

The complete source, frozen certificate, selection chronology, and standalone verifier are `independent-third-source.json`, `independent-third-compiled.json`, `independent-third-selection.json`, and `independent-third-verify.py`. The verifier imports neither the compiler nor the renderer and derives the complete set from the source polynomials.

## 8. Strong alternatives and an honest cost comparison

The construction is not justified by making another view hard to use. Every baseline receives the same source laws, source-ID selector, persistent selection, available text readout, and legal domain. Automatic ID propagation is already permitted. A simultaneous pair shares the 600 × 600 plot allowance; a tabbed pair may instead use one full-sized plot at a time and pay its actual switch.

### 8.1 Faithful depictions with both readings

The native $(x,y)$ plane can overlay **both** source conics $q_1=R$ and $q_2=C$, shade their joint permitted region, and mark the selected native command once. It answers the joint threshold query geometrically without cross-view matching or a pointwise solver.

An $A_1$-faithful plane is another strong baseline. Choose $L_1^TL_1=A_1$ and plot $y=L_1(p-h_1)$. Then $q_1$'s boundary is a circle and $q_2$'s is its exact pulled-back ellipse. Both appear on the same point. The analogous $A_2$-faithful plane exchanges the roles. These affine depictions preserve native straight blends and can win the interpolation task. Nothing requires a faithful portrayal of one law to omit the other law's contours.

The signed-square figure's proved property is narrower: both readers are piecewise affine in one bijective plane, using the minimum four regions in the stated class. A conic overlay does not have that property, but it can still be a better depiction for the specified reader and query. The delivered first-metric baseline draws the first circle and the second conic together. The illustrated linked layouts are not claimed to optimize rotation, scale, or panel allocation over every permitted layout. No empirical speed advantage or overall display-optimality claim follows from the theorem.

![Strong faithful baseline: both conics and one common selected command](figures/joint-main-first-metric.png)

### 8.2 Operation and evidence accounting

The entries below describe available operations, not measured completion times. Where a shaded intersection replaces two explicit side tests, give the same convenience to the faithful overlay.

| Method | Locating and binding a named selection | Joint reading | Switching and retained evidence | Exact native answer / local blend |
|---|---|---|---|---|
| Signed-square plane | One source-ID selection; one marked position; system retains ID | Two boundary-side tests and conjunction, or one intersection-region membership test | No mandatory switch; first Boolean can be retained mentally or externally | ID readback is direct. Coordinate-only inverse uses two signed square roots and a matrix multiplication. Native blend requires the derived curve; demonstrated detail view adds one action |
| Native or one-metric conic overlay | Same selector; one marked position | Both conics, with the same joint-region option | No mandatory switch; same conjunction requirement | Native coordinate readback is direct or affine. Native blend is straight |
| Simultaneous ordinary linked metric views | One selection automatically highlights two positions; no repeated identity search | One boundary test in each panel, then conjunction | Two marked locations; first result retained until the second, or pinned beside it | Same exact source readback; less area per plot under the stated simultaneous allowance |
| Tabbed ordinary linked views | One selection automatically follows the source ID | One test before and one after switching | One forward switch; system retains ID; one Boolean or pinned verdict carries first evidence | Full-size plot each time; can win when switching is cheap |
| Pointwise exact key | One lookup of a row $(\text{ID},p,q_1,q_2)$ | Two numeric comparisons and conjunction | One row; no graphical switch | Complete and potentially simplest for one selected known command. A continuously variable blend requires evaluation or an additional formula |
| Direct symbolic work | Enter or retain the exact native command, or the exact anonymous observation pair | Evaluate both polynomials, or solve their joint inverse; compare exact results | No graphical switch; arithmetic state must be retained | Complete. It can win for small expressions, exact boundary cases, or one anonymous query |

A named selection already supplies its native coordinates through the source record. It would be unfair to charge the signed-square inverse to that figure while allowing the key to use the record, or to deny the key to the linked views. The inverse matters when exact plotted coordinates or anonymous observation pairs are the access path. Similarly, the circle-intersection arithmetic computes exact coordinates for the fresh case; the visible circles supply the common positions and ambiguity. Neither activity is free.

For a generic exact native vector, evaluating a quadratic in two variables requires computing its terms and combining them; the provided symbolic program does this directly. A human-operation ranking depends on which terms, products, radicals, source tables, and readout assistance the reader already has. There is no asserted scalar cost score that conceals those choices.

For the fresh source, both circle equations already fit one common metric. The ordinary two-anchor plane is the derived answer and the simple baseline simultaneously. For a single named main-source command with an exact row available, the row can win. For the native blend, the affine conic overlay avoids the nonlinear correction. These outcomes are permitted conclusions of the principle.

The multiple-view comparison follows the explicit coordination and attention/resource concerns discussed by Baldonado, Woodruff, and Kuchinsky [S2]; this report makes its own operation accounting and does not infer numerical human costs from that paper.

## 9. Controls, limits, and what a resource change restores

The grouping control has classes $\{A,B\},\{C,D\}$ and replacement classes $\{A,C\},\{B,D\}$. The first and third intersect at $A$, and neither is a subset of the other. A laminar family cannot equal all four classes. This rules out that one exact laminar-family interpretation, not the use of some enclosing regions in a larger design. Retaining both incidence relations or following a source-defined replacement edge repairs the relevant loss; declaring a different replacement changes the answer. This control is not offered as the main invention.

The marginal-binding control can be written as two possible source relations:

\[
\mathcal R_+=\{(0,0),(1,1)\},\qquad
\mathcal R_-=\{(0,1),(1,0)\}.
\]

They have identical separate marginals but disagree on whether $(0,0)$ is a permitted joint pair. No arrangement driven only by the marginals determines the lost pairing. Source pairing information, or a precise set of possible pairings, is necessary. The fresh anonymous example applies the same discipline to observation provenance.

The main impossibilities and their attainable repairs are therefore distinct:

| Obstruction under stated assumptions | Exact reason | Justified change and restored reading |
|---|---|---|
| Both main readings literal as fixed-anchor squared radii while all native selections have distinct planar positions | Four native states in one joint fibre; two circles permit at most two positions; coincident anchors force a false dependence | Replace radial readings with the derived four-region contours; both values and exact native identity are retained |
| Both main readings globally affine in one injective plane | Independent reader rows would make position a function of the two values, merging each four-state fibre | Permit four affine-reader regions, or add enough identifying labels/state; the signed construction attains four regions |
| Unique fresh native state from the supplied two observations | Two native states give exactly the same input observations | Return both states; a new source-side sign observation selects one |
| Exact decisions for every continuous state from positive-error pixels alone | Every boundary has states with arbitrarily small opposite slacks | Return the uncertainty preimage; use exact source access or more precision for a qualified decision |
| Native affine blend interpreted as a straight chord after signed squaring | $F((1-t)p+tr)\ne(1-t)F(p)+tF(r)$ in the demonstrated case | Draw the derived native-operation curve, or use an affine baseline; the actual command and both readings are restored |

No assertion is made that the reader can search an arbitrarily large finite source list in constant time, identify arbitrary real coordinates from pixels, or infer provenance from visual similarity. Full source information is retained by the signed map, but some native relations require the displayed inverse or transported operation instead of their usual Euclidean reading.

## 10. Executable evidence and completion

The accompanying package supplies complete Python source, the offline HTML template, three exact worked source files, compiled coordinate certificates, independent selection procedures and records, static SVG/PNG figures, ordinary comparison figures, a build script, and independent verifiers. There are no user-completed functions or omitted coefficients.

`compile.py` derives the coordinates without query thresholds or a selected source ID. `render.py` applies later queries to the fixed coordinates, draws both level families, retains source selections across modes, draws native blends from their exact formula, and computes the applicable anonymous inverse. The HTML uses exact rational arithmetic for source query comparisons; numeric coordinates serve drawing and explicitly conditional physical margins. `verify.py` recomputes the relevant identities from source coefficients without importing the compiler or renderer.

The verification covers the two primary source pairs, simultaneous diagonal identities, every named main-source inverse, the four equal-value branches, the post-construction witness and independent necessity of both predicates, the complete native-blend interval and incorrect chord interval, both fresh native candidates, the extra observation, the joint exclusion, degenerate circle cases, and the stated physical margins. A separate verifier checks the independently chosen third source, complete parameter set, isolated feasible state, and robust interior witness. Browser-script checks exercise initial rendering and mode/query changes; SVGs are also rendered and visually inspected. Exact mathematical checks and implementation checks are reported separately in the verification records.

Reproduction commands and the precise executable interface appear in `README.md`. The runtime used for the mathematical checks is Python 3.12 with SymPy 1.14.0; the dependency is pinned. SymPy's official matrix documentation is [S3]. The figures and their local source links are included together in the ZIP.

| Requirement in the attached brief | Resolution |
|---|---|
| Precise subject, two readings, selection, joint answer, resources | Section 1 and the exact source JSON files |
| Start without supplied geometry, discard list, correspondence, or correction key | Source-only compilation; source-derived centers, modes, inverse branches, and operation images |
| Derive an incompatibility and construct a joint resolution | Sections 3–4: radial obstruction, signed-square map, four-region proof, both contours on one pin |
| Recover a common native answer after construction | Main selected witness; independently chosen fresh two-state set and empty set |
| Explain a local literal failure with a warranted reading | Section 5: incorrect chord, correct native curve, exact interval, charged detail view |
| Obtain consequential binding from the source | Source IDs for named commands; same-state provenance and complete inverse set for anonymous readings |
| Transfer beyond new coefficients | Section 7: changed metric/center compatibility and anonymous binding; Section 7.6 adds independently chosen source and use, native conics, and an isolated feasible path parameter |
| Compare strong faithful, linked, symbolic, and exact-key alternatives | Section 8; both-conic overlays and properly linked selections are explicitly admitted |
| Allow the simple option to win | Common-metric case, one-row named query, and affine blend baseline |
| Use the same assumptions in impossibilities and identify repairs | Sections 3, 6, 7.3, and 9 |
| Supply a construction beyond chart-catalogue selection | Derived inverse branches determine signed coordinates, seams, exact inverse, and native-operation curve |

All obligations in the attached request are addressed by the construction, proofs, qualified physical outcomes, comparisons, and runnable artifacts. The bounded scope is explicit; no unperformed human experiment is needed to establish these mathematical claims, and none is claimed.

## Sources and project context

- **[S1]** LAPACK Users' Guide, [Generalized Symmetric Definite Eigenproblems](https://netlib.org/lapack/lug/node54.html). Mathematical resource for the generalized-eigenproblem reduction; the actual identities used here are proved and checked directly.
- **[S2]** Michelle Q. Wang Baldonado, Allison Woodruff, and Allan Kuchinsky, *Guidelines for Using Multiple Views in Information Visualization*, AVI 2000, DOI [10.1145/345513.345271](https://doi.org/10.1145/345513.345271). [Author-uploaded text](https://www.researchgate.net/publication/2635114_Guidelines_for_Using_Multiple_Views_in_Information_Visualization). Context for coordination and resource accounting, not evidence of this construction's performance.
- **[S3]** SymPy, [Matrices documentation](https://docs.sympy.org/latest/modules/matrices/matrices.html). The delivered verifier and compiler record the actual runtime version.
- **[P1]** DiagramaticMaximaliism, [Models and linked views, commit 28d9e1b](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/28d9e1b/docs/toolkit/models-and-linked-views.md). Existing joint-witness and linked-view context; this response adds an explicit geometric construction from joint inverse branches.
- **[P2]** DiagramaticMaximaliism, [Diagram quality, commit 28d9e1b](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/28d9e1b/docs/domain-problems/diagram-quality.md). Context for invited readings and their native validity.
- **[P3]** [Earlier Q195 executable, commit 28d9e1b](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/28d9e1b/docs/research/responses/pending/Q195-executable.zip). The present construction gives both source laws a simultaneous geometric reading and explicitly audits the nonlinear native-operation cost.
