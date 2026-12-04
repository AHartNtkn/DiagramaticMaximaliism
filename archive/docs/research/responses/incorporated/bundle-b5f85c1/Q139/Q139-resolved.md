# Q139 — Exact visible motions, distance closure, and the cost of auxiliary pairs

## Resolution

The requested depiction exists for every input in the question. There is an exact finite construction, an independent source checker for placements, and a sharp design theorem for distinguished pairs.

For distinguished binary sorts, let \(G\leq\mathbb F_2^n\) be the legal flip group, let \(W=G^\perp\), and put
\[
W_2=\operatorname{span}\{w\in W:|\operatorname{supp}w|\leq2\}.
\]
For \(n\geq2\), the strongest possible point-distance information on the original landmarks licenses exactly \(W_2^\perp\). Consequently, distances suffice exactly when \(W=W_2\). After compressing the flips that distances force to agree, the remaining problem is an explicitly computable parity space. This criterion applies to arbitrary tables on distinguished binary sorts, including non-affine tables.

There is also an exact dimension/auxiliary tradeoff. For one even-parity restriction on \(n\geq3\) pairs, in the paired-role panel convention defined below, a maximum of \(D\geq3\) active axes per oriented panel gives the simultaneous optima
\[
a_*=\max\left(0,\left\lceil\frac{n-D}{D-2}\right\rceil\right),\qquad
p_*=a_*+1,\qquad S_*=n+2a_*.
\]
Here \(a\) counts auxiliary pairs, \(p\) counts oriented panels, and \(S\) counts pair references across those panels. Thus the minimum number of endpoint appearances is \(2n+4a_*\). For \(D\leq2\), no number of paired auxiliaries suffices. The lower bound permits arbitrary pair-distance tests and nonunique auxiliary completions.

These are optimality statements for a specified comparison class, not claims about every possible visual medium. The general incidence construction remains an exact fallback outside that class. The allowed linear-size trie baseline is included in the comparison; no improvement over its asymptotic size is claimed.

The accompanying Q139-atlas.html supplies selectable figures and reader experiments. The standalone verify_q139.py checks source tables and finished-panel matches independently. Its finite checks supplement the proofs below; they do not replace the proofs for unbounded inputs.

## 1. The device and its matching rule

### 1.1 Registered panels

The device is an atlas of separately identified Euclidean panels. A panel has a declared intrinsic dimension, typed landmarks, and its complete geometric data. Some panels additionally carry a visible intrinsic-orientation seal. The atlas has a selection register. Its handles identify source elements and auxiliary roles; handle names are not fixed geometric colors.

A landmark drawn in two panels has two distinct displayed endpoint marks, each visibly referring to the same register entry. Selecting either highlights every reference to that entry. A match transports the reference along with the landmark. It is not required to preserve an element's printed name at its former position. Sort labels, auxiliary-role types, relation types and argument-position types are fixed decorations; element identifiers are movable selection labels.

An admissible self-match consists of:

1. One sort-preserving permutation \(\pi\) of original landmarks and one type-preserving permutation \(\sigma\) of auxiliary landmarks.
2. One Euclidean congruence for each panel, carrying all its landmarks, types and geometric decorations to their prescribed images.
3. Preservation of that panel's intrinsic orientation when its seal is present.
4. Agreement with the same \((\pi,\sigma)\) at every registered reference in every panel.

Panels are fixed by their panel identifiers; rearranging their order on the page changes nothing. A common placement means one permutation of the registered roles, with compatible local congruences. It does not mean one ambient rigid motion acting on the entire page.

Reflections are admitted in every unsealed panel. A sealed panel excludes an orientation reversal because the visible orientation convention is additional equipment. It does not exclude it silently.

The register's layout is for selection, not a further metric constraint. Every original landmark also has a geometric reference. A completely unconstrained pair receives an unsealed interval panel. All figures identify their schematic projections as projections: an apparent crossing in a screen projection does not assert an intersection in the intrinsic Euclidean space.

### 1.2 The parity panel

For a set of distinct pair roles \(S\), use an intrinsic \(|S|\)-dimensional panel. Role \(i\)'s two points have coordinates
\[
p_i=r_i e_i,\qquad -p_i=-r_i e_i,\qquad r_i>0.
\]
The role types distinguish the axes, but do not distinguish the two ends of an axis. A role-preserving congruence fixes their common midpoint. On their span its matrix is
\[
Q_x=\operatorname{diag}((-1)^{x_i}:i\in S).
\]
There are no other possibilities, since the images of the spanning vectors are prescribed. All such matrices preserve distances. The visible orientation seal is preserved precisely when
\[
\det Q_x=(-1)^{\sum_{i\in S}x_i}=1.
\]
Thus this finished panel licenses exactly the even flips on \(S\). An unsealed interval licenses either flip of its pair.

The seal is one explicitly charged orientation channel, as allowed by the question's oriented-panel baseline. It is not an uncounted rigid coordinate frame. A point-only replacement for that channel, such as a decoration on selected cross-polytope facets, would have its actual marks charged separately and is not assigned unit landmark cost here.

The orientation belongs to the active span. If a \(k\)-axis panel is placed in a larger oriented ambient space, an odd active flip can be repaired by reflecting an unused normal. Ambient orientation alone then fails. One may instead fix \(M-k\) independent normal landmarks pointwise in ambient dimension \(M\), charging those landmarks, or use the intrinsic seal as this atlas does.

A simultaneous match is an endpoint congruence. An animation interpolating between endpoint placements is explanatory motion; it is not asserted to be a continuous path through self-symmetries of the fixed finite set.

## 2. From the supplied tables to legal motions

For general sorts, enumerate the product of their permutation groups and test every true tuple against its image. The tables are finite, so this terminates. A sort-preserving bijection preserving each relation in the forward direction preserves it in both directions: its image of a finite relation has the same cardinality as that relation.

For \(n\) distinguished pairs, arbitrarily call the two local elements 0 and 1 for computation. Every sort-preserving permutation is one flip vector \(x\in\mathbb F_2^n\). Define
\[
G=\{x:\text{flipping by }x\text{ preserves every supplied relation}\}.
\]
Identity, composition and inverse make this a binary linear subspace. This remains true when the supplied relation itself is nonlinear.

For a single choice relation \(R\subseteq\mathbb F_2^n\),
\[
G=\{x:R+x=R\}.
\]
One exact algorithm tests every \(x\). If \(R\ne\varnothing\), choose \(t_0\in R\); every period belongs to \(R+t_0\), so only those candidates need testing. Empty and full relations have every flip as a period. Deduplicate all true tuples before testing.

For an affine table, choose \(t_0\in R\), form the span \(V\) of the differences \(t+t_0\), and check that \(|R|=2^{\dim V}\). Since all differences belong to \(V\), this equality proves \(R=t_0+V\). Compute a basis \(H\) of \(V^\perp\). Then
\[
R=\{t:Ht=Ht_0\},\qquad G=\ker H.
\]
This is derived from the explicit table, not assumed from its file name or generation recipe.

Exchanging either local name replaces \(R\) by a translate and leaves its translation group unchanged. Reordering coordinates transports \(G\) and all constructions by that coordinate permutation. Reordering tuples has no effect. Replacing parity equations by another basis leaves \(W\) unchanged. A builder may choose coordinates and equations as working data; none of these choices adds a distinguished source element or removes a legal flip.

## 3. Exactly what distances can enforce

### 3.1 General finite structures

Let \(G\) act on the original element set, with the supplied sorts fixed. Partition its unordered pairs of distinct elements into \(G\)-orbits. Let \(K\) be the sort-preserving permutations preserving each of these orbit classes.

Any \(G\)-invariant assignment of point distances is constant on each orbit. Therefore every member of \(K\) preserves those distances. No original-point distance depiction retaining all of \(G\) can have a smaller induced group than \(K\).

For \(N=0\) or \(N=1\), the empty or single-point configuration already realizes the only original permutation. For \(N\geq2\), conversely choose a distinct rational number \(c_O\in[0,1]\) for each orbit and prescribe, for distinct points,
\[
d(u,v)^2=1+\varepsilon c_{O(u,v)},\qquad
0<\varepsilon<1/(N-1),
\]
where \(N\) is the number of original points. Let \(J=I-\mathbf1\mathbf1^\top/N\). The centered Gram matrix is
\[
B=-\tfrac12JD^2J=\tfrac12J-\tfrac{\varepsilon}{2}JCJ.
\]
On \(\mathbf1^\perp\), its eigenvalues are positive because \(\|C\|_2\leq N-1\). Thus the prescribed distances are realized by affinely independent points in dimension \(N-1\). A permutation preserving all pair distances preserves the centered Gram matrix, so the map it prescribes on the centered points extends to a well-defined inner-product-preserving linear map of their span. It is therefore an actual Euclidean congruence. Their sort-preserving isometries are precisely \(K\).

Consequently, **original-point distances suffice exactly when \(G=K\)**. The statement concerns the permutations actually induced on those points, not merely a faithful abstract representation of \(G\).

### 3.2 Distinguished pairs

Assume \(n\geq2\). Write \(W=G^\perp\) and
\[
W_2=\operatorname{span}\{w\in W:\operatorname{wt}(w)\leq2\}.
\]
For two different sorts \(i,j\), their four cross-sort unordered pairs are identified with the four bit choices in \(\mathbb F_2^2\). The induced action of \(G\) translates these choices by its two-coordinate projection. A flip \(x\) preserves every such orbit precisely when
\[
(x_i,x_j)\in\operatorname{proj}_{i,j}G
\]
for every \(i\ne j\).

The annihilator of that two-coordinate projection consists exactly of the restrictions of words in \(W\) supported on \(\{i,j\}\). Taking all pairs of sorts yields
\[
K=W_2^\perp.
\]
Weight-one words freeze a flip; weight-two words identify two flips. There are no other restrictions that distances alone can enforce on these original pairs.

For \(n=1\), the two points of a single sort always admit an exchanging isometry. Distances alone cannot realize the trivial group on that pair. One additional fixed anchor at unequal distances, or an explicit unary orientation channel, fixes this exception and must be charged.

### 3.3 The distance dimension is also determined

Let \(\lambda_i:G\to\mathbb F_2\) be the \(i\)-th coordinate character. Put \(Z=\{i:\lambda_i=0\}\), and partition the remaining sorts according to equality of their nonzero characters. Let \(m\) be the number of these classes.

Then, for \(n\geq2\), the minimum affine dimension of a point-distance realization of \(K=W_2^\perp\), with one distinct point per original element, is
\[
m+\mathbf1_{Z\ne\varnothing}.
\]

To attain it, assign an orthogonal axis to each nonzero character class. Put the endpoints of sort \(i\) at \(\pm r_i e_{[i]}\), with distinct positive radii within a class. All sorts in that class must flip together. Place the endpoints of frozen sorts at distinct positive locations on one extra axis. If there is a moving class, its midpoint fixes the origin and hence these positive, unequal-radius points individually. If all sorts are frozen, choose distinct pair midpoints on a line; no single reflection preserves every pair. These configurations have exactly \(K\) as their induced group.

For the lower bound, restrict every congruence to the affine span, where the action on all landmarks determines it uniquely. Translate the common centroid to zero. The half-difference \(v_i\) of a pair transforms by \((-1)^{\lambda_i}\). Half-differences belonging to distinct characters are orthogonal: apply a group element on which their signs differ and use invariance of the inner product. Each nonzero character class therefore requires a different nonzero orthogonal direction. A frozen pair has a nonzero half-difference in the fixed subspace, requiring one additional direction.

The simplex construction is therefore a universal distance competitor, not a dimension optimum. This distinction matters when many sorts have equal motion characters.

## 4. The residual design criterion

After enforcing \(W_2\), discard frozen flip variables and use one variable \(y_j\) for each of the \(m\) synchronized classes. Let \(G'\leq\mathbb F_2^m\) be the resulting legal group and \(L=(G')^\perp\).

Then
\[
\dim L=m-\dim G=\dim W-\dim W_2=:r,
\]
and \(L\) has no nonzero word of weight one or two. Thus \(r\) counts exactly the independent restrictions left after all useful distance information.

In a construction with no auxiliary pairs, a sealed axis panel imposes one row of \(L\). With a cap \(D\) on its active dimension:
\[
\boxed{\quad\text{such panels suffice}\iff
\operatorname{span}\{w\in L:\operatorname{wt}(w)\leq D\}=L.\quad}
\]

Necessity follows because every panel must be sound for \(G'\), hence supplies a row in \(L\), and its support has at most \(D\) variables. Sufficiency follows by drawing a panel for every member of a spanning set. One representative original pair from each participating synchronized class suffices.

At least \(r\) orientation channels are necessary. When the criterion holds, exactly \(r\) suffice. For the compiler that draws separate residual panels on representative pairs, the least total support size is the minimum weight of a basis of \(L\) consisting of words of weight at most \(D\). Enumerate these words in nondecreasing weight and retain a word exactly when it increases the span. This greedy procedure is optimal: the usual exchange argument for independent vectors replaces each chosen vector in any competing basis by a no-heavier vector without losing spanning. This support optimum is not a claim about every combined metric-and-orientation panel: sometimes an orientation seal on an existing metric panel imposes a residual equation without any additional endpoint appearances, as Section 8 demonstrates.

This gives a terminating design decision, not just a group-order comparison. The metric part can use the dimension-optimal single-view construction above. For a cap of at least two dimensions on metric panels too, use one collinear panel per nonzero character class. If frozen sorts exist, put their positive, unequal-radius endpoints on a second axis in one such panel. If all sorts are frozen, use the single line construction. This uses only \(2n\) original endpoint appearances, at most \(\max(1,m)\) metric panels, and no auxiliary landmarks. It exchanges dimension for view channels; subsequent parity panels still need registration to these points.

### An exact finite criterion with auxiliary pairs

For \(q\) auxiliary flip variables, let \(E\) be the row space of the finished panels' homogeneous equations in \(\mathbb F_2^{n+q}\). Pair-distance restrictions contribute only unary equations and equalities. The induced original flip group is exactly \(G\) if and only if
\[
E\cap(\mathbb F_2^n\times\{0\})=W\times\{0\}.
\tag{1}
\]
Indeed, elimination of the auxiliary variables produces exactly this row-space intersection.

For fixed \(q,D\), there are finitely many available rows of weight at most \(D\). Enumerate their subsets and test (1) by binary elimination. For \(D\geq3\), splitting any basis \(B\) of \(W\) into parity trees supplies the finite bound
\[
q\leq\sum_{w\in B}\max\left(0,\left\lceil
\frac{\operatorname{wt}(w)-D}{D-2}\right\rceil\right).
\]
Increasing \(q\) up to this bound therefore decides the least number of paired auxiliaries. At each such \(q\), the row search also decides the least panel or support count **for the compiler that draws one equation per panel**. It does not, without further enumeration, optimize those counts over panels that combine several metric equalities and an orientation condition. The auxiliary minimum is unaffected, since all those metric equalities can be expanded into weight-at-most-two rows without adding helpers. For a strictly positive weighted cost in the one-equation-per-panel compiler, a known feasible drawing bounds the finite search.

This is an exact optimization procedure, not a polynomial-time claim. It includes shared calculations, equivalent parity bases and nonunique auxiliary completions. Larger auxiliary sorts or a different motion convention are outside this optimization; the universal construction below still handles their source inputs.

## 5. A sharp tradeoff for one full parity

Let
\[
C_n=\{x\in\mathbb F_2^n:x_1+\cdots+x_n=0\},\qquad n\geq3.
\]
Every assignment on fewer than \(n\) coordinates extends: set all but one remaining coordinate arbitrarily and choose the last to make the total even.

### 5.1 Construction

For \(D\geq3\), put
\[
a=\max\left(0,\left\lceil\frac{n-D}{D-2}\right\rceil\right).
\]
If \(a=0\), use one \(n\)-axis panel. Otherwise use a chain of \(a+1\) panels. The first panel uses \(D-1\) original variables and one helper, each full internal panel uses \(D-2\) new original variables and two neighboring helpers, and the last panel uses the remaining originals and the last helper. Its arity is between three and \(D\).

For \(n=7,D=3\), the equations are
\[
\begin{aligned}
x_1+x_2+y_1&=0,\\
y_1+x_3+y_2&=0,\\
y_2+x_4+y_3&=0,\\
y_3+x_5+y_4&=0,\\
y_4+x_6+x_7&=0.
\end{aligned}
\]
Summing the equations cancels every helper twice and leaves exactly the original parity. Conversely, a legal original flip uniquely determines every helper as the parity of the originals before its link. Therefore every legal move extends and no illegal move does.

Every original pair is drawn in one panel, and every helper pair in two. Thus
\[
p=a+1,\qquad S=n+2a.
\]

### 5.2 Lower bound

Consider any competing paired-role atlas with panels of at most \(D\) active axes and any additional distance information.

First quotient all flip equalities and frozen variables imposed by distances. No equality can identify two different original variables, and no original variable can be frozen: \(C_n\) projects onto all choices on any two original coordinates. A surviving helper class requires at least one auxiliary pair in the unquotiented drawing.

This reduction also covers a panel that combines distance restrictions and an orientation seal. Before imposing seals, let \(M\) be the joint distance-preserving flip group. Center each panel's affine span. Every pair midpoint is fixed by \(M\), and its half-difference transforms by that pair's coordinate character. These vectors span the affine direction space. Its nontrivial orthogonal eigenspaces therefore have the coordinate characters of the quotient flip classes. The determinant is the sum, over \(\mathbb F_2\), of the characters whose eigenspaces have odd dimension. In dimension at most \(D\), at most \(D\) characters contribute. Choosing one role from each gives an equation with at most \(D\) variables after the metric identifications. Its support is no larger than the number of actual pair references in the panel. Thus combining metric and orientation tests does not evade the following bound.

Choose a smallest set of panel rows summing to the full original parity row with all helper coordinates zero. Such a set exists by (1). Let it have \(k\) rows and use \(u\) helper classes.

The helper parts of these rows have no nonempty proper zero-sum subset. Such a subset would yield either the zero original row or the full original parity, since those are the only original-only rows valid on \(C_n\). In the first case delete it; in the second use it instead. Either choice contradicts minimality. Their helper parts therefore have rank \(k-1\), so \(k-1\leq u\).

Every original variable has odd positive multiplicity in this sum. Every used helper has positive even multiplicity. If \(S'\) is the sum of these rows' support sizes,
\[
n+2u\leq S'\leq Dk,\qquad k\leq u+1.
\]
It follows that
\[
u\geq\left\lceil\frac{n-D}{D-2}\right\rceil,\qquad
k\geq\left\lceil\frac{n-2}{D-2}\right\rceil,\qquad
S'\geq n+2a_*.
\]
Quotienting can only decrease row support sizes. Consequently these bounds also hold for the actual auxiliary-pair, panel and endpoint counts. Other freely moving helpers cannot improve them.

For \(D\leq2\), every row merely freezes a flip or identifies two flips. Eliminating helpers preserves this form, so full parity on \(n\geq3\) cannot result.

This proves the simultaneous optima stated at the start, including against the distance-assisted competitor and against competitors with several auxiliary completions.

### 5.3 What these optima charge

For the attaining tree, without a separate register palette:

| Quantity | Count |
|---|---:|
| Distinct original landmarks | \(2n\) |
| Distinct auxiliary landmarks | \(2a_*\) |
| Original endpoint appearances in panels | \(2n\) |
| Auxiliary endpoint appearances in panels | \(4a_*\) |
| Total endpoint appearances | \(2n+4a_*\) |
| Visible panel-center marks | \(p_*\) |
| Intrinsic-orientation seals | \(p_*\) |
| Axis segments | \(S_*\) |
| Links joining repeated endpoints, if drawn directly | \(2a_*\) |

One can select a first appearance as each endpoint's handle. The direct registration links then connect the two appearances of each auxiliary endpoint.

The accompanying interactive atlas instead draws a separate register palette for ease of selection. It adds \(2(n+a_*)\) endpoint glyphs and \(2S_*\) explicit references from panel endpoints to register entries. Its total endpoint count is \(4n+6a_*\); including the displayed centers and seals gives \(4n+8a_*+2\) marks. These interface additions are not omitted from its ledger.

Every useful helper pair in this tree has a two-element orbit: its partial parity takes both values on \(C_n\). The largest auxiliary orbit is therefore two, while the total distinct auxiliary landmarks are \(2a_*\) and their panel appearances are \(4a_*\). These are different resource measurements.

## 6. Controls and inspectable placements

### 6.1 Separately renamed cycles

Use the directed cyclic order
\[
r\longrightarrow u\longrightarrow p\longrightarrow s\longrightarrow q\longrightarrow r.
\]
Draw a regular pentagon with those five arrowed edges and one original sort type. There are five arrowheads; names are selection handles. An ordinary polygon congruence preserving the arrowed figure is exactly a rotation.

Reader transcript:

1. Request \(r\mapsto u\). The unique completion is \(u\mapsto p,p\mapsto s,s\mapsto q,q\mapsto r\): one simultaneous rotation.
2. Reset; hold \(r\) fixed and request \(u\mapsto q\).
3. Refuse. The highlighted true tuple \((r,u)\) would become \((r,q)\), which is absent. The target edge's arrow points \(q\to r\).

For the undirected control, separately rename the cyclic order \(v-z-w-y-x-v\), listing both directions of every adjacency in the table. Its regular pentagon has no orientation seal or arrowheads.

1. Hold \(v\) fixed and request \(z\mapsto x\).
2. The completion \(v\mapsto v,z\leftrightarrow x,w\leftrightarrow y\) is a legal reflection.
3. Reset; request only \(v\mapsto z\). There are two completions: a rotation and a reflection.
4. Also request \(z\mapsto w\). Only the rotation remains.

Recognition and traversal of these cycles derive their cyclic order from the input relation. A chosen starting vertex is not marked as distinguished. The fallback works if this special-case recognition does not apply.

### 6.2 Even choices versus every choice

For \(n\geq3\), the even-choice relation has \(G=C_n\) and \(W=\langle(1,\ldots,1)\rangle\). Thus \(W_2=0\), and all \(2^n\) flips preserve every possible \(G\)-invariant original-point distance assignment.

Equivalently, for any pair of original sorts, any requested two flips extend to an even flip by using a third sort. Hence a false single flip preserves every pair distance. This applies in every Euclidean dimension and in every collection of synchronized original-point distance views.

The four-pair remedy uses
\[
x_1+x_2+y=0,\qquad y+x_3+x_4=0.
\]

1. Request \(x_1=1,x_2=0,x_3=0\), leaving \(x_4\) unspecified.
2. Completion: \(x_4=1,y=1\). In the first panel the \(x_1,y\) axes reverse; in the second the \(y,x_4\) axes reverse. Both preserve orientation, with one common motion of \(y\).
3. Now also hold \(x_4\) fixed. The first panel forces \(y=1\); the second forces \(y=0\). Highlight both references to \(y\) and their incompatible demands.
4. Independently, the source tuple \(0000\) would become \(1000\), which is absent.

For the subject with every tuple allowed, four unsealed interval panels admit this same single flip. No auxiliary pair and no orientation channel is needed.

## 7. The growing matrix trial

Let \(n=2^d-1\), \(d\geq3\), and let \(H\) have every nonzero \(d\)-bit column once. Write a flip as \(x\). Its syndrome is the XOR of the column names whose coordinates flip:
\[
Hx=\bigoplus_{i:x_i=1}h_i.
\]
The source relation is \(\ker H\), or its affine translate after exchanging local names. Its legal translations are exactly \(\ker H\).

Every nonzero row combination of \(H\) has weight \(2^{d-1}\): a nonzero linear functional on \(\mathbb F_2^d\) is one on exactly half the vectors, and the omitted zero vector was a zero. Hence \(W_2=0\). Original-point distances license all flips, although the legal group has dimension \(n-d\). A single distance view with one distinct point for every original element, retaining all legal motions, requires affine dimension at least \(n\), not merely \(n-d\). Splitting the landmarks across several views changes this dimension requirement.

### 7.1 Partial placements and dropping an equation

A partial flip on a selected coordinate set \(J\) is obstructed exactly when a nonzero row-space word supported in \(J\) has odd dot product with that partial flip; the proof is in Section 9. Since the minimum nonzero row weight is \(2^{d-1}\), every assignment on fewer than \(2^{d-1}\) coordinates extends.

After dropping any one independent equation, the remaining row space has dimension \(d-1\); each of its nonzero words still has weight \(2^{d-1}\). Thus the same fresh partial placements remain possible in both subjects. This is verified from the resulting row spaces, not from a chosen initial basis.

After choosing a basis adapted to the dropped equation, one column has retained entries zero and dropped entry one. Flipping only that pair is illegal before the drop and legal afterward. The column exists uniquely because all nonzero columns were present.

For the \(d=3\) figure, label the sorts by the columns \(1,\ldots,7\), with rows
\[
\begin{aligned}
x_1+x_3+x_5+x_7&=0,\\
x_2+x_3+x_6+x_7&=0,\\
x_4+x_5+x_6+x_7&=0.
\end{aligned}
\]
Each row becomes two ternary oriented panels, with a separate intermediate pair. Dropping the third row removes its two panels and helper. The now-free pair \(x_4\) gets an unsealed interval view.

Fresh placement transcripts:

- Request flips of pairs 1 and 2. Complete by flipping pair 3 as well; \(1\oplus2\oplus3=0\).
- Reset; request flips of pairs 4 and 5. Complete by flipping pair 1 as well; \(4\oplus5\oplus1=0\).
- Request flips of 1 and 2, hold 3 fixed. Complete by flipping 4 and 7; \(1\oplus2\oplus4\oplus7=0\).
- Request flip 1 and holds on 3, 5 and 7. Refuse in both subjects: the first displayed equation has odd specified parity.
- Complete move: flip only pair 4. It fails the full subject and succeeds after the third equation is dropped. In the full subject, \(0000000\) maps to a tuple whose syndrome is \(h_4\ne0\): the column with binary label \(100\), or row-ordered syndrome \((0,0,1)^\top\) in the displayed equations.

For an input whose local names have been exchanged, replace the zero witness by any actual true tuple \(t_0\); its image under the same illegal flip still lies outside the table.

### 7.2 Competing constructions and counts

Let \(w=2^{d-1}\). Every basis of \(W\) has \(d\) rows of weight \(w\), so choosing equivalent equations cannot improve the unshared direct support count \(dw\).

The following are endpoint/axis counts before optional register copies; all equations are oriented unless marked otherwise.

| Construction | Auxiliary pairs | Oriented panels | Axis references | Maximum active dimension |
|---|---:|---:|---:|---:|
| Best direct basis | \(0\) | \(d\) | \(dw\) | \(w\) |
| Split each row optimally into ternary panels | \(d(w-3)\) | \(d(w-2)\) | \(3dw-6d\) | \(3\) |
| Shared trie, with output sinks substituted by zero | \(2n-3d\) | \(2(n-d)\) | \(6n-7d\) | \(3\) |

Each axis reference means two endpoint appearances. Each oriented panel also needs one center and one orientation seal in the displayed convention. A separate register adds two glyphs per original or auxiliary pair and one reference per panel endpoint, as in Section 5.

For the trie count, compute each nonleaf subtree parity except those on the all-zero prefix spine. There are \(n-d\) such additions. The \(j\)-th syndrome bit combines the \(2^{j-1}\) right-subtree parities at depth \(j\), using \(2^{j-1}-1\) additions. Their sum is another \(n-d\). There are \(g=2(n-d)\) additions and \(d\) distinct output sinks. Substitute the sinks' required value zero: the remaining \(g-d\) outputs are helper pairs, \(g-d\) equations are ternary and \(d\) equations are binary. Therefore \(S=3g-d\).

For example, at \(d=3,n=7\), independent splitting gives \(S=18\), while this trie gives \(S=21\). At \(d=5,n=31\), splitting gives \(S=210\), while the trie gives \(S=151\). For every \(d\geq4\), this trie improves all three listed counts over independent ternary splitting: subtracting the formulas proves it directly. At \(d=8,n=255\), the direct high-dimensional basis gives \(S=1024\), while the ternary trie gives \(S=1474\): reducing dimension need not reduce total marks. For \(d\geq12\), the trie also improves on the high-dimensional direct support count. This last comparison concerns support count alone; its additional centers, seals and register marks remain separately charged.

After dropping one equation, the retained column vectors consist of each nonzero \((d-1)\)-bit vector twice and one zero vector. Put \(q=2^{d-1}-1\). First XOR each of the \(q\) equal-column pairs, then use the smaller trie. This uses
\[
g_{\rm drop}=q+2(q-(d-1))=\frac{3n+1}{2}-2d
\]
additions. There are \(d-1\) zero output sinks. The helper count is \(g_{\rm drop}-(d-1)\), with \(g_{\rm drop}\) parity panels and \(3g_{\rm drop}-(d-1)\) axis references in them. Add one unsealed interval, two endpoint appearances and one center for the original zero-column pair.

Binary sink equations may instead be enforced by distances, or eliminated by identifying their helper flips. This can improve the actual finite drawing further. They are not assumed absent from the ledger above. The finite synthesis criterion allows these simplifications. The displayed trie numbers are certified attainable upper bounds, not global minima.

The trie is exactly the strengthened baseline permitted in the question. Both it and any further competitor must display at least the \(2n\) required original landmarks. Its linear total marks therefore attain the minimum asymptotic order in \(n\) under this requirement. This is an order bound, not an exact leading-constant claim.

## 8. Further coupled inputs: when the investment pays

### Distance information already suffices

For \(R=\{0^n,1^n\}\), the legal translation group is \(\langle1^n\rangle\). Every flip must agree with every other flip. Put the pairs at \(\pm r_i\) on one line with distinct positive radii. Its only sort-preserving motions are identity and reflection, exactly as required. There are no auxiliary pairs or orientation seals.

A request to flip one pair forces all pairs to flip. Holding any other pair fixed makes that request impossible. The source witness is the image of \(0^n\). Adding auxiliary parity gates cannot improve the already attained \(2n\) endpoint appearances in this single view.

### Many pair restrictions and one genuine residual restriction

Let \(n=3b\). Divide the sorts into three blocks of \(b\) pairs. Legal flips are constant on each block, and the three block flips satisfy \(y_1+y_2+y_3=0\). Use that subgroup itself as the explicit choice relation.

Here \(\dim W_2=n-3\), \(m=3\), and \(r=1\). One three-dimensional distance panel synchronizes the blocks, and a separate three-axis oriented panel on representatives would impose the residual parity, using \(2n+6\) endpoint appearances.

The stronger construction combines them. Put all pairs of block \(j\) at distinct radii \(\pm r_i e_j\) in one three-dimensional panel and add its intrinsic orientation seal. The metric permits exactly the three independent block flips, and its determinant is \((-1)^{y_1+y_2+y_3}\). The finished panel therefore has exactly the legal group using **\(2n\) endpoint appearances, one center and one seal**, with no auxiliary pairs. Its endpoint count is optimal because every source element needs a landmark.

A direct equation-only depiction needs \(n-3\) weight-two equations and one weight-three equation. This is optimal among direct bases: there are \(n-2\) independent rows, all have weight at least two, and at least one has weight at least three. Its endpoint count is \(4n-6\), with \(n-2\) orientation channels. For \(b=4\), the combined panel uses 24 endpoints, the separated hybrid uses 30, and the direct basis uses 42. The strengthened distance-assisted baseline can use the combined construction, and is credited with it.

The placement question is unchanged: flipping a representative forces its whole block; an additional flip in a second block gives an allowed simultaneous move; holding both other blocks fixed refuses the first request. Thus this comparison preserves legal motions and queries.

### A dimension cap makes helpers necessary

For full even parity and \(D\geq n\), the direct panel attains \(2n\) endpoint appearances, so helper pairs do not reduce total marks. For \(D=3\) and \(n>3\), helpers are necessary and the sharp counts are \(a=n-3,p=n-2,S=3n-6\). At \(n=3\) the direct ternary panel needs no helper. The investment buys realizability in small panels, with a measured increase in marks.

These examples distinguish a smaller largest auxiliary orbit, fewer total marks, fewer orientation channels, and smaller ambient dimension. None is substituted for another in deciding a design.

## 9. Completion, refusal and auxiliary freedom

### 9.1 Solving a common placement

The paired atlas yields equations
\[
E_xx+E_yy=0.
\]
Substitute the reader's proposed flips and holds, then solve the remaining binary linear system. A solution gives one global register permutation and every panel's explicit diagonal congruence. All registered references are updated from this one solution.

For a complete original flip \(x\), auxiliary solutions are either absent or
\[
y_0+\ker E_y.
\]
Thus a helper \(y_j\) is forced exactly when every kernel vector has \(j\)-th entry zero, equivalently \(e_j\in\operatorname{row}(E_y)\). Otherwise exhibit a kernel vector with entry one and hence two full matches. For a partial original placement, perform the same test on the matrix whose columns are all still-unassigned originals and helpers.

The atlas includes the deliberately redundant three-panel example
\[
x_1+x_2+a=0,\qquad a+y+z=0,\qquad x_3+y+z=0.
\]
Its original group is three-variable even parity. For a legal original move, \(a=x_3\) is forced, but \((y,z)\) can be either \((0,x_3)\) or \((1,1+x_3)\). Holding \(y\) fixes the choice. At the identity original move, flipping both \(y,z\) gives a nonidentity auxiliary-only match. The display charges all three helper pairs, three panels and nine axis references.

### 9.2 A compact independent certificate for affine sources

Let the certified source table be \(R=\{t:Ht=b\}\), so the legal flips satisfy \(Hx=0\). Suppose the reader specifies \(x_J=c\), and let \(U\) be the unspecified columns. Completion asks whether
\[
H_Ux_U=H_Jc.
\]
It is impossible exactly when a row multiplier \(z\) satisfies
\[
z^\top H_U=0,\qquad z^\top H_Jc=1.
\]
Necessity is immediate on multiplying a purported solution. For sufficiency, if \(H_Jc\) is outside the column span of \(H_U\), extend a basis of that span by this vector and define a linear functional that vanishes on the former and is one on the latter.

Writing \(\lambda=z^\top H\), the certificate is
\[
\operatorname{supp}\lambda\subseteq J,\qquad \lambda_Jc=1.
\]
The checker verifies it using the source matrix and table certificate, independently of panel selection or helper values. It also displays the selected original roles supporting \(\lambda\). For a refused complete permutation, display any actual true tuple \(t_0\) and its absent image \(t_0+x\).

A source-table certificate for \(H,b\) consists of its rank, verification that every distinct supplied tuple satisfies it, and the count \(2^{n-\operatorname{rank}H}\). Inclusion plus this count proves equality with the stated affine solution set.

### 9.3 Independent certificates for all other inputs

First reject a partial map that violates sorts or injectivity, displaying the conflicting selections.

Otherwise a general no-extension certificate is a finite tree. At an internal node choose an unassigned source element \(a\), and make exactly one child for every unused target of its sort. A leaf gives a true source tuple all of whose arguments are assigned and whose image is absent. The checker verifies that every branch choice is present and checks each tuple directly against the input table.

Every full extension follows one branch; every leaf refutes all completions below it. Conversely, exhaustively exploring completions of an impossible partial map always supplies such a tree. A failed complete permutation has a true-to-false witness by finiteness of the relation. This certificate may be factorial in the sort sizes; no small-certificate guarantee is asserted for arbitrary sources.

## 10. Universal geometric fallback

Let \(m_0\) be the number of original elements, \(T\) the number of distinct true tuples, and \(L_0\) their total arity. Form a typed graph:

- One original vertex for each element, typed by its sort.
- One tuple vertex \(v_{R,t}\) for each true tuple, typed by relation \(R\).
- One port vertex \(p_{R,t,j}\) for each argument position, typed by \((R,j)\).
- Edges \(v_{R,t}p_{R,t,j}\) and \(p_{R,t,j}t_j\).

Its \(N=m_0+T+L_0\) marks include distinct ports for repeated arguments; both ports can reference the same original element. A true nullary relation has one isolated tuple mark of its relation type. Empty relations have no tuple marks. The signature still records every relation's ordered argument sorts.

Use a single unsealed metric panel with squared distances
\[
d(u,v)^2=
\begin{cases}
0&u=v,\\
1+\frac1{2N}&uv\text{ is an edge},\\
1&\text{otherwise}.
\end{cases}
\]
The Gram-matrix argument in Section 3 realizes this exactly in dimension \(N-1\) for \(N\geq2\). For \(N=0,1\), use the empty or single-point panel. Its type-preserving self-isometries are exactly the graph automorphisms.

A source automorphism extends by
\[
v_{R,t}\mapsto v_{R,\pi t},\qquad
p_{R,t,j}\mapsto p_{R,\pi t,j}.
\]
Conversely, preserving tuple types, port types and adjacency recovers every ordered argument, so every finished-panel match induces a source automorphism. There is at most one tuple per relation and ordered tuple; therefore the extension on all tuple and port marks is unique. This proves both directions of exactness for every finite sorted relational input of unbounded size and arity.

The auxiliary tuple marks denote actual true tuples; port marks denote specified argument positions of those tuples. Their movements are forced, rather than independent visual freedoms.

This fallback charges \(N\) geometric marks, dimension \(N-1\), the visible type legend, and a selection-handle channel. Its full metric specification has \(\binom N2\) rational entries of \(O(\log N)\) bits each. Coordinates may be algebraic; the rational squared-distance specification is an exact certificate, avoiding a claim that rounded screen pixels determine exact congruence.

For inspection on a screen, the device provides the ordered-incidence diagram and exact metric ledger, with selectable edges and ports. The screen projection itself is not claimed to be the \(N-1\)-dimensional metric realization. Matching the ledger is the declared high-dimensional comparison operation, and reading its entries is charged. The small cycle and binary-control figures use the explicit low-dimensional geometric panels described earlier.

## 11. Construction cost, evidence cost and registration

Preprocessing and interactive reading are different costs.

| Stage | Exact work and charge |
|---|---|
| General source preprocessing | Deduplicate and index tuples; enumerate sort-preserving permutations if a group list is needed. Worst-case factorial search is permitted, not hidden. |
| Binary source preprocessing | Derive periods from the table; certify affine form when applicable; compute row spaces and synchronized classes by binary elimination. |
| Design optimization | Minimum-weight residual basis, trie construction, or finite auxiliary-row search. Exhaustive optimization can be exponential or larger. |
| Source storage | Charge the explicit tuples and their argument entries. The H-family table has \(2^{n-d}\) rows before a drop and twice as many afterward. An \(O(n)\) drawing is not an \(O(n)\)-time algorithm for reading that input. |
| Placement completion | Substitute selections and solve the remaining linear system; dense binary elimination on \(v\) variables costs \(O(v^3)\) bit operations as a simple bound. General sources may require exhaustive search. |
| Updating panels | Touch every changed endpoint reference. A role used in \(k\) panels requires \(k\) updates per endpoint; one abstract register edit is not charged as one rendered mark. |
| Verifying a proposed paired match | Check global reference consistency and every panel's metric/orientation test. Axis panels need work linear in their support; an arbitrary full metric ledger may need quadratic comparisons. |
| Locating a failure | Maintain panel- and role-indexed references. A highlighted witness is output of a search or an index, not evidence that finding it had zero cost. |
| Checking a dual refusal | Verify the source table's affine certificate once; then inspect the multiplier, selected support and odd parity. An explicit sparse multiplication costs its actual referenced entries. |
| Checking a tuple refusal | Read the true tuple and its proposed image; query the indexed relation for absence. A sorted table gives logarithmic search in the tuple count, with tuple-comparison cost charged. |
| Checking a general refusal tree | Visit every certified branch and leaf. The certificate can be factorial. |

The interface can keep all selections in a single bit vector and all views as references to it. That implementation establishes consistency; it does not erase the visible cost of registration. Labels and indices require space proportional to their number and identifier length. A native operation that compares a whole high-dimensional metric in one gesture would be a different reader-cost model.

A witness overlay also has a cost: displaying a source tuple and its image repeats up to twice its arity in element handles, plus the relation label and the missing-entry result. It is transient evidence, not an uncounted permanent auxiliary role.

## 12. Verification and scope of closure

The supplied executable uses exact binary arithmetic and rational squared distances for its mathematical checks. It separately derives source automorphisms and the permutations admitted by the displayed constraints. It checks small full landmark-permutation sets for the universal fallback, binary distance closure, parity-tree counts, the matrix family and its dropped equation, local-name changes, partial placement certificates, and forced versus nonforced auxiliary motion.

The interactive atlas provides both successful common placements and inspectable refusals. Its source checker enumerates the explicit small source table independently of the panel checker. Local panel success with incompatible helper images is refused globally.

Run the completed audits with:

    python3 verify_q139.py --output checks.json
    node Q139-atlas-check.js --export-diagram

For the full seven-pair source, all \(3^7=2187\) partial placements were checked: 1347 extend and 840 have checked refusal certificates. After dropping the equation, 1683 extend and 504 have checked refusal certificates. The source and depiction admit respectively 16 and 32 original moves. The interactive three-pair ambiguity example has four legal original moves and eight full depiction matches, correctly retaining two auxiliary completions for each original move.

The general builder is also supplied:

    python3 q139_build.py --input q139-example.json --output q139-example-built.json --html q139-example-atlas.html

It accepts explicit sorted relational tables, emits the exact universal metric and an inspectable figure, and supplies binary alternatives when applicable. The example exercises repeated argument positions, a nullary relation and a refused partial placement. Its identifiers have no geometric interpretation. The builder's source witnesses can be checked independently from its generated metric.

The interactive logic and transcript checks run under Node with a minimal document adapter. The static registration figure was rendered directly from its SVG geometry. A browser layout run was not available, so these checks are not described as browser testing.

The resolution does not leave an unrestricted design-optimality problem disguised as a solved one. What is proved is:

1. An exact depiction and independent source-certificate procedure for every input in the contract.
2. An exact original-distance criterion for every finite source, and an explicit linear-algebra criterion for distinguished pairs.
3. Optimal residual orientation counts and a finite design decision under the declared no-helper panel convention.
4. An exact auxiliary-pair/dimension/mark tradeoff under the broader paired-role convention, including the distance-assisted and shared-parity competitors.
5. An explicit finite synthesis test for other paired-role inputs and attainable linear-size constructions for both growing trials.

The source data alone do not assign a scalar exchange rate between dimension, marks, orientation channels, registration and evidence search. The result therefore returns those costs separately. The proved comparison does not depend on an invented human-attention weight.

## Project references

The request's three project references were read at commit 7b25227:

- [Q09: incidence constructions and the fixed-dimensional rigid-motion obstruction](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/7b25227/archive/docs/research/addressed/Q09.md).
- [Judging diagram quality: declared observations, finding evidence, and comparisons between media](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/7b25227/docs/domain-problems/diagram-quality.md).
- [Finite-model choices: automorphism invariance, selections, and alignment across views](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/7b25227/archive/docs/research/addressed/finite-model-choices.md).

All the constructions, equivalences and resource bounds used to resolve Q139 are proved here; the executable supplies reproducible finite audits.
