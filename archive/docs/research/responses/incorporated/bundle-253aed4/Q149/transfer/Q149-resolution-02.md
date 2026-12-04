# Q149 · Native choices, common integer elimination, and warranted diagrams

## Resolution

A constructive principle works on the two explicit families below. Starting from native relations or native vector equations, derive a finite integer system
\[
Az=b.
\]
Use **one Smith-normal-form calculation** to construct compatible witnesses or a contradiction involving the original obligations. Compute the additive order of
\[
\alpha=[b]\in\mathbb Z^m/\operatorname{im}A.
\]
That order determines a further design constraint: whenever an unordered collection of \(q\) native witnesses has the aggregation property proved below, it requires \(q\alpha=0\).

This gives a substantive distinction between the requested controls. The unordered pair has an obstruction of order two; its two-token orbit supplies a valid two-mark answer. The tangent-arrow problem on the sphere has an obstruction of infinite order; no continuous unordered multiset of any fixed positive finite size supplies arrows everywhere. The latter needs a changed domain, a retained chart label, or a different output type. A chart-labelled atlas and a section with specified punctures are constructed here.

The result is an existence theorem with constructive native decoding, not an assertion that every selection problem admits this translation. The native-to-integer proofs, the limits of the multiplicity inference, and the implementation limits are stated separately.

The bundle supplies complete code, 28 main native sources with certificates and query transcripts, further fresh sources, two worked figures, a command-line reader, and a self-contained interactive reader. The implementation uses the same functions in [affine.py](affine.py) for both families. The continuous frontend has no legacy global section or charge-routing solver.

## 1. The native problems, before any common notation

### 1.1 Discrete renaming

A source specifies a finite relational model \(M\):

- A finite set of tokens, with temporary names used to identify them in a file.
- Finite relation tables and optional exact rational numerical attributes.
- A finite formula defining legal **complete witness tuples**. Stage \(i\) can depend on the witnesses in positions \(1,\ldots,i-1\). An earlier prescribed witness is expressed by an additional native predicate.
- The intended comparison law: commute with every isomorphism carrying the relations, attributes, and native distinguished constants. The domain is the isomorphism class of \(M\).

The legal tuples form \(W(M)\). Its entries are ordered by their declared stage positions; the family of all legal tuples has no preferred element.

A renaming \(\phi:M\to N\) already determines how to transport a witness: apply \(\phi\) to every token in its tuple. A single rule must satisfy
\[
s(N)=\phi(s(M)).
\]
In particular every automorphism of \(M\) must fix \(s(M)\).

The membership conditions defining a legal tuple follow from the source mathematics. Requiring a single answer invariant under every renaming is the intended reading. It is a substantive promise: a figure retaining a naming frame or returning a set of tuples answers a changed request.

### 1.2 Continuous arrows

A source specifies:

- A compact semialgebraic surface \(X\), possibly with boundary, by finite rational-polynomial equalities and inequalities; a finite simplicial description is also allowed.
- A continuous semialgebraic matrix \(B(x)\), of constant rank \(N-2\), with the unit arrows in \(\ker B(x)\) as legal witnesses.
- Optionally a closed semialgebraic subset \(A_0\subseteq X\) of dimension at most one, and a specified continuous semialgebraic unit arrow \(s_{A_0}\) there. A compatible triangulation makes this subset a subgraph; “graph” here does not mean the graph of a function.
- The intended reading: one continuous arrow at every point, agreeing exactly with \(s_{A_0}\).

The theorem assumes that \(X\) and its rank-two kernel bundle are orientable. The algorithm checks this after deriving a triangulation and frames; their orientations need not be supplied. The \(1\times3\) nonzero normal-row case is automatically oriented in its fibres by the normal vector.

Legality is the pointwise equation
\[
B(x)v(x)=0,\qquad \|v(x)\|=1.
\]
Continuity and exact preservation of the earlier selection are additional promises.

There is no native canonical transport of an arrow along a path. Adding a connection would add information and impose a different law. Continuity compares nearby values through their original coordinates. Its obstruction can involve filling a two-dimensional region, even when every loop separately admits a closed choice.

### 1.3 What would be lost by making both problems a path graph?

For renaming, transport is specified by the isomorphism itself and stabilizers immediately constrain a mark. For continuous plane fields, the one-dimensional extension problem is always solvable: an oriented circle fibre is path-connected. The obstruction appears when the resulting boundary arrows must fill faces.

A graph recording only loop traversals loses those face-extension conditions. It therefore fails to distinguish the two sphere controls. The common method below keeps the distinct native comparisons until their exact integer equations have been derived.

## 2. The constructive theorem and the common operation

### 2.1 Supported families

**Family D.** Finite relational sources as above, with \(W(M)\ne\varnothing\), for which
\[
|W(M)|=p^k
\]
for a prime \(p\), and the derived automorphism action on \(W(M)\) admits an affine identification with \(\mathbb F_p^k\). A singleton is the zero-dimensional case. The affine identification is discovered by finite exhaustive search; it is not supplied in the source.

**Family C.** Compact orientable semialgebraic surfaces with orientable continuous semialgebraic rank-two kernel bundles, and a prescribed continuous semialgebraic section on a closed semialgebraic subset of dimension at most one. Every defining coefficient and function has a finite exact description over rational or explicitly encoded real-algebraic numbers.

These are unbounded families: token counts, tuple lengths, relations, surface topology, polynomial data, graph prescriptions, and winding degrees can vary. No list of anticipated answers is part of either definition.

**Theorem.** On either supported family there is a terminating construction that:

1. Derives local native parameters, all required compatibility equations, and an integer system \(Az=b\).
2. Proves that a compatible native selection exists exactly when this integer system is solvable.
3. Uses the same integer elimination to return either a solution and native decoder, or an exact contradiction excluding every selection under the original promises.
4. Computes an order-based necessary condition for fixed-cardinality plural outputs, with the native aggregation laws proved in Section 5.
5. Produces a usable native alternative on failure: invariant tuple orbits in Family D; prescribed-data-preserving punctured sections and a finite labelled atlas in Family C.
6. When minimum obligation deletion is requested, enumerates and certifies all minimum deletions under an explicitly specified block metric.

The proof consists of the arithmetic below and the two native compilation proofs in Sections 3 and 4. The alternative constructions are in Section 6. In particular, neither native frontend is permitted to answer the global existence question and merely wrap that answer in a common format.

### 2.2 Exact elimination

For \(A\in\mathbb Z^{m\times n}\), compute integer unimodular matrices \(U,V\) such that
\[
UAV=S=\operatorname{diag}(d_1,\ldots,d_r,0,\ldots,0),
\qquad 0<d_1\mid d_2\mid\cdots\mid d_r.
\]
Put \(\beta=Ub\). This Smith decomposition and its integer-solution criterion are standard [S1, S2]. With \(z=Vy\), the equation becomes \(Sy=\beta\). Consequently it has a solution exactly when
\[
d_i\mid\beta_i\quad(i\le r),\qquad
\beta_i=0\quad(i>r).
\]

On success choose \(y_i=\beta_i/d_i\) in the pivot positions and zero elsewhere. All integer solutions are
\[
z=z_0+\sum_{j=r+1}^{n}t_jVe_j,\qquad t_j\in\mathbb Z.
\]
The decoder interprets these integers in the native problem.

On failure choose a failed row \(\ell\) of \(U\). It certifies either
\[
\ell A=0,\qquad \ell b\ne0,
\]
or, for an integer \(d>1\),
\[
\ell A\equiv0\pmod d,\qquad \ell b\not\equiv0\pmod d.
\]
The latter follows from \(\ell A=d\,e_i^{\mathsf T}V^{-1}\). Applying \(\ell\) to an alleged solution gives an immediate contradiction. Its nonzero coefficients identify exactly which original obligations take part.

A rational left-kernel test is insufficient: the integer equation \(2q=1\) has a rational solution but no integer one. The modular branch is essential for renaming invariance.

### 2.3 The order calculation

The system is solvable exactly when \(\alpha=[b]\) vanishes in \(\operatorname{coker}A\). If any \(\beta_i\ne0\) for \(i>r\), its order is infinite. Otherwise
\[
\operatorname{ord}(\alpha)
=\operatorname{lcm}_{1\le i\le r}
\frac{d_i}{\gcd(d_i,\beta_i)}.
\]
The order of zero and the empty least common multiple are one. The formula follows directly by asking for the least positive \(q\) such that \(d_i\mid q\beta_i\) for every pivot row.

This calculation determines a visible design choice once the native aggregation lemma has been proved:

| Arithmetic result | Warranted design consequence |
|---|---|
| Order one | Decode and draw one compatible mark. |
| Finite order \(d>1\) | A compatible fixed-size plural mark must have size divisible by \(d\); native reconstruction must still prove that a proposed size works. |
| Infinite order | Every positive fixed-size plural mark governed by that aggregation law is excluded; show an explicitly changed domain, retained choice, or different output type. |

This is a common inference performed on native-derived inputs. It is stronger than deciding two unrelated examples and calling both answers “sections.”

### 2.4 What the checker establishes

The checker verifies exact integer types and dimensions; unimodularity of \(U,V\); \(UAV=S\); divisibility order; \(\beta=Ub\); the exact obstruction order; and the proposed solution or contradictory row combination. If a certificate names a Smith row, the checker verifies that annotation against the actual row of \(U\).

A short negative certificate can be checked without trusting the Smith computation: multiply \(\ell A\) and \(\ell b\) and check the equality or residue. Establishing the **exact order**, rather than a lower bound, uses the full verified decomposition.

Both native checkers reconstruct their translation from the original source. This is exact certificate checking, not a proof-assistant formalization or an independent implementation of all arithmetic.

## 3. Deriving the discrete equations from native data

### 3.1 Enumerate full legal tuples and native comparisons

Evaluate the source formulas over the finite universe. Stage constraints are evaluated with their already assigned variables; the complete legal tuples are retained. Choosing an earlier stage greedily is not allowed.

Enumerate token bijections and test preservation of every relation, rational attribute, and distinguished native constant. This derives \(G=\operatorname{Aut}(M)\), together with its permutation action on \(W(M)\). No action table is supplied by the source.

For canonicalization, derive invariant token profiles from attributes, unary predicates, and distinguished constants. Enumerate the remaining permutations within equal-profile classes and minimize the full relational encoding. Temporary names do not enter this encoding.

Fix the native vocabulary and witness law when asserting naturality. Changing a formula, a prescribed stage, or a compatibility law changes the problem; a canonical encoding of the underlying relation tables alone does not identify those different requests.

### 3.2 Recognize affine coordinates without solving fixedness

Test the cardinality condition and enumerate bijections
\[
\kappa:W(M)\longrightarrow\mathbb F_p^k.
\]
One tuple may be placed at zero: translating an affine chart makes this normalization harmless. For each derived action \(g\), compute its only possible affine expression from its values at \(0,e_1,\ldots,e_k\):
\[
g(y)=L_g y+t_g.
\]
Check this expression at every field vector. A bijective affine expression has invertible linear part.

The implementation recognizes actions using a derived generating set and then emits the verified action of every automorphism. It does not first test for a common fixed tuple. Exhausting the finite chart search proves that this particular affine-recognition hypothesis fails; it is not an impossibility certificate for arbitrary natural selections.

### 3.3 Compile fixedness to integers

An invariant witness must satisfy
\[
(L_g-I)y=-t_g\pmod p
\]
for every derived automorphism. For each nontrivial scalar congruence introduce one integer slack variable:
\[
(L_g-I)y-pq_g=-t_g.
\]
Stack the rows. The result has the form
\[
A=[\,B\mid-pI\,].
\]
Tautological scalar rows may be omitted. Each row records the original token permutation and affine coordinate that produced it.

An integer solution reduces modulo \(p\) to a point fixed by every native action and hence to a legal complete tuple through \(\kappa^{-1}\). Conversely, every native fixed tuple supplies field coordinates, integer lifts, and suitable slack values. Thus the common integer problem is exactly equivalent to native fixedness.

### 3.4 Why one canonical solution gives a rule under every renaming

Let \(c_M:M\to C\) be the derived isomorphism to the canonical model, and let \(w_C\) be a canonical tuple decoded from a common-solver solution. Return
\[
s(M)=c_M^{-1}(w_C).
\]
Two possible canonical isomorphisms differ by an automorphism of \(C\); this fixes \(w_C\). Therefore the answer is independent of a canonicalization tie.

For an isomorphism \(\phi:M\to N\), the map \(c_N\phi c_M^{-1}\) is an automorphism of \(C\). It fixes \(w_C\), giving
\[
s(N)=\phi(s(M)).
\]
This proves the full renaming promise, not merely fixedness at one filename.

The integer kernel also recovers the entire native solution family: project the particular solution and kernel generators modulo \(p\), take their finite additive closure, and decode every resulting field vector. This uses the common solver's solution lattice.

### 3.5 Dependence on the discovered chart

Different valid affine charts can select different particular natural rules. For a distinctly scored pair, both the minimum-score and maximum-score rules are possible. The theorem does not invent a unique preference.

The existence verdict and full native fixed-tuple family are chart-independent. In this prime-field frontend the order is also chart-independent: \(-pI\) implies \(p\alpha=0\), while the native equivalence determines whether \(\alpha=0\). Hence its order is one on YES and exactly \(p\) on NO. The prime is determined by \(|W|=p^k\).

Do not extend that argument to arbitrary finite abelian encodings. The same four-cycle can act by translation on \(\mathbb Z/4\), producing an obstruction of order four, or affinely on \(\mathbb F_2^2\), producing order two. Mere equivalence of solvability does not identify arbitrary cokernel classes. A third frontend needs its own invariance theorem.

## 4. Deriving the continuous equations from native matrix data

### 4.1 Derive a finite triangulation and local frames

For semialgebraic input, compute a finite triangulation \(h:|K|\to X\) compatible with \(A_0\). Effective semialgebraic triangulation is available; its substantial decomposition cost is charged [S3]. The triangulation is derived domain data, not a supplied collection of local witness rules.

Check that the vertex links are circles or intervals and derive a coherent orientation of the surface. Exact real-algebraic tests check constant rank and the prescribed section's legality and continuity. If a function is specified by polynomial equations for its graph, first check totality and uniqueness on its declared domain; this applies to \(B\), the prescribed arrow, and other function inputs.

Let \(P(x)\) be orthogonal projection onto \(\ker B(x)\). On a patch where \(R\) consists of \(N-2\) independent rows spanning the row space of \(B\),
\[
P=I-R^{\mathsf T}(RR^{\mathsf T})^{-1}R.
\]
Different independent row choices give the same projector. Its entries have effective semialgebraic descriptions; a finite branch on the first nonzero row minor defines this same global \(P\). It is continuous because a valid row minor remains valid near each point. For \(N=2\), take \(P=I\).

For coordinate vectors \(e_i,e_j\), the positive Gram determinant
\[
\Delta_{ij}
=(e_i^{\mathsf T}Pe_i)(e_j^{\mathsf T}Pe_j)
-(e_i^{\mathsf T}Pe_j)^2>0
\]
certifies that \(Pe_i,Pe_j\) form a plane basis. At every point some pair works. Compactness gives a finite cover by these positive guards. Repeatedly barycentrically subdivide the derived simplicial complex until every closed triangle lies in one guard. Exact quantified tests verify the condition; the mesh tends to zero, so the open-cover property proves termination.

Gram–Schmidt gives a frame \(F_f=(f_f,g_f)\) on each triangle. Determine signs of frame transitions on common edges and propagate orientations. Failure of a consistent fibre orientation is outside the stated theorem. On an oriented kernel plane define the quarter-turn by \(Jf_f=g_f\) and \(Jg_f=-f_f\). Oriented orthonormal frame changes commute with this rotation, so \(J\) is independent of the frame. For a nonzero normal \(n\in\mathbb R^3\), it is \(Jv=\widehat n\times v\); the normal itself supplies the orientation.

Thus frames and transitions are outputs of native matrix calculations.

### 4.2 The executable affine-normal construction

The implementation specializes this step to a rational affine normal on each triangle:
\[
n(\lambda)=\lambda_0n_0+\lambda_1n_1+\lambda_2n_2.
\]
It computes the exact minimum-norm point \(h\) of the convex hull of the three rational normal vectors. If \(h=0\), the promised rank fails somewhere on the triangle. Otherwise
\[
h\cdot n_i\ge\|h\|^2>0.
\]
Choose a coordinate axis \(e_j\) with \(a=h\times e_j\ne0\). Then
\[
p=n\times a,\qquad q=n\times p
\]
are nonvanishing perpendicular plane vectors. Indeed \(h\cdot a=0\) while \(h\cdot n>0\), so \(n\) cannot be parallel to \(a\). Normalizing \(p,q\) gives an oriented orthonormal frame.

This calculation works on the whole closed triangle without guessing a local arrow and testing sampled points. No refinement is needed for this particular affine-normal guard.

### 4.3 Construct the initial section on vertices and edges

Keep every prescribed vertex arrow and every prescribed edge path. Choose a legal arrow at each remaining vertex from a derived frame.

On each free edge, express its two endpoint arrows in a derived plane basis. Connect their nonzero coordinate pairs by a straight segment. If they lie on opposite rays, use an intermediate quarter-turn coordinate pair and two segments. None of these segments meets zero. Normalization gives a legal continuous edge path with the required endpoints.

In the executable case these are rational polynomial raw vectors; their Euclidean normalizations are the actual arrows. The checker verifies perpendicularity as a polynomial identity, nonvanishing by exact real-root tests, and positive-ray equality at every join.

This construction does not solve the global problem. It solves only the local path problem, whose endpoints were already fixed.

### 4.4 Compute the face winding and derive the common system

For each oriented face \(f\), express its boundary arrow in \(F_f\) and compute its integer degree \(c_f\). The executable computes signed crossings of a rationally chosen ray by nonvanishing polynomial coordinate paths, including root multiplicities and endpoint handling. Positive coordinate rescalings preserve the degree.

For a general nonzero semialgebraic coordinate path \(w\), dyadically subdivide until \(w(t_i)\cdot w(t)>0\) throughout every interval starting at \(t_i\). Exact quantified positivity tests certify these conditions; continuity and a positive minimum norm prove termination. Each path segment and its endpoint chord lie in the same open half-plane, so their straight homotopy avoids zero. The resulting algebraic polygon has the same degree, computed by exact ray crossings. The unique angle increment within each half-plane, evaluated by the two-argument arctangent of dot and determinant, also constructs an evaluable real lift. Corrected edges add their explicit \(2\pi u_et\) increments.

Orient each edge once. Let \(D_{fe}\in\{-1,0,1\}\) be the incidence of the free edge \(e\) in the boundary of \(f\). Prescribed edges have no correction variable.

Adding \(u_e\in\mathbb Z\) full turns along a free edge changes its arrow to
\[
s_e^{u}(t)=
\cos(2\pi u_et)s_e(t)+
\sin(2\pi u_et)J s_e(t).
\]
It fixes both endpoint arrows. The resulting boundary degree on face \(f\) is
\[
c_f+\sum_eD_{fe}u_e.
\]
Therefore the native frontend emits
\[
Du=-c.
\]
This is the same integer interface as before, with \(A=D\) and \(b=-c\). There is no surface-specific global decision between compilation and the common solver.

### 4.5 Sufficiency: an integer solution gives actual arrows everywhere

A solution makes every corrected face boundary have degree zero. Its circle coordinate admits a closed real angle lift \(\theta_f\).

Write a triangle as radial segments from its barycenter to its boundary. For barycentric coordinates \(\lambda\), set \(r=1-3\min_i\lambda_i\). When \(r>0\), the boundary point has coordinates \(y_i=(\lambda_i-(1-r)/3)/r\). Define
\[
\Theta_f(r,y)=\theta_f(y_0)
+r\bigl(\theta_f(y)-\theta_f(y_0)\bigr).
\]
At the center the expression is independent of \(y\); at the boundary it equals the prescribed lift. Return
\[
v_f(x)=
\cos\Theta_f(x)\,f_f(x)+
\sin\Theta_f(x)\,g_f(x).
\]
This is a legal continuous arrow. Adjacent triangles use the same already constructed edge arrow, so their original-coordinate answers agree exactly. Every prescribed arrow is retained.

### 4.6 Necessity: every continuous selection yields an integer solution

Suppose a global continuous native section \(v\) exists. At every free vertex choose a real rotation angle carrying \(v\) to the compiler's vertex arrow. Choose angle zero at prescribed vertices and extend the vertex angles piecewise affinely. Rotating \(v\) by this continuous function preserves legality and all of \(A_0\), while matching every compiler vertex value.

On each free edge, the ratio between the rotated hypothetical section and the initial compiler path is a based circle loop. Let \(u_e\) be its integer degree. The hypothetical face boundary extends over its face, so it has degree zero. Comparing degrees gives
\[
c_f+\sum_eD_{fe}u_e=0
\]
for every face. Hence \(Du=-c\).

The contradiction certificate therefore excludes every continuous native section, including sections outside the implementation's formula grammar. It does not merely reject the initially chosen local paths.

The integer kernel parameterizes all compatible **edge-turn assignments**. It does not enumerate all continuous sections: many sections give the same assignment. The theorem needs equivalence of existence, which the two directions establish.

### 4.7 Independence of auxiliary choices and the surface obstruction group

Changing the initial edge paths changes \(c\) by \(Dw\). Reversing cell orientations changes the corresponding signs and bases. Changing oriented triangle frames does not change a boundary degree by a nonzero amount, because the frame change extends over the face. Vertex changes are accounted for by the rotation argument. Thus the obstruction class is independent of these auxiliary choices, up to the stated orientation identification.

For this surface-and-subgraph family, every free interior edge column has one \(+1\) and one \(-1\); a free boundary edge column has a single \(\pm1\). Join faces across free interior edges. Within each resulting region the columns generate all differences of face basis vectors. A free boundary edge kills the remaining generator; otherwise one free integer generator remains. Therefore
\[
\operatorname{coker}D\cong\mathbb Z^r
\]
where \(r\) counts regions with no free boundary edge. The coordinates of \([c]\) are the region sums. This proves that every nonzero obstruction in this family has infinite order.

The cochain is the relative Euler obstruction; ordinary obstruction theory gives the same baseline [S4]. The native proof above supplies the actual construction and completeness argument.

## 5. The shared multiplicity inference, with its exact limits

A plural answer here means an unordered multiset of a fixed positive number \(q\) of complete native witnesses. Repeated entries count with multiplicity. This is a declared change of output type.

### 5.1 Finite affine witnesses

If an invariant multiset has coordinate sum \(Y\), an affine comparison transforms that sum as
\[
Y\longmapsto L_gY+q\,t_g.
\]
Invariance implies
\[
(L_g-I)Y=-q\,t_g\pmod p.
\]
With the same slack columns, this is \(Az=qb\). Thus \(q\alpha=0\) is necessary.

It need not be sufficient. In an affine torsor \(\mathbb F_2^k\) with all affine symmetries, translations force the same multiplicity at every point. The obstruction order is two, but the smallest invariant nonempty multiset has \(2^k\) entries.

The exact finite reconstruction is elementary and native: invariant subsets are unions of automorphism orbits, and invariant multisets have constant multiplicity on each orbit. If the orbit sizes are \(o_1,\ldots,o_s\), the possible multiset sizes are exactly
\[
\left\{\sum_{i=1}^s n_i o_i:
n_i\in\mathbb Z_{\ge0},\ \sum_i n_i>0\right\}.
\]
The smallest nonempty size is \(\min_i o_i\). Return every minimum-size orbit as an alternative; no preferred repair was supplied.

### 5.2 Continuous oriented-circle witnesses

In a local oriented frame, multiply the \(q\) unit complex coordinates of an unordered multiset. The product is continuous and independent of its ordering, including at coincidences. Under a frame change by \(g\in S^1\), it changes by \(g^q\). It therefore defines a unit section of the \(q\)-th tensor power.

The transition winding and face obstruction multiply by \(q\). Existence of the multiset consequently requires
\[
q[c]=0,
\]
equivalently \(q\alpha=0\).

For an **absolute** oriented circle bundle over a finite two-dimensional simplicial complex with the derived frame data, the condition is also sufficient. Solve the multiplied system, construct a section \(w\) of the tensor power, and take all \(q\) roots of \(z^q=w\) in each original fibre. A frame change carries the root set to the corresponding root set. This gives \(q\) distinct equally spaced arrows without ordering them. The native theorem here remains restricted to the surfaces in Family C.

### 5.3 A relative prescription must specify its product

For a prescribed section \(s_{A_0}\), the condition \(q[c]=0\) applies to plural outputs whose prescribed product is \(s_{A_0}^{\,q}\), including \(q\) copies of that arrow. It does not automatically apply to the weaker requirement that the original arrow remain one member.

A concrete counterexample prevents that overclaim. Over the unit disk take the constant plane and prescribe the boundary arrow \((\cos t,\sin t)\), which has winding one. Nevertheless the two-multiset
\[
F(x,y)=
\left\{
(x,\sqrt{1-x^2}),\;
(x,-\sqrt{1-x^2})
\right\}
\]
is continuous on the whole disk, consists of unit arrows, and has the prescribed arrow as a member at every boundary point. Its complex product is identically one. At \(x=\pm1\) the two entries coincide with multiplicity two.

For a different plural boundary prescription, compute the obstruction of **its own product**. The present theorem does not identify all those different contracts.

Similarly, the multiplication argument does not decide arbitrary finite-set-valued answers whose cardinality changes. A product with fixed multiplicity is not defined by such a set alone. The absolute sphere result below concerns fixed-cardinality multisets, exactly as stated.

## 6. Constructive repairs and what repeated queries mean

### 6.1 One common deletion procedure

Partition equation rows into derived native obligation blocks. Use every nonidentity automorphism as a block in Family D, including blocks with no nontrivial scalar rows. Use one complete face-extension obligation per triangle in Family C.

Enumerate subsets of blocks by increasing cardinality. For each deletion, run the same integer solver on retained rows. Return all successful deletions at the first successful cardinality, together with certificates for every deletion of cardinality at most that minimum, including failed deletions at the minimum size. The checker verifies that enumeration, so a minimum claim does not rely on an unrecorded search.

The meaning of row deletion must be proved natively:

- Deleting a renaming block releases exactly that comparison requirement. The decoded tuple remains legal and respects every retained comparison, and therefore their generated subgroup.
- Deleting a face row permits a puncture at that face's barycenter. Its full boundary arrow and every prescription remain mandatory.

No pointwise legality constraint is silently deleted.

### 6.2 A punctured section and an atlas, explicitly

Solve the retained surface equations. On every face with zero residual, use the degree-zero filling from Section 4.5.

On a deleted face with residual degree \(r_f\ne0\), pull its boundary arrow radially inward in the local frame **without contracting the angle**. The circle-valued formula remains single-valued because jumps are integer multiples of \(2\pi\), but it has no continuous value at the center. This constructs one continuous section on the surface minus the listed centers.

Add a small open center chart strictly within each punctured face and choose its derived first frame vector there. These charts avoid the prescribed graph. Together with the punctured domain they cover the entire surface. On a center-chart overlap, the two valid local sections differ by a circle-valued function of winding \(r_f\).

This supplies two usable alternatives:

| Reader contract | Same original point queried twice |
|---|---|
| Global success | The same native arrow, including when reached through different incident triangles. |
| Punctured rule | The same arrow wherever defined; a listed center is outside the domain. |
| Chart-labelled atlas | The same arrow for the same point and chart; different chart labels may return different legal arrows. |
| Invariant tuple orbit | The same unordered set of complete tuples; no individual tuple is selected. |
| Retained naming frame or selected law-repair witness | The answer depends on that retained extra input; changing it can change the mark. |

A cut label alone need not break a symmetry. For the unordered pair, deleting its swap leaves one possible cut, still fixed by the original exchange; arbitrarily choosing a token from that cut does not restore the original naturality promise. The complete collection of cuts paired with each cut's complete native solution family is natural. A particular member retains an additional choice.

### 6.3 What minimum means

For a surface, each closed free-edge region with nonzero winding sum needs at least one punctured face; one suffices. Thus the minimum puncture count is the number of such bad regions. All minimum face cuts select one face from each. Valid subdivision preserves this count but changes face identifiers, possible puncture locations, and the number of displayed alternatives.

For discrete comparisons, using the full automorphism set prevents a generator-list choice from silently changing the cost. Replacing the obligation blocks by a different grouping still changes the metric. The construction promises a minimum under its stated metric, not a unique aesthetically optimal figure.


## 7. The required controls, derived in original terms

### 7.1 Unordered pair and carried scores

For the unordered pair \(\{\text{amber},\text{birch}\}\), the source permits either singleton and every renaming. Permutation testing derives the exchange. In the discovered \(\mathbb F_2\) coordinate it acts as
\[
y\mapsto y+1.
\]
Fixedness requires \(0=1\pmod2\). The compiled equality is \(-2q=-1\). Its obstruction has order two.

Every legal singleton is moved by the exchange, while the unordered set of both complete singleton tuples is fixed. The orbit calculation proves that this is the minimum nonempty plural answer. Repeating the unframed query returns that same two-element set.

Now attach the exact scores
\[
\operatorname{score}(\text{amber})=7/3,\qquad
\operatorname{score}(\text{birch})=2/3.
\]
The exchange no longer preserves the scored structure. Both minimum-score and maximum-score rules are natural. A rule demanding the smaller score chooses birch; naturality alone does not demand that rule.

Under the harmless renaming
\[
\text{amber}\mapsto\text{zz},\qquad
\text{birch}\mapsto\text{aa},
\]
the minimum maps birch to aa and the maximum maps amber to zz. Alphabetical minimum would choose amber before renaming and aa afterwards, although amber maps to zz. The failed equation is in original token identity, not an aesthetic objection to sorting names.

These calculations and both score readings are checked in [draw_common.py](draw_common.py). The source itself supplies scores, not a preferred selection.

### 7.2 Sphere at \(a=0\): derive the missing two-dimensional information

Take
\[
X=S^2,\qquad n(x)=x,\qquad
W_x=\{v:x\cdot v=0,\ \|v\|=1\}.
\]
The native equations define a circle at every point.

For a pole \(a=\pm e_3\), derive the reflection
\[
H_a(x)=I-\frac{(a+x)(a+x)^{\mathsf T}}{1+a\cdot x},
\qquad x\ne-a.
\]
It sends \(a\) to \(-x\). Define oriented frames
\[
F_N=H_{e_3}(e_1,e_2),\qquad
F_S=H_{-e_3}(e_1,-e_2).
\]
Direct multiplication using \(x\cdot x=1\) verifies their orthonormality, perpendicularity to \(x\), and orientation \(f\times g=x\). These identities are checked symbolically in the figure generator.

On the equator \(x=(\cos\theta,\sin\theta,0)\),
\[
F_N^{\mathsf T}F_S=\operatorname{Rot}(2\theta+\pi).
\]
This matrix converts S-frame coordinates to N-frame coordinates. Its angle increases by \(4\pi\) in one equatorial traversal, so its degree is two.

Choose \(f_N\) along the equator. It has boundary degree zero in the northern frame and degree two in the southern boundary orientation. A free equatorial turn \(t\) adds opposite signs on the hemispheres. The derived system is
\[
\begin{pmatrix}1\\-1\end{pmatrix}t
=
\begin{pmatrix}0\\-2\end{pmatrix}.
\]
The common solver returns the row combination \((1,1)\):
\[
0=-2.
\]
The obstruction has infinite order. This proves the global impossibility directly; it is the usual hairy-ball obstruction in native coordinates.

For an actual repair, use \(-f_N\) on the sphere minus the south pole and \(f_S\) on a small south-pole chart. In oriented southern coordinates
\[
x=\frac{(2r\cos\theta,-2r\sin\theta,r^2-1)}{1+r^2},
\]
the coordinates of \(-f_N\) in \(F_S\) are exactly
\[
(\cos2\theta,\sin2\theta).
\]
This identity is checked symbolically. It explains the twice-winding discrepancy shown in the repair figure. At the same overlap point, changing the retained chart can change the arrow.

A fixed \(q\)-multiset would have a product transition of degree \(2q\ne0\). Therefore no fixed positive finite cardinality repairs the absolute sphere request while retaining continuity and legal tangent arrows.

### 7.3 Sphere at \(a=2\): derive a global guard

Now
\[
n(x)=x+2e_3,\qquad n_3\ge1.
\]
Project \(e_1\) onto the native plane:
\[
w(x)=e_1-n(x)\frac{n_1(x)}{n(x)\cdot n(x)}.
\]
Then \(n\cdot w=0\), and
\[
\|w(x)\|^2=
\frac{n_2(x)^2+n_3(x)^2}{n(x)\cdot n(x)}>0.
\]
Thus
\[
v(x)=w(x)/\|w(x)\|
\]
is a continuous global legal arrow. Its restriction to the hemisphere boundaries extends over both hemispheres, giving cochain \((0,0)\). The same incidence matrix with zero right-hand side returns YES and order one.

For both values of \(a\), restricting to any loop gives an oriented circle bundle over a circle. Choose an arrow at its vertex and extend along the interval with matching endpoints in a trivialization; path-connectedness of the circle fibre permits this. There are no face-extension conditions on that loop. Consequently a loop-existence test cannot distinguish the two values of \(a\); the derived two-dimensional winding does.

### 7.4 The smooth sphere and the executable octahedral fields

Both smooth controls belong to Family C. The general semialgebraic triangulation frontend is a mathematical construction, not the implemented JSON matrix parser. The executable normal-field examples use the octahedron with affine normal \(m(q)=q+ae_3\).

For \(a=0\), the radial map \(x=q/\|q\|\) gives exactly the same perpendicular plane. For \(a=2\), the two plane equations are different and require an explicit transport.

Put \(r=\|q\|\), so \(1/\sqrt3\le r\le1\), and \(n=x+2e_3\). Then
\[
m\cdot n=r+4+2x_3(r+1)\ge2-r\ge1.
\]
For a unit \(v\in m^\perp\), define
\[
T_q(v)=
\frac{v-n(v\cdot n)/(n\cdot n)}
{\|v-n(v\cdot n)/(n\cdot n)\|}.
\]
If its numerator vanished, \(v\) would be parallel to \(n\), contradicting \(m\cdot v=0\) and \(m\cdot n>0\). Thus \(T_q\) continuously transports every executable arrow into the exact requested sphere plane. The inverse base map is
\[
q=x/(|x_1|+|x_2|+|x_3|).
\]
The interactive sphere reader instead evaluates the direct smooth formulas above.

## 8. Joint comparisons, earlier witnesses, and changed laws

### 8.1 A native graph derives the conflicting comparisons

Supply four vertices \(a,b,c,d\) and only the undirected edge relation
\[
E=\{(a,b),(b,a)\}.
\]
Any vertex is a legal mark. The source supplies no partition into cases. Its automorphism calculation derives the exchange of the two adjacent vertices and the independent exchange of the two isolated vertices.

Let \(\sigma\) exchange \(a,b\) and \(\tau\) exchange \(c,d\). Each single comparison is satisfiable:
\[
\operatorname{Fix}(\sigma)=\{c,d\},\qquad
\operatorname{Fix}(\tau)=\{a,b\}.
\]
Use the verified affine coordinates
\[
a=(0,0),\quad b=(1,0),\quad
c=(0,1),\quad d=(1,1).
\]
The actions become
\[
\sigma(x,y)=(x+y+1,y),\qquad
\tau(x,y)=(x+y,y).
\]
Their fixedness equations require \(y=1\) and \(y=0\) modulo two. One display of the common integer system is
\[
\begin{pmatrix}
1&-2&0\\
1&0&-2
\end{pmatrix}
\begin{pmatrix}y\\q_0\\q_1\end{pmatrix}
=
\begin{pmatrix}0\\1\end{pmatrix}.
\]
Subtract the first row from the second: the left side is even and the right side odd. This is the shared modular certificate with \(\ell=(-1,1)\) and modulus two.

The implementation separately solves each generator subsystem and their union using the common solver. It does not infer joint feasibility from the individual results. The full source also requires the product comparison; all three nonidentity automorphisms are used in the global matrix and repair metric.

There are exactly two minimum invariant plural answers:
\[
\{a,b\},\qquad \{c,d\}.
\]
Under the full-comparison deletion metric, two of the three nonidentity comparison blocks must be released. Exactly two minimum deletions work. Retaining only the endpoint swap permits the two isolated vertices, and vice versa.

The first worked figure uses the equivalent two-unary-relation version to make the same equations visible. The binary-graph source demonstrates that even the two vertex classes can be derived.

### 8.2 A later witness depends on an earlier one

The native model has two distinguished tags \(L,R\), members \(a,b\) of \(L\), and members \(c,d\) of \(R\). Native predicates distinguish \(c\) from \(d\), while \(a,b\) can be exchanged. Legal complete tuples are
\[
(L,a),\ (L,b),\ (R,c),\ (R,d).
\]
The first stage chooses a tag; the second must be a member of that tag.

| Earlier promise | Pointwise legal complete tuples | Common decision | Available reading |
|---|---|---|---|
| First tag free | All four | YES | Either complete tuple beginning with \(R\) |
| Preserve first tag \(L\) | \((L,a),(L,b)\) | NO, order two | Return both tuples, or retain an additional member choice |
| Preserve first tag \(R\) | \((R,c),(R,d)\) | YES | Either invariant complete tuple |

Both prescribed cases remain pointwise solvable. The changed answer follows from preserving the earlier witness, not a failure to find a legal second mark.

A plural result is a set of complete tuples. Replacing it by independent sets of first and second coordinates would erase the Member dependency and can admit illegal combinations.

### 8.3 A continuous earlier prescription can create a conflict with zero total sum

The internal-ring example has constant plane \(e_3^\perp\), an outer prescribed arrow, and an internal prescribed loop. Keeping the internal selection partitions the free-edge comparison system into two closed regions with exact winding sums \(-1\) and \(+1\).

Their total is zero, but each region has its own unsatisfied obligation. The shared matrix has no solution. It requires two punctured faces, one in each region; all 32 minimum face choices are returned.

Release only the internal-loop prescription while retaining the outer prescription and every pointwise plane. The formerly fixed edges become free correction variables. Their new columns permit cancellation between the two regions, and the common solver returns a continuous global arrow. The legal circle at every point is unchanged.

This also shows why replacing the full matrix by one global winding total is unsound.

### 8.4 Change the law and change the presentation

For the unordered pair, keeping an explicit token-enumeration frame and requiring only identity comparisons gives YES without changing either token's pointwise legality. It is a rule on framed input. In the fresh graph control, reversing the retained frame changes the particular answer from \(a\) to \(b\); the transcript records both frames.

By contrast, a carried renaming of the distinctly scored input is harmless. The implemented canonicalization returns precisely the transported chosen token, and its entire solution family transports as well.

For continuous data, an orientation-preserving ambient coordinate change transports a constructed arrow by that same linear map. Recomputing auxiliary coordinate axes can choose a different valid section. Continuity alone does not demand a uniquely rotation-equivariant section. The torus rotation and annulus-subdivision checks preserve native legality and the existence verdict; they do not claim equality of independently chosen gauge conventions.

## 9. How the inference produces the figure

The source gives native relations, equations, and the required reading. The construction gives the following renderable data:

| Derived datum | Visible interpretation |
|---|---|
| Decoded tuple or arrow | A selected native token tuple, or an arrow in original coordinates |
| Native comparison and residual | A renaming map or a common-edge query with its two actual answers |
| Nonzero entries of a contradictory \(\ell\) | The comparisons or faces participating in the impossible conjunction |
| Residue or nonzero winding sum | The numerical reason all corrections fail |
| Obstruction order and native orbit reconstruction | Which fixed plural sizes are excluded and which complete tuple sets actually work |
| Deleted face obligations | Explicit omitted centers and the retained chart labels needed to cover them |
| Complete solution family for a law deletion | Every native tuple permitted by the changed law |

The renderer uses token identifiers, ordered tuple slots, vector coordinates, face adjacency, and the integer proof data. It can lay out tokens by their canonical indices and draw source relations separately from plot coordinates. Such positions do not become native data. A general surface can be displayed as a triangle atlas with incidence labels and original-coordinate arrow queries; the displayed finite sample is not the proof of continuity.

The mathematics determines whether a singleton, a plural answer, or a labelled local answer is warranted, and which native relations support that decision. It does not determine a unique font, colour, or page layout. The fixed renderer supplies those presentational conventions without requiring a drawing vocabulary from the input author.

![The same integer inference applied to discrete comparisons and sphere extension](common-inference.png)

The first figure displays the two native derivations, the actual integer contradictions, the common order calculation, and its different repair consequences. In its lower-right inset the blue directions are coordinates of a punctured sphere section in a local frame; they are not claimed to be ambient vectors drawn at planar positions.

![The pair and exact smooth-sphere controls](native-controls.png)

The second figure distinguishes the unscored pair, carried numerical scores, the failed \(e_1\) projection at \(a=0\), and the nonvanishing projection at \(a=2\). The failure of that one projection is not used to prove hairy-ball; the degree-two certificate supplies the universal negative conclusion.

## 10. Implementation and fresh native inputs

### 10.1 Files and data flow

| File | Responsibility |
|---|---|
| [affine.py](affine.py) | Shared Smith solver, exact certificate checker, order calculation, complete minimum-block search |
| [discrete.py](discrete.py) | Native finite formulas, canonicalization, automorphisms, affine recognition, compilation and tuple decoding |
| [surface.py](surface.py) | Native surface compilation, shared-certificate checks, puncture decoding and readers |
| [plane_engine.py](plane_engine.py) | Local matrix, frame, polynomial-path, winding and arrow-evaluation arithmetic; no global solver |
| [fixtures_discrete.py](fixtures_discrete.py), [fixtures_surface.py](fixtures_surface.py) | Complete source constructors with variable sizes, windings and subdivisions |
| [build_examples.py](build_examples.py) | All 28 main source/compile/solve/check/query runs |
| [audit_discrete.py](audit_discrete.py) | Fresh binary-graph law change and exhaustive affine-chart audit |
| [reader.py](reader.py) | Native tuple/comparison queries and exact continuous arrow queries |
| [draw_common.py](draw_common.py) | Both figures and 45 exact native/algebraic checks |
| [build_reader.py](build_reader.py) | Self-contained HTML reader built from checked native data |
| [reader.html](reader.html) | Interactive comparison, tuple, multiplicity and exact-sphere controls |

The mathematical proof distinguishes global decisions from local frontend work. In code, both frontends actually call the same integer functions. Tests assert the absence of the removed surface global solvers and verify that traps named after those routines are unused.

### 10.2 A complete fresh finite source

This is native data, with no affine chart, action permutations, obstruction, diagram, or answer:

~~~json
{
  "name": "single_edge_graph",
  "tokens": ["a", "b", "c", "d"],
  "relations": {
    "Edge": {
      "arity": 2,
      "tuples": [["a", "b"], ["b", "a"]]
    }
  },
  "scores": {},
  "witness": {"variables": ["mark"], "formula": true},
  "compatibility": {"mode": "all_renamings"}
}
~~~

The bundle already supplies this source. From its directory, run:

~~~bash
python3 audit_discrete.py
python3 discrete.py solve fresh_discrete/single_edge_graph.source.json fresh_discrete/rebuilt_graph.certificate.json
python3 discrete.py check fresh_discrete/single_edge_graph.source.json fresh_discrete/rebuilt_graph.certificate.json
python3 reader.py fresh_discrete/single_edge_graph.source.json fresh_discrete/rebuilt_graph.certificate.json --witness 0 --comparison 1
~~~

The constructor derives four automorphisms, four complete witnesses, three integer rows and five integer variables. The shared solver returns NO of order two, and native orbit decoding gives precisely the endpoint pair and isolated pair.

The native grammar additionally supports boolean combinations, equality/inequality, relation membership, score comparisons, finite quantifiers, distinguished token constants, and stage predicates. The complete parser and its errors are in the code; there is no callback for a hidden subject-specific existence solver.

### 10.3 A fresh continuous input with changed winding and refinement

The following commands construct an annulus with degree-two prescribed arrows on both boundary curves, subdivide it once, solve it, check it, and query a fresh point and a common edge:

~~~bash
python3 fixtures_surface.py fresh_surface --annulus 2 2 --subdivisions 1
python3 surface.py solve fresh_surface/annulus_outer_2_inner_2_refined.source.json fresh_surface/annulus_outer_2_inner_2_refined.certificate.json
python3 surface.py check fresh_surface/annulus_outer_2_inner_2_refined.source.json fresh_surface/annulus_outer_2_inner_2_refined.certificate.json
python3 reader.py fresh_surface/annulus_outer_2_inner_2_refined.source.json fresh_surface/annulus_outer_2_inner_2_refined.certificate.json --face 16 --barycentric 1/7 2/7 4/7 --edge 8,10 --parameter 2/5 --digits 30
~~~

The resulting native input has 24 vertices and 32 triangles. Compilation gives 32 equations and 40 free-edge variables. The common result is YES of order one.

At face 16 and the stated barycentric point, the original normal is \((0,0,1)\). The actual returned arrow is
\[
\left(
-\cos\gamma,-\sin\gamma,0
\right),\qquad
\gamma=\frac47\arctan(1/2)+\frac{2\pi}{7},
\]
numerically
\[
(-0.39701012196345536,\,-0.9178142312355819,\,0).
\]
The displayed command returns identical edge-\(8,10\) answers at parameter \(2/5\) to all 30 printed digits. The separately recorded binary64 transcript has maximum discrepancy \(8.88\times10^{-16}\). Exact gluing follows from using the same certified edge function; numerical agreement is not the topological certificate.

Arbitrary rational barycentric queries are evaluated from the complete formula, not by interpolation among stored sample arrows. The exact-expression path and arbitrary-precision evaluation are available. For the general theorem, a native point \(x\) is localized through the derived semialgebraic homeomorphism \(h\); its finite graph equations determine the unique preimage. The executable accepts the simplex and barycentric coordinates directly.

### 10.4 Queries demonstrating the repair

For the pair, choose its nontrivial comparison:

~~~bash
python3 reader.py generated/unordered_pair.source.json generated/unordered_pair.certificate.json --comparison 1
~~~

The returned singleton candidate changes under the actual exchange; the returned plural alternative is the same unordered pair. The reader labels a legal candidate separately from a compatible answer.

For a selected minimum comparison-law repair:

~~~bash
python3 reader.py generated/single_edge_graph.source.json generated/single_edge_graph.certificate.json --comparison 1 --repair 1
~~~

The output identifies the released native permutations and the entire permitted tuple family. It reports whether an explicitly queried candidate satisfies the retained law. A manually requested but incompatible candidate is never labelled as a successful rule.

For the internal-ring obstruction, two queries at the same point expose the retained chart choice:

~~~bash
python3 reader.py generated/internal_ring_kept.source.json generated/internal_ring_kept.certificate.json --face 0 --barycentric 1/4 1/3 5/12
python3 reader.py generated/internal_ring_kept.source.json generated/internal_ring_kept.certificate.json --face 0 --barycentric 1/4 1/3 5/12 --local
~~~

The punctured section gives approximately
\[
(-0.9982034669914623,-0.05991526087921625,0),
\]
while the center-chart first vector gives \((-1,0,0)\). Both satisfy the original plane equation. Their discrepancy winds \(-1\) around that omitted center. Querying the punctured formula at the center itself reports its excluded domain; the local chart remains available.

### 10.5 Verification evidence

The native and shared tests pass, including all 28 main decisions, the entire minimum-repair collections used in the worked examples, changed prescriptions, fresh points, edge joins, renamed inputs, unsupported affine recognition, empty integer dimensions, and deliberate certificate tampering.

The browser-independent reader tests compare its embedded JavaScript with Python native and exact-formula calculations:

| Verification | Passed |
|---|---:|
| Shared arithmetic, discrete and continuous test methods | 29 |
| Focused native-reader CLI regressions | 4 |
| Supplied native certificates re-derived and checked, including fresh inputs | 31 |
| Exact checks used to derive the figures | 45 |
| Affine coordinate bijections examined in the audit | 220 |
| Recognized affine systems checked in that audit | 120 |
| Interactive native witness/comparison queries | 201 |
| Sphere reference queries against exact SymPy formulas | 12 |
| Numerical vector comparisons | 64 |
| Interactive assertions | 1,943 |
| Executed interface-handler events | 274 |

Interface events were tested in a Node DOM harness. No real-browser rendering or layout test is claimed. Both static figures were visually inspected.

Reproduction commands:

~~~bash
python3 -m unittest -v test_affine.py test_discrete.py test_surface.py test_reader_cli.py
python3 build_examples.py
python3 audit_discrete.py
python3 verify_bundle.py
python3 draw_common.py
python3 build_reader.py
node test_reader.js
~~~

The tested environment uses Python 3.12, SymPy 1.14.0, NumPy 2.3.5, and Matplotlib 3.10.8. Node runs the JavaScript tests. The checked versions and dependency installation command are recorded in the README and requirements file.

## 11. Measured examples and charged costs

### 11.1 Main construction results

All figures in this table are from the generated source/certificate/summary files. “Minimum marks” means the minimum size of a nonempty invariant set of complete tuples. It is not inferred from order alone.

| Native discrete source | Verdict | Order | Minimum marks |
|---|---|---:|---:|
| Unordered pair | NO | 2 | 2 |
| Distinctly scored pair | YES | 1 | 1 |
| Carried rename of scored pair | YES | 1 | 1 |
| Two native colour pairs | NO | 2 | 2 |
| Dependent stage, first tag free | YES | 1 | 1 |
| Dependent stage, first tag fixed left | NO | 2 | 2 |
| Dependent stage, first tag fixed right | YES | 1 | 1 |
| Pair with retained naming frame | YES | 1 | 1 |
| Four-point affine torsor | NO | 2 | 4 |
| Same torsor with a distinguished origin | YES | 1 | 1 |
| Unordered three tokens | NO | 3 | 3 |
| Three scored tokens, tied minimum legal | NO | 2 | 2 |
| Same tokens, one minimum made unique | YES | 1 | 1 |
| Four-vertex single-edge graph | NO | 2 | 2 |

The affine-torsor source uses only its native parallelogram relation. The origin and coordinate basis are not given unless the marked-origin variant expressly changes the input.

| Native continuous source | Verdict | Order | Minimum punctures on NO |
|---|---|---|---:|
| Octahedron, normal \(q\) | NO | Infinite | 1 |
| Octahedron, normal \(q+2e_3\) | YES | 1 | — |
| Disk, boundary winding 0 | YES | 1 | — |
| Disk, boundary winding 1 | NO | Infinite | 1 |
| Annulus, outer/inner winding \(1,1\) | YES | 1 | — |
| Annulus, outer/inner winding \(1,0\) | NO | Infinite | 1 |
| Three-boundary surface, windings \(2,1,1\) | YES | 1 | — |
| Three-boundary surface, windings \(1,1,1\) | NO | Infinite | 1 |
| Native affine-normal torus, parameter 1 | NO | Infinite | 1 |
| Same torus family, parameter 3 | YES | 1 | — |
| Coordinate rotation of the parameter-1 torus | NO | Infinite | 1 |
| Subdivided annulus with windings \(1,1\) | YES | 1 | — |
| Internal prescribed ring retained | NO | Infinite | 2 |
| Internal prescribed ring released | YES | 1 | — |

The sphere-family transport in Section 7.4 identifies exactly how to interpret the first two executable inputs as the requested smooth controls.

### 11.2 Translation is charged

For \(n\) tokens and \(r\) witness slots, naive tuple enumeration examines up to \(n^r\) tuples, with additional finite-quantifier work. Canonicalization and automorphism extraction examine up to \(n!\) labelings each. Invariant profiles reduce these counts in some inputs; the actual counts are recorded. Affine recognition can inspect \((|W|-1)!\) normalized bijections.

If \(g=|\operatorname{Aut}(M)|\) and \(|W|=p^k\), the finite matrix has at most \((g-1)k\) nontrivial scalar rows and one slack column per row. Every chosen affine identification and canonicalization cost belongs to the method, even though those coordinates are hidden in the final token diagram.

For a continuous source, charge rank and continuity tests, compatible triangulation, orientation checks, guard refinement, local path construction, exact root or half-plane tests, face degrees, and native point localization. The implementation's affine-normal input already supplies a simplicial native domain, so its measured decomposition cost excludes the general semialgebraic triangulation algorithm. That algorithm is not a free preprocessing assumption.

The common matrix then has one row per face and one column per free edge. Certificate sizes include the integer multipliers \(U,V\), which can be much larger than one short contradiction. Integer coefficient growth and exact determinant checks are additional costs; no fast-Smith asymptotic bound is claimed for this SymPy implementation.

Orbit closure, complete tuple-family decoding, arrow evaluation, and all retained repair labels also cost work.

### 11.3 Minimum repairs can dominate the computation

For \(b\) obligation blocks and minimum deletion size \(k\), the implemented minimum search examines
\[
\sum_{j=0}^k\binom bj
\]
systems and records them all. Its worst case is exponential. The number of minimum repairs itself can also be large.

For the single-edge graph it checks seven deletion subsets and returns two minimum repairs. The winding-one disk checks five subsets and returns four. The internal-ring example checks 79 subsets and returns 32 minimum repairs. The 44-face three-boundary negative example records all 44 one-face alternatives.

The main batch runs that search on every NO surface example and the small NO discrete comparison systems. The four-point affine torsor already has a complete four-mark orbit repair; an optional exhaustive optimum for deleting its full 23 nonidentity comparison blocks is not part of the reported computation.

Selected measured construction/check times and stored JSON sizes are:

| Input | Integer shape | Recorded seconds | Certificate bytes |
|---|---:|---:|---:|
| Unordered pair | \(1\times2\) | 0.0026 | 6,974 |
| Single-edge graph | \(3\times5\) | 0.0080 | 24,043 |
| Four-point affine torsor | \(40\times42\) | 0.1229 | 94,212 |
| Disk winding 1 | \(4\times4\) | 0.0855 | 35,897 |
| Parameter-1 torus | \(32\times48\) | 4.6889 | 5,616,027 |
| Three-boundary negative example | \(44\times52\) | 15.3238 | 9,448,667 |
| Internal-ring prescription | \(12\times12\) | 0.4857 | 840,290 |

These are single recorded runs on the supplied environment, including native construction, checking, reader transcripts, and applicable repair searches; they exclude JSON file writing and figure rendering. They are not general performance bounds. The 28 main certificate files total 22,952,717 bytes before ZIP compression.

### 11.4 Comparison with the ordinary symbolic methods

For the same finite sources, directly enumerate \(G\) and intersect the fixed-tuple sets. After the native action is known, this needs only \(g|W|\) tuple-image comparisons. It avoids factorial affine-coordinate recognition and the dense integer slack matrix. For the unordered pair, a single exchange argument is shorter than the whole general apparatus.

For the same oriented surfaces, the usual relative section obstruction is exactly the class of \(c\). After deriving it, free-edge region sums decide this particular surface family; a dual spanning tree constructs edge corrections. That graph calculation uses linear numbers of edge/face operations, with exact integer bit costs still charged. It also gives the minimum puncture count directly.

The common integer construction gives a uniform checked proof format, native provenance, a multiplicity calculation, and a reader that exposes the exact changed promise. The specialized symbolic methods can achieve the same mathematical answers with less work. No theorem of computational or human-performance advantage for drawing is asserted.

## 12. Relation to the three linked project engines

The comparison is with their documented source contracts at commit **c43868b**. Exact revision URLs and verified Git blob hashes are supplied in [sources.json](references/sources.json).

**Natural correspondences [P1].** This engine works with its finite constructor language and derives natural correspondences respecting its specified permutation and surjection operations. Its documented naturality method is stronger than testing one renaming or matching cardinalities. The present finite frontend instead takes finite relational models and complete legal witness tuples, derives their automorphisms, and connects the resulting affine constraints to the very same integer operation used for continuous extension. It does not claim to subsume arbitrary natural transformations or the engine's merger laws.

**Root-coordinate proofs [P2].** Its documented CAD construction derives exact pointwise real-algebraic witnesses and source-coordinate queries. Those computations can help with matrix rank, frame guards, and path nonvanishing. Pointwise algebraic solvability does not by itself establish the continuous compatibility promise here; the derived face obligations supply that missing question.

**Selection tracking [P3].** Its source supplies a finite comparison graph, edge permutations, observation modes, and costs. It synthesizes history-sensitive tracking and sensing policies. The general derivation of edge permutations from curve data is documented as a separate construction. Retaining a path history is a valid changed input; it does not imply a memoryless continuous section on a two-dimensional base. In particular, a graph alone omits the sphere face-extension obstruction.

These are comparisons of documented contracts, not claims of a complete audit of every repository implementation.

## 13. Scope, undecided alternatives, and a third subject

| Question | Theorem | Implementation |
|---|---|---|
| Finite relational data and stage-dependent token tuples | Supported when the nonempty action admits a prime-field affine chart | Complete finite parser, enumeration and recognition; no built-in search cap |
| General finite actions without such a chart | Outside this common frontend; separate stabilizer methods can still decide them | Returns unsupported, not a false NO |
| Compact orientable semialgebraic surfaces and orientable rank-two kernel bundles | Effective triangulation/frame/path algorithm and complete obstruction proof | General semialgebraic triangulation and arbitrary ambient matrix parser not implemented |
| Rational affine nonzero normal rows on triangulated orientable surfaces | Supported subfamily | Implemented with exact local arithmetic and certificate checks |
| Prescribed continuous semialgebraic arrows on a closed set of dimension at most one | Supported by the theorem | Rational piecewise-polynomial raw arrows on a named subgraph, normalized after checking |
| Exact smooth sphere controls | Supported; explicit frame and projection derivations supplied | Direct formulas in the reader and figure checks; executable octahedron linked by the proved transport |
| Fixed-cardinality absolute circle multisets | Multiplicity condition necessary and sufficient | Order inference and smooth-sphere reader; arbitrary tensor-root output generation is not a separate frontend |
| Relative plural outputs with arbitrary boundary meaning | Need their own product prescription and any additional extension conditions | No blanket decision claimed |
| Arbitrary variable-cardinality finite-set outputs | Outside the aggregation argument | No verdict |
| Combined continuity and an additional group-equivariance law | Not covered by either standalone native proof | No automatic joint frontend |
| Nonorientable kernel bundles, arbitrary higher-rank witness spheres, or unrelated witness spaces | Outside the stated native theorem | No verdict |

For example, five completely unstructured tokens have all \(S_5\) renamings. Their five legal singleton witnesses cannot be identified with an affine \(S_5\)-action on \(\mathbb F_5\), because the latter affine group has only \(5\cdot4=20\) elements while \(S_5\) has 120 faithful permutations. The recognition failure is an unsupported-input result. By contrast, a directed native five-cycle has its cyclic translation action and is supported; the audit checks an obstruction of order five.

An interrupted enumeration produces no mathematical verdict. A failed frame guard means refine or try another guard; it is not an obstruction to selection. A failed rank or orientability hypothesis is reported as such. A verified nonzero obstruction proves impossibility only under the specified source law. None of these statements converts a stopped computation into a proof.

For a third subject, the reusable arithmetic is already complete. What remains specific is substantial and explicit:

1. Derive finite local parameters and every required comparison or extension obligation from the native description.
2. Derive exact affine integer residuals without deciding the original global problem by another solver.
3. Prove that every integer solution decodes to compatible legal native witnesses.
4. Prove that every compatible native selection induces an integer solution; otherwise a NO certificate excludes only an ansatz.
5. Establish which coordinate changes preserve the native obstruction and its order. Solvability equivalence alone is insufficient.
6. Prove a native aggregation law before using order to constrain plurality, and a reconstruction theorem before asserting sufficiency.
7. Prove what releasing each obligation means in original terms.
8. Supply evaluable native witness queries and a renderer that preserves those meanings, charging its auxiliary choices and decompositions.

Those obligations have been discharged for Families D and C in this report. The common inference then determines a genuine design choice across renaming invariance and continuity.

## 14. Request closure

| Requirement in Q149-request-02 | Resolution |
|---|---|
| Begin with native data, no supplied cases, frames, transitions or obstruction | Sections 1, 3, 4; native JSON sources |
| Shared constructive inference that actually chooses a permissible design | Sections 2, 5, 6, 9; one executable integer core |
| Two genuinely different agreement requirements compared before translation | Section 1 |
| Unordered pair, carried scores, invalid alphabetical rule | Section 7.1 and native-controls figure |
| Exact \(a=0\), \(a=2\) sphere distinction; loops insufficient | Sections 7.2–7.4 |
| Individually satisfiable comparisons with a conflicting conjunction | Section 8.1; native single-edge graph |
| Earlier witness or law changed without losing pointwise solvability | Sections 8.2–8.4 |
| Harmless presentation change with corresponding native reading | Sections 3.4 and 8.4; rename and rotation/subdivision checks |
| Universal negative evidence under stated promises | Sections 2.2, 3.3, 4.6 |
| Usable alternative and repeated-query semantics | Section 6 and executable readers |
| Worked figures | Section 9; both generated SVG and PNG files |
| Fresh native construction, checking and actual witness queries | Section 10; complete code and JSON transcripts |
| Ordinary symbolic baseline and all translation costs | Sections 11–12 |
| Separate theorem and implementation reach; honest undecided scope | Section 13 |

No unproved global selection claim or unfinished implementation is needed for these stated results. Unsupported output types and additional laws are excluded explicitly rather than labelled solved.

## Sources

**[S1]** Raymond N. Greenwell and Stanley Kertzner, *Solving Linear Diophantine Matrix Equations Using the Smith Normal Form (More or Less)*, International Journal of Pure and Applied Mathematics 55(1), 2009, 49–60, Theorems 1–2. [Author-hosted PDF](https://sites.hofstra.edu/raymond-greenwell/wp-content/uploads/sites/9/2019/07/Smith_Normal_Form.pdf).

**[S2]** FLINT documentation, *Hermite and Smith normal forms*, unimodularity, Smith decomposition, and integer elimination. [Official documentation](https://flintlib.org/doc/algorithms/linear-algebra/hermite-smith.html). No FLINT performance bound is attributed to this Python implementation.

**[S3]** Saugata Basu, *Algorithmic Semi-algebraic Geometry and Topology—Recent Progress and Open Problems*, Section 4.1, Theorem 4.5 on effective compatible semialgebraic triangulation. [Author-hosted PDF](https://www.math.purdue.edu/~sbasu/ams_final_submission.pdf).

**[S4]** Allen Hatcher, *Vector Bundles and K-Theory*, Section 3.3 and Proposition 3.22, Euler classes as section obstructions. [Author-hosted PDF](https://pi.math.cornell.edu/~Hatcher/VBKT/VB.pdf).

**[P1]** DiagramaticMaximaliism, *natural_correspondences*, README at c43868b. [Exact revision](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/c43868b/tools/engines/natural_correspondences/README.md).

**[P2]** DiagramaticMaximaliism, *root_coordinate_proofs*, README at c43868b. [Exact revision](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/c43868b/tools/engines/root_coordinate_proofs/README.md).

**[P3]** DiagramaticMaximaliism, *selection_tracking*, README at c43868b. [Exact revision](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/c43868b/tools/engines/selection_tracking/README.md).

Every example-specific decision, count and native query above is reproducible from the supplied code and the corresponding source/certificate/transcript files. Equations used for the general claims are proved in the text.
