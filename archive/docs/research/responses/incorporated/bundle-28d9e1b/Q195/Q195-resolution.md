# Q195 resolution: derive the metric to sacrifice from the reading to preserve

## Result and scope

There is a constructive answer for planar sources with a rational quadratic displacement law. The method receives native coordinates, the law, the required comparisons, and a physical allowance. It derives a change of coordinates, proves which native geometric readings that change preserves, generates a figure, and supplies a selection-specific correction for native lengths. Neither a distortion nor a list of expendable features is an input.

The principal example is stronger than a successful layout: two required equalities in its finite source force the derived metric, up to rotation and uniform scaling, within the affine drawing class. Native proportional lengths are incompatible with those equalities. The physical calculation then proves that the new metric makes all the displayed task comparisons resolvable under the declared observation model.

A second source was supplied independently after the synthesis implementation was fixed. A reader comparison was selected after its figure was constructed. It succeeds with an exact native witness and reverses the tempting native-length comparison. The same run detects another comparison that its physical geometry does not certify and directs the reader to the exact local evidence.

This is a complete construction for the stated class, not a universal method for all mathematical laws or an empirical claim about what people notice. The final sections give the applicability tests, conflicting-use cases, and a reason a total unrestricted discovery procedure cannot exist. All numerical claims below are reproducible with the accompanying standard-library Python implementation and independent verifier.

## 1. Input, required use, and supplied design resources

A source consists of:

- A finite set of distinct names, each assigned a point of the native plane, with rational coordinates.
- The native Euclidean metric, incidence, and affine structure.
- A rational symmetric matrix \(Q\), specifying the displacement cost
  \[
  C(p,r)=q(r-p),\qquad q(v)=v^{\mathsf T}Qv.
  \]
- A requirement that, after construction, the reader may choose any two named displacements and determine which cost is greater, or whether they are equal. The reader must also recover their native displacement vectors and a checkable reason for the comparison.

This cost can be the strain energy of a displacement from an explicitly reset reference. It is **not** asserted to equal the difference between two state potentials: \(q(r-p)\) and \(q(r)-q(p)\) are different formulas. No empirical mechanical claim is needed; the displayed subject is the exact declared model.

The positive construction applies when \(Q\) is positive definite. Its applicability is decidable directly from the coefficients. For
\[
Q=\begin{pmatrix}a&b\\b&c\end{pmatrix},
\]
the test is \(a>0\) and \(ac-b^2>0\).

The supplied design resources are a plane, labeled points, straight segments, ordinary Cartesian calibration marks, exact textual keys, and a length-comparison operation. The initial coordinate ansatz is an unknown affine map. No parameter of that map is supplied. The renderer receives already derived screen coordinates and labels; it neither factors \(Q\) nor selects the distortion.

These are consequential choices. Euclidean length is an offered reading operation; affine maps preserve affine relations by construction; an exact textual key is an offered second reading. The method does not claim to discover those primitives from nothing. It does discover which native metric must be abandoned, the entire replacement metric, its scale, its inverse, and the comparisons that need correction. A finite list of named templates such as “use a shear” or “magnify this cluster” is absent.

For both worked sources, the diagram allowance is 540 by 360 pixels, with 40-pixel margins for marks and labels. The exact coordinate key, legend, and selection controls accompany either geometric view. A native baseline receives the same allowance and may use its diagram rectangle for insets, tables, or serial views. No time deadline or empirical speed advantage is assumed. Navigation and supplementary views are admitted explicitly in Section 8.

The conditional observation model allows a total localization error of at most \(\eta=1\) pixel for each endpoint, including numerical rendering error. Distinct named points should remain separated by at least 12 pixels after that error. This is a specified device/reader condition, not a measured human threshold. Resizing a delivered image changes the premise; the interactive examples keep the diagram at 540 by 360 CSS pixels rather than shrinking it.

## 2. Deriving the graphical device

### 2.1 The comparison law determines a metric

Let an unknown affine drawing have linear part \(L\). Its squared segment length is
\[
v^{\mathsf T}Bv,\qquad B=L^{\mathsf T}L.
\]
Require its length ordering, including equality, to agree with the ordering of \(q(v)\) for every displacement allowed by the quadratic law.

Every vector on the ellipsoid \(q(v)=1\) must then have the same squared depicted length, say \(\lambda\). Since a nonzero displacement must have nonzero depicted length, \(\lambda>0\). This is an ideal geometric statement; a finite physical drawing cannot resolve every displacement in the continuous plane. For nonzero \(v\), apply the equality to \(v/\sqrt{q(v)}\) and use homogeneity:
\[
v^{\mathsf T}Bv=\lambda q(v).
\]
Equality of quadratic forms gives
\[
\boxed{L^{\mathsf T}L=\lambda Q.}
\tag{1}
\]

Conversely, (1) preserves every such comparison. Thus even an ordering brief, rather than an exact numerical-distance brief, determines the metric up to a positive scale in this class.

For a finite set of selected displacements alone, the conclusion need not hold: several different metrics can preserve a finite list of inequalities. The implementation does not confuse that weaker problem with the law-level theorem. It separately checks whether equalities in the supplied finite source already force (1); the main example does, and the fresh example does not.

The affine ansatz can also be justified by a stronger reading requirement. Suppose an arbitrary map \(f:\mathbb R^2\to\mathbb R^2\) satisfies
\[
\|f(x)-f(y)\|^2=q(x-y)
\]
for all states. After transforming the source by any square root of \(Q\) and subtracting \(f(0)\), polarization gives a map \(g\) with
\(\langle g(u),g(v)\rangle=\langle u,v\rangle\).
The two vectors \(g(e_1),g(e_2)\) are an orthonormal basis, and the two scalar products with that basis determine every \(g(u)\). Hence \(g\) is linear and orthogonal. Therefore \(f\) is an affine isometry of the derived metric. This extension concerns exact distances on the whole plane, not arbitrary finite ordinal drawings.

### 2.2 Completing the square constructs the coordinates

Set
\[
t=b/a,\qquad d=c-b^2/a>0.
\]
Then
\[
q(x,y)=a(x+ty)^2+dy^2.
\]
Draw each native point at mathematical coordinates
\[
\boxed{u=\sqrt a\,(x+ty),\qquad v=\sqrt d\,y.}
\tag{2}
\]
For every pair of source points,
\[
C(p,r)=(\Delta u)^2+(\Delta v)^2.
\tag{3}
\]
The algorithm obtains (2) by coefficient arithmetic. It does not receive “shear,” “rotate,” or “compress the long direction” as an instruction. Irrational square roots are kept as exact algebraic expressions for semantics and enclosed by rational intervals for drawing.

Translation centers the resulting points. The program chooses the largest permitted scale increment fitting the coordinate bounds in the available rectangle; if one whole increment does not fit, it uses the exact fitting scale. This is a defined, reproducible layout policy. It is not asserted to optimize all rotations, lettering conventions, or possible graphical languages.

### 2.3 The source identifies the sacrifice

Keeping native Euclidean lengths proportional requires
\[
L^{\mathsf T}L=\mu I\quad(\mu>0).
\tag{4}
\]
Equations (1) and (4) are compatible exactly when \(Q\) is a positive scalar multiple of \(I\). Otherwise the requested direct cost reading conflicts with direct native metric fidelity.

This incompatibility is the decision certificate. Native proportional lengths are not put on an advance list of dispensable features. Their defining equations are compared with the task equations and found incompatible. The method retains the native values through an inverse/key and changes what direct geometric length means.

## 3. Which distinctions are required, and which readings survive?

For the cost-comparison part alone, a displacement is distinguished by its value of \(q\): cost equality is \(v\sim w\) iff \(q(v)=q(w)\). The additional native-witness requirement retains distinctions between different vectors even when their costs agree. It would also be incorrect to merge equally costly states in the point drawing, because the reader can choose **pairs** of states after construction.

With three noncollinear named anchors, full cost-distance profiles distinguish every point. Indeed, if \(p\) and \(r\) have equal cost distances to each anchor \(a_i\), subtracting the equations for two anchors gives
\[
(a_i-a_j)^{\mathsf T}Q(p-r)=0.
\]
Two independent anchor differences imply \(Q(p-r)=0\). Positive definiteness then gives \(p=r\). Thus the promised pairwise use can forbid a quotient of the named states even though many individual displacements have equal cost.

In the main source, \(B\) and \(C\) both have cost 1 from \(A\). Merging them would lose the distinction
\(C(B,D)=2\), \(C(C,D)=4\). A chart recording only each state's cost from \(A\) therefore fails the post-construction query requirement.

The inverse of (2) is
\[
y=v/\sqrt d,\qquad x=u/\sqrt a-t\,v/\sqrt d.
\tag{5}
\]
Consequently no native coordinate or named-state identity is lost in the positive-definite construction. What changes is the validity of direct geometric readings.

| Reading on the derived mathematical plane | Warrant |
|---|---|
| Equality of named positions | Preserved, because the map is invertible. |
| Incidence, collinearity, betweenness, parallelism | Preserved by the affine map. |
| Affine combinations and directed ratios on a line | Preserved. |
| Ratios of signed areas | Preserved; all signed areas have the same determinant multiplier. |
| Displacement-cost ordering | Exactly the ordering of depicted lengths. |
| Ratio of displacement costs | The **square** of the depicted length ratio. |
| Native length or ratio between arbitrary directions | Requires the inverse metric in Section 6. |
| Native angles and perpendicularity | Require the inverse metric; ordinary screen angles do not generally suffice. |

“Recognizable” here means retained names and these specified relations. Recognition by people is not inferred from invertibility.

## 4. Main source and its derived figure

The source law is
\[
q(x,y)=(x-3y)^2+(y/100)^2,
\qquad
Q=\begin{pmatrix}1&-3\\-3&90001/10000\end{pmatrix}.
\tag{6}
\]
It describes a large penalty for departure from \(x=3y\) and a smaller, positive penalty along that direction. Both penalties are genuine source structure.

| Name | Native \((x,y)\) | Derived \((u,v)\) |
|---|---:|---:|
| A | (0, 0) | (0, 0) |
| B | (1, 0) | (1, 0) |
| C | (300, 100) | (0, 1) |
| D | (302, 100) | (2, 1) |
| E | (600, 200) | (0, 2) |
| F | (601, 200) | (1, 2) |
| G | (900, 300) | (0, 3) |
| H | (903, 300) | (3, 3) |

The table's final column is an output. Completing the square gives
\[
M=\begin{pmatrix}1&-3\\0&1/100\end{pmatrix},
\quad
(u,v)=M(x,y),
\quad
M^{\mathsf T}M=Q.
\tag{7}
\]
The generated scale is 93 pixels per derived coordinate unit. Pixel coordinates are
\[
X=270+93(u-3/2),\qquad
Y=180-93(v-3/2).
\]
The reversal in the pixel vertical coordinate is the usual Cartesian drawing convention; all metric formulas below use mathematical \((u,v)\) coordinates.

The figure is `main/evidence.svg`, with a PNG copy and an interactive version in `main/viewer.html`. The two indicated displacements are a selection on the completed coordinate drawing, not edges prescribed to the synthesizer.

![Derived cost geometry and local native witness](main/evidence.png)

This first source is a deliberate demonstrator with simple output coordinates. It is not presented as a blind empirical discovery. Section 7 supplies the independently chosen transfer source.

### The finite source itself forces the change

Let \(r=B-A=(1,0)\), \(s=C-A=(300,100)\), and \(P=[r\ s]\). Write
\(K=P^{\mathsf T}L^{\mathsf T}LP\)
for an unknown affine drawing.

The source requires
\[
q(B-A)=q(C-A)=1.
\]
If equality is to be a direct length reading, then \(K_{11}=K_{22}\). It also requires
\[
q(D-A)=q(E-B)=5.
\]
These two vectors are \(2r+s\) and \(-r+2s\). Equality of their squared depicted lengths gives
\[
3(K_{11}-K_{22})+8K_{12}=0.
\]
Therefore \(K_{12}=0\), so \(K=\lambda I\) and
\[
L^{\mathsf T}L=\lambda P^{-\mathsf T}P^{-1}=\lambda Q.
\]
Nonzero separation implies \(\lambda>0\). Thus these two finite equalities already force (7), up to rotation and a uniform scale. The executable discovers a rank-two set of linear constraints on the three entries of the unknown Gram matrix; it records the two equality witnesses in its certificate.

## 5. Why the sacrifice helps at the stated resolution

### 5.1 A bound covering every faithful similarity

The native diameter is
\[
|AH|=\sqrt{903^2+300^2}=\sqrt{905409}.
\]
Any single-scale faithful drawing placing all eight points in a 540 by 360 rectangle has scale at most
\[
\sigma\le
\frac{\sqrt{540^2+360^2}}{\sqrt{905409}}
=\sqrt{\frac{46800}{100601}}
<0.683.
\tag{8}
\]
This bound allows arbitrary rotation and translation. The native unit gaps \(AB\) and \(EF\) therefore have displayed separations below 0.683 pixels. They cannot satisfy the 12-pixel resolved-center requirement. Moving their **labels** apart is permitted and useful, but does not enlarge the source-position separation.

In the derived chart the minimum center separation is 93 pixels. Under the one-pixel endpoint-error bound, the separation remains at least 91 pixels. The complete native extent still has a readable answer in the exact key; it has ceased to be proportional to the derived chart's ordinary lengths.

### 5.2 Comparing costs needs a stronger check than separating points

If each endpoint has localization error at most \(\eta\), the triangle inequality bounds the error in a measured segment length by \(2\eta\). The error in a difference of two measured lengths is at most \(4\eta\). Thus a strict order is certified whenever
\[
s\,|\sqrt{e_1}-\sqrt{e_2}|>4\eta,
\tag{9}
\]
where \(e_i\) are the native costs and \(s\) is the drawing scale.

The main source's possible costs are
\[
0,1,2,4,5,8,9,10,13,18.
\]
The minimum unequal depicted-length gap is
\[
g=93(\sqrt{10}-3)>15.0918\text{ pixels}.
\tag{10}
\]
Hence every strict cost ordering is safe under (9).

Exact equality deserves a separate argument. Over a continuous source family, small unequal lengths cannot be distinguished from equality at fixed positive resolution. Here the named source has a finite, certified cost catalogue. Equal ideal lengths can differ observationally by at most 4 pixels; unequal lengths differ observationally by at least \(g-4>11.0918\) pixels. A threshold strictly between 4 and \(g-4\), for example 7.5 pixels, separates the two cases. The program uses half a certified lower bound on \(g\).

Alternatively, the calibrated integer grid supplies an exact arithmetic witness: count the two coordinate differences and add their squares. Neither argument treats approximate visual equality as universally exact.

There are 28 unordered nonzero named segments and 784 ordered comparisons between them. Independent verification checks 668 strict comparisons and 116 equalities. All 784 satisfy the finite-catalogue guarantee. These are mathematical counts, not observed reader successes.

Reversing a segment negates its native witness and leaves its cost unchanged. A zero displacement is determined by identical endpoints and has cost zero. These cases therefore require no new nonzero-segment comparisons; zero is also included in the certified finite catalogue.

## 6. A native witness and a local correction for the tempting inference

Choose \(B\to E\) and \(A\to D\) on the completed figure.

| Quantity | \(B\to E\) | \(A\to D\) |
|---|---:|---:|
| Derived displacement | \((-1,2)\) | \((2,1)\) |
| Cost read from squared length | \(1+4=5\) | \(4+1=5\) |
| Native displacement from the inverse | \((599,200)\) | \((302,100)\) |
| Native squared length | 398801 | 101204 |

The two grid triangles supply the cost-equality reason. Equation (5) recovers the two native vectors. Substitution in (6) independently checks their costs.

The tempting inference “the native lengths are equal” is false. Its failure is shown next to this exact selection in the generated figure and interactive readout. It is not relegated to a general schematic warning.

### Derive the correction, including cases where a comparison survives

For mathematical chart displacement \(z=M\Delta p\), define
\[
H=M^{-\mathsf T}M^{-1}.
\]
Then
\[
\boxed{\|\Delta p\|^2=z^{\mathsf T}Hz.}
\tag{11}
\]
For the main source,
\[
M^{-1}=\begin{pmatrix}1&300\\0&100\end{pmatrix},
\qquad
H=\begin{pmatrix}1&300\\300&100000\end{pmatrix}.
\]
Thus the local native ruler is
\[
\|\Delta p\|^2=(\Delta u+300\Delta v)^2+(100\Delta v)^2.
\tag{12}
\]
For screen differences \((\Delta X,\Delta Y)\), first use
\(z=(\Delta X,-\Delta Y)/93\).

For a nonzero segment, its directional conversion factor is
\[
k(z)=\sqrt{\frac{z^{\mathsf T}Hz}{z^{\mathsf T}z}}.
\]
For two nonzero segments, the depicted length ratio equals the native length ratio exactly when their conversion factors agree. Parallel directions suffice, but are not necessary. An individual ordering can also happen to agree when the factors differ. The local checker therefore tests two distinct statements:

1. Does this particular ordering agree with the native ordering?
2. Does this particular length ratio equal the native ratio?

The first is the equality of two signs. The second is checked exactly by cross multiplication: if \(E_i\) are costs and \(N_i\) native squared lengths, test \(N_1E_2=N_2E_1\). Zero segments have explicit separate handling. The readout gives both native vectors and values, so a reader can verify the verdict without trusting an unexplained badge.

For native angles, the same correction gives the native scalar product \(z^{\mathsf T}Hw\). For native areas, the correction is simpler: \(\det M=1/100\), so mathematical chart area is native area divided by 100. All area ratios already remain valid.

## 7. Transfer to an independently supplied source

The method and core implementation were fixed before an independent agent supplied this law:
\[
Q'=\begin{pmatrix}17&7\\7&3\end{pmatrix},\qquad \det Q'=2>0.
\]

| Name | Native coordinates |
|---|---:|
| u7 | \((3/4,1)\) |
| p4 | \((0,3/2)\) |
| r9 | \((-13/3,-13/4)\) |
| c2 | \((-5/3,3)\) |
| m5 | \((8/3,9/2)\) |
| v1 | \((-2,-4/3)\) |
| h8 | \((-13/3,-13/2)\) |

The generator received no preferred transformation. It derived
\[
q'(x,y)=17\left(x+\frac7{17}y\right)^2+\frac2{17}y^2,
\]
and therefore
\[
u=\sqrt{17}\left(x+\frac7{17}y\right),
\qquad v=\sqrt{2/17}\,y.
\]
The resulting scale is 9. The smallest center separation is 20.25 pixels, or at least 18.25 after endpoint error, meeting the required 12 pixels.

The final comparison was chosen only after the constructed certificate was fixed. The independent selection procedure chose
\[
c2\to u7\quad\text{versus}\quad h8\to r9.
\]
Their native displacement witnesses are
\[
v_1=(29/12,-2),\qquad v_2=(0,13/4).
\]
The figure gives longer depicted length to the first. Exact readback gives
\[
q'(v_1)=6281/144,
\quad q'(v_2)=507/16,
\quad q'(v_1)-q'(v_2)=859/72>0.
\]
The ideal screen lengths differ by more than 8.7770 pixels, exceeding \(4\eta=4\). Thus this strict cost comparison has the required physical margin.

The tempting native reading reverses:
\[
\|v_1\|^2=1417/144,
\quad \|v_2\|^2=169/16,
\quad \|v_1\|^2-\|v_2\|^2=-13/18<0.
\]
The local readout states that the longer cost-chart segment is the shorter native displacement and provides both vectors as evidence.

![Independent source: cost order and native length order reverse](fresh/evidence.png)

### A correctly qualified reading on the same new source

Point separation does not imply that every segment-length comparison is resolved. The costs for \(p4\to v1\) and \(r9\to v1\) are \(2057/12\) and \(2659/16\). Their depicted lengths differ by approximately 1.81121 pixels. The sufficient margin test fails. The interactive figure gives exact evidence for this selection rather than certifying it from ordinary length comparison.

Of 420 strict ordered comparisons between the 21 nonzero segments, 418 pass the margin test. The two failures are the two orders of this one comparison. The program does not assert the global equality catalogue guarantee for this figure. It also does not claim that failure of its sufficient test rules out every possible reader operation.

One explicit additional resource repairs the complete catalogue reading: multiply the entire diagram dimensions and scale by five, retaining the one-pixel endpoint-error bound. The minimum gap becomes greater than 9.056 pixels, which exceeds \(8\eta\). Alternatively, retaining the existing figure and providing the exact selected-segment calculation resolves every query without a geometric-equality claim. The implemented viewer supplies that calculation.

The independent source, frozen implementation/certificate, selected query, and exact expected answer are retained in the package. This is a transfer check within quadratic laws. Candidate comparisons were explored by the independent agent before the final selection, and the final selection depended on the generated certificate hash. It is not a preregistered human experiment or evidence of domain-general autonomous discovery.

## 8. Strongest honest baselines

The result is a strict improvement in a specified **direct reading**, not in every possible display-plus-computation system.

| Baseline under the same allowance | What it can warrant | Comparison with the result |
|---|---|---|
| Any single native similarity, including the best rotation | Native length and angle readings; source labels and exact key | Bound (8) prevents resolved centers for the main short gaps. More fundamentally, ordinary length cannot realize all required cost comparisons when \(Q\not\propto I\). |
| Native drawing with separated labels and leaders | Names and exact coordinate lookup, even when points are unresolved | A valid baseline. It recovers the task by symbolic work; leader lengths do not become native distances or displacement costs. |
| Native drawing with pan/zoom or honest local insets | Resolved native detail in selected regions, with calibrated scales | A valid baseline. Opening a view costs an action; comparing different scales requires their conversion. Zoom retains the native metric and does not itself solve the incompatible cost-length semantics. |
| Native coordinate table plus the cost law | Exact native vectors and costs for every selection | Succeeds without distorted geometry. For the main law, subtract endpoints, form \(\Delta x-3\Delta y\) and \(\Delta y/100\), square, and add. No speed disadvantage is inferred. |
| A precomputed table of all 28 main-source segment costs | Exact two-lookups-and-compare answers | The generated `main/cost-table.svg` fits the same 540 by 360 allowance and can beat a geometric reading under a lookup-based operation model. A coordinate key and the law supply native witnesses. A full pair table stores n(n−1)/2 values for n states, while the chart assigns two coordinates per state. |
| Native overview plus the derived cost view | Both native context and the new direct cost reading | Can match the proposed reading whenever both views fit, or after switching views. There is no strict-dominance claim against a baseline allowed to include the same derived chart. |
| A designer who chooses the same factorization manually | Exactly the same mathematical and physical guarantees | Ties the generated chart. The contribution is the derivation/checking procedure and its conflict certificate, not a claim that automation outperforms that designer. |

The exact key makes the complete presentation information-preserving. Calling every information-preserving key “full fidelity” would erase the distinction the question asks about. Here full **geometric** fidelity means that ordinary geometric operations retain their native meanings. The explicit lost operation is direct native Euclidean length across arbitrary directions.

A source-preserving symbolic supplement is not prohibited to manufacture a win. With eight states, the task can be solved completely by a cost table. What the constructed figure additionally offers is one geometry realizing every pairwise cost and a uniform inverse, with linear many state marks. No empirical preference or elapsed-time advantage is claimed.

LineDrive is a relevant authored baseline: its published method selects length, angle and shape generalizations based on design research, then searches the resulting layout space. Draco formalizes supplied visualization knowledge as constraints. These establish useful comparison points, but do not by themselves supply the source-law conflict and metric-necessity derivation given here. [Agrawala and Stolte 2001](https://graphics.stanford.edu/papers/routemaps/) · [Draco](https://idl.uw.edu/draco/)

## 9. Changing the use, and cases where sacrifice cannot improve it

### Same source, native-distance use

Keep all eight points and the original law. Change the task to calibrated native Euclidean lengths and their comparisons. The required squared-length form is now \(I\), so the same derivation selects a similarity of the native plane. The three pairwise distances among the noncollinear points A, B and C already determine this metric up to a common scale in the affine class. The generated `native.svg` and the viewer's Native geometry mode supply this view.

For the earlier selected pair, this reading must rank \(B\to E\) above \(A\to D\), whereas the cost reading makes them equal. One unqualified length comparison cannot simultaneously mean both. Equations (1) and (4) prove the general obstruction. The available resolutions are to retain two calibrated views, or keep one view and use its local metric correction. The viewer implements both views and the correction.

Returning to a faithful native view does not magically repair insufficient pixels. The main-source bound still applies. When native detail is the priority, local zoom/insets, additional space, greater precision, or exact keys are justified additional resources. No distortion preserving all native length comparisons can evade the similarity obstruction in this drawing class.

### Scalar law: no useful metric sacrifice

If \(Q=cI\) with \(c>0\), the synthesized map is already a similarity. Native length comparisons and cost comparisons agree; cost ratios are the squares of native length ratios. Under the law-level affine length contract, no different native metric improves the reading while preserving that contract. If a scalar-law source is physically unresolved, the missing resource is display capacity or a second reading. A merely finite ordinal brief can admit other distortions preserving just its listed rankings; no no-gain theorem is asserted for that weaker brief.

### Rank-deficient law: derive a quotient and its required supplement

For
\[
Q=\begin{pmatrix}4&-6\\-6&9\end{pmatrix},\qquad q(x,y)=(2x-3y)^2,
\]
the source derives a one-dimensional chart \(u=2x-3y\) and kernel \(\operatorname{span}(3,2)\). States differing by a kernel vector have zero cost distance. Any exact squared-distance drawing must place them at the same chart coordinate.

If the task still requires distinct native identities and native vectors, use one mark for each distinct \(u\) value and attach its list of names and exact native coordinates. Selecting a name recovers its native state. That selector is an additional resource forced by zero cost between distinct states, not an arbitrary stylistic choice. Without a bounded native domain, a single chart displacement has no finite upper bound on native Euclidean length: add an arbitrarily large kernel vector without changing its cost coordinate.

More generally, for positive-semidefinite \(Q\), the derived equivalence is precisely
\(p\sim r\iff p-r\in\ker Q\).
This is the quotient that cost distances require. The positive-definite example has trivial kernel, so it calls for distortion without point identification.

### Indefinite law: change the reading operation

For
\[
Q=\begin{pmatrix}1&2\\2&1\end{pmatrix},
\]
one has \(q(1,-1)=-2\). No unsigned Euclidean squared length can equal this law. A constructive alternative is
\[
q(x,y)=\frac32(x+y)^2-\frac12(x-y)^2.
\]
Draw the two coordinates on two calibrated axes and subtract the two squared readings. The extra subtraction and sign are essential new reading resources. The implementation reports the obstruction and a negative witness rather than silently claiming that its positive-definite chart applies.

## 10. The supplied four-point control

Take \(W=540\), a 12-pixel separation requirement, and \(\varepsilon=1/1000\). A faithful single-scale drawing of \(0,\varepsilon,2\varepsilon,1\) has short gaps at most 0.54 pixels.

For the short-gap task, a piecewise-linear chart can map these points to \(0,40,80,540\). The two short gaps become equally long and resolved. This changes the scale factor from 40000 pixels per native unit on the first interval to \(460/(998/1000)\) on the second interval.

The native long-to-combined-short ratio is
\[
\frac{1-2\varepsilon}{2\varepsilon}=499,
\]
while the depicted ratio is \(460/80=5.75\). The native proposition “the long gap is at least 100 times the combined short gaps” is true; its direct depicted-length analogue is false.

A usable local reading attaches the two conversion factors to the selected intervals and computes the ratio from converted lengths. Marking the scale transition at the relevant boundary locates the change; the conversion values determine its actual warrant. A global schematic caption alone does neither. This is a control check, not the discovery example.

## 11. Structural principle and general limits

A different designer can apply the following procedure to a fresh quadratic brief without selecting the sacrifice first:

1. Write the native query law and specify the post-construction selections and required witnesses.
2. Translate the intended geometric reading into equations on an unknown chart metric.
3. Translate native geometric fidelity into its equations, and test compatibility. Keep both readings when compatible; return the exact conflicting equations when incompatible.
4. Factor the required positive-definite metric to obtain coordinates. Derive the inverse and the native metric in those coordinates.
5. Fit the finite source to the actual drawing allowance and certify point separation and every promised comparison margin.
6. Generate the point drawing, exact native key, and a selection-specific second reading for native comparisons. If the physical test fails, qualify that comparison or add an explicitly charged resource.

What they actually draw is the set of derived points, ordinary calibration marks, and reader-selected segments, with the inverse-metric result beside the selected comparison. For a scalar law they draw an ordinary native similarity. For a singular nonnegative law they draw the derived lower-dimensional coordinates with name selectors for the kernel cosets. For an indefinite law they change the reading operation or reject unsigned squared length.

This is an instance of a broader principle: **derive equations for the promised reading, test them against equations for native fidelity, and make the failed native reading locally computable through a certified inverse or bounded ambiguity.** Finite candidate searches can implement that principle for other explicitly decidable theories, but simply enumerating a supplied list of simplifications would not establish the source-to-device result demonstrated here.

Two distinctions matter outside this example. First, if a display retains every native value through a key, loss of direct geometric meaning is not information loss. Audit the actual geometric reader, not just injectivity. Second, a witness-producing task cannot be reduced merely to equal Boolean answers. For all native cases compatible with the available observations, a valid reading needs **one common witness** accepted in every such case. Pairwise witness compatibility does not suffice and need not define an equivalence relation. The present inverse supplies a particular native vector, avoiding that ambiguity.

A total sound and complete procedure for arbitrary computably specified source laws is impossible even for a minimal dispensability question. Given a program \(T\), define the total function
\[
f_T(0)=0,\qquad
f_T(n)=1\ \text{iff }T\text{ halts within }n\text{ steps},\quad n\ge1.
\]
Its input \(n\) may be omitted while preserving its answer for every \(n\) exactly when \(T\) never halts. Deciding that omission for arbitrary such specifications would decide nonhalting. This boundary does not block the finite rational construction above; it explains why its independently testable applicability conditions are part of the result.

## 12. Verification, delivery, and closure of the brief

The package provides complete code, sources, generated SVG/PNG diagrams, offline interactive figures, certificates, an independent verifier, and the transfer record. No implementation step is left to the reader.

From the extracted package directory:

```sh
python3 synthesize.py main-source.json --output main --select B E A D
python3 verify.py --report main/verification.json
python3 render_evidence.py main

python3 synthesize.py fresh-source.json --output fresh --select c2 u7 h8 r9
python3 verify.py --source fresh-source.json --certificate fresh/certificate.json --skip-boundaries --report fresh/verification.json
python3 render_evidence.py fresh
```

The independent verifier does not import the synthesis implementation. It checks the polynomial coefficient identity, inverse coordinates, all 49 unordered nonzero segments across the two sources, all 1225 ordered segment comparisons, finite metric-necessity ranks, actual SVG coordinate error, and scalar/rank-one/zero/indefinite boundary cases. Reports bind their exact input and implementation hashes.

The released program fixes three implementation details after the frozen transfer run: a native-view scale fallback that had unnecessarily halved a sub-unit scale, exact storage of the rendering interval bound, and explicit canvas-bound validation. None changes the derived mathematical coordinates or the fresh figure's scale. The frozen run is retained for auditing chronology; the released outputs have been verified again.

| Kind of claim | What is established |
|---|---|
| Mathematical | Necessary metric in the declared reading class; exact construction and inverse; preserved affine relations; local native correction; task-reversal and rank/sign obstructions. |
| Physical, conditional | Center separations; rigorous segment-length error envelopes; all main comparisons; selected fresh comparison; explicit refusal where the sufficient margin fails. |
| Implementation | Exact rational source/certificate checks and independently checked rendered coordinates for both delivered sources. |
| Human observation | No experiment was conducted; no claim about noticing, speed, error rates, or aesthetic preference is made. |

This separation accords with the distinction between domain/task abstraction, visual encoding and algorithm validation in [Munzner's nested model](https://www.cs.ubc.ca/labs/imager/tr/2009/NestedModel/). The guarantees here are established by the preceding proofs and executable checks, not borrowed from that literature.

| Request obligation | Resolution |
|---|---|
| Start from exact source and intended use | Sections 1–2; both JSON sources. |
| Withhold the sacrifice, scale, quotient, and special renderer | Unknown metric equations and generic points/segments; complete-square derivation; explicit resource disclosure. |
| Explain which distinctions matter | Cost levels, pairwise-profile injectivity, and kernel analysis. |
| Show why sacrifice helps | Algebraic incompatibility plus the rotation-independent physical bound and improved margins. |
| Construct the figure and give a legend | Generated static and interactive figures, coordinate keys, inverse and cost interpretation. |
| Permit an unfamiliar selection and recover native evidence | The independently selected fresh comparison in Section 7. |
| Address a tempting incidental inference where attempted | Selection-specific native order/ratio correction and exact native vectors. |
| Compare strongest honest alternatives | Section 8 admits labels, symbolic work, cost tables, insets, navigation, a combined display, and a manual designer. |
| Change use; exhibit no-gain cases or added resources | Section 9; physical repair in Section 7. |
| State transferable structure and its limits | Sections 2, 3, 9 and 11. |
| Separate guarantees from observations | Physical hypotheses and the table above. |

### Project context

The supplied [diagram-quality discussion](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/24f22dd/docs/domain-problems/diagram-quality.md) already develops cue audits, witness conditions and finite design comparison. The supplied [quotient-view interface](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/24f22dd/tools/engines/parametric_zoom/README.md) already computes finite quotient hierarchies, with explicitly specified schematic rules. The supplied [Q191 brief](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/24f22dd/docs/research/open/Q191-request-01.md) asks for post-construction native investigation. The additional result here is the executed derivation of a necessary geometric sacrifice and its local correction directly from a source law and use, including a fresh source and a detected physical limit.
