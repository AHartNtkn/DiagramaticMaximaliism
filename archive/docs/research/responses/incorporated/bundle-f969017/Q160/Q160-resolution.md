# Q160 resolved: a joint obstruction that also determines the least persistent repair

## 1. Result and scope

There is a complete constructive answer for the following native inputs: a finite connected polygonal two-dimensional CW complex, a free cyclic action specified on its cells and their parameterizations, and a circle of legal marks on which the cyclic generator acts by a specified rotation. Neither individual selections, quotient coordinates, transition functions, an obstruction, a repair, nor a drawing vocabulary are input data.

From those data the construction derives an integer matrix `D` and an integer column `c`. It computes

\[
 d=\operatorname{ord}\bigl([c]\in\mathbb Z^{\text{quotient faces}}/D\mathbb Z^{\text{quotient edges}}\bigr),
 \qquad \operatorname{ord}(0)=1.
\]

The class is always torsion. The following are exact conclusions, not bounded searches.

1. A single mark can be chosen continuously and equivariantly exactly when `d = 1`.
2. A continuous equivariant unordered answer with exactly `k` distinct marks exists exactly when `d` divides `k`.
3. A finite covering of remembered states, with exactly `k` states at every native point, permits continuous transport and equivariant readback of one mark exactly when `d` divides `k`.
4. A certificate gives both an attainable `d`-mark construction and integer congruences excluding every smaller positive capacity. The congruences name actual signed traversals of native face boundaries.

The third statement compares all finite covering interfaces with the same transport and readback promises, including interfaces whose distinct states return equal marks. It is not restricted to a particular menu of repairs.

The result handles growing native cell complexes and arbitrary signed attaching words, rather than only a predetermined list of spaces. Its mathematical ingredient is the Bockstein obstruction for a circle bundle, but the proof below derives it from native incidences and proves completeness by explicit edge paths and disk extensions. The exact repair calculation follows from multiplying marks and then extracting roots. Classical background is in [Hatcher, *Algebraic Topology*, §§1.1, 1.3, 3.E](https://pi.math.cornell.edu/~hatcher/AT/AT.pdf) and [Hatcher, *Vector Bundles & K-Theory*, Proposition 3.10](https://pi.math.cornell.edu/~hatcher/VBKT/VB.pdf).

This answers Q160 on a stated effective input class. It is not a decision procedure for an arbitrary informal subject, an arbitrary continuous witness space, or every proposed meaning of continuity for a plural answer. Section 14 separates those limits from the conclusions proved here.

## 2. Native data and the intended use

### 2.1 Native geometry

The input describes a finite CW complex `X` by:

- A nonempty finite list of vertices.
- Oriented edges, each with its actual initial and terminal vertex. Loops and parallel edges are permitted.
- Faces, each with an explicit nonempty closed signed edge word. The characteristic disk traverses the word at uniform speed along its boundary; an edge can be traversed repeatedly. Face interiors are distinct open disks even when their attaching words agree.
- An integer `m >= 1` and three permutations giving the action of a generator `g` on the vertices, edges, and faces.

The permutations must respect endpoints and must send every face's parameterized boundary word entry by entry to the image face's word, with the same signs. On an edge or face interior, `g` keeps its interval or disk coordinates and changes its cell ID. Every cell orbit must have length exactly `m`. The one-dimensional skeleton must be connected.

These checks establish an action of `C_m` on `X`: the maps agree on attaching boundaries, and the `m`th iterate is the identity. They also establish freeness at every point. Each point belongs to exactly one open cell, and a nonidentity power cannot fix that cell. The topological quotient `B = X/C_m` is again a finite polygonal CW complex. The projection `X -> B` is a covering: a free action of a finite group on a Hausdorff space admits pairwise disjoint sufficiently small translates of a neighborhood. The native cell orbits give its quotient cells.

The stated checks are part of the construction. Failure of a check is an input-contract failure, not evidence that a legal requested selection is impossible.

### 2.2 Legal witnesses and comparison

At every native point `x`, the legal marks are all the complex numbers of modulus one:

\[
 W_x=S^1=\{z\in\mathbb C:|z|=1\}.
\]

The witness total space is the actual product `X × S¹`. A native motion is a continuous path in `X`. The continuity requirement says that a single assignment `f : X -> S¹` gives a continuous lifted path `(x(t), f(x(t)))` for every such motion. No flat connection or unique parallel transport is assumed. In particular, continuity does not mean that the angle of a mark must stay constant.

The integer `r` specifies the independent renaming promise:

\[
 \chi(g)=\exp(2\pi i r/m),\qquad f(gx)=\chi(g)f(x).
\]

The implementation replaces `r` by its residue modulo `m`. The comparison of witnesses under a renaming is precisely multiplication by this complex number. These two requirements constrain the same map `f`.

Both requirements are separately feasible on every accepted input. For continuity alone, use the constant mark `1`. For equivariance alone, choose one open cell from each cell orbit, assign mark `1` to each point in that open cell, and assign `χ(g)^j` to the point with the same cell coordinates in its `j`th translate. Freeness makes this well defined. This second construction can jump at attaching boundaries; it does not claim continuity. These individual constructions are derived rather than supplied by the designer.

### 2.3 The repaired interfaces

A **persistent `k`-mark answer** is a continuous map to the space of unordered sets of exactly `k` distinct circle points, with the topology induced by ordered distinct configurations modulo permutation. Its equivariance condition is equality of sets:

\[
 R(gx)=\chi(g)R(x).
\]

A **finite remembered-state interface** consists of a degree-`k` covering `p : F -> X`, a `C_m` action on `F` making `p` equivariant, and a continuous output `w : F -> S¹` satisfying `w(gy)=χ(g)w(y)`. A state above the initial native point is chosen once. Motions lift uniquely to `F`; renamings apply the specified lifted action. At the endpoint, `w` reads the selected mark. The state must be retained when the native point alone no longer determines the answer.

These definitions specify the repair promises and the capacity being priced. They allow changes of local state labels. They do not require a globally trivial product `X × {1,...,k}`.

## 3. Deriving the joint obstruction from the input

Use one representative vertex from each orbit. These are construction coordinates, not an extra choice required from the reader.

For every oriented quotient edge `e : u -> v`, take its native lift whose initial vertex is the representative of `u`. Its terminal vertex is uniquely

\[
 g^{s_e}\widetilde v,\qquad 0\le s_e<m.
\]

The shift `s_e` is found by following the supplied vertex permutation. It is not input monodromy. Define the integer

\[
 a_e=r s_e.
\]

The variable `a` in this section is a vector; the family parameter called `a` in Section 8 is a single native edge shift.

For each quotient face, replace each native boundary edge by its edge orbit, retaining its sign. Define

\[
 D_{fe}=\#(\text{positive traversals of }e\text{ in }\partial f)
          -\#(\text{negative traversals of }e\text{ in }\partial f).
\]

The full ordered boundary words remain in the certificate and in readback. The matrix uses their signed totals only for the obstruction calculation.

Every native face boundary is closed. Consequently, its total quotient-edge shift is zero modulo `m`. Thus

\[
 c=\frac{Da}{m}\in\mathbb Z^{F(B)}. \tag{1}
\]

Since `D` is the cellular coboundary from edge cochains to face cochains, and `B` has no cells above dimension two,

\[
 H^2(B;\mathbb Z)=\mathbb Z^{F(B)}/D\mathbb Z^{E(B)}.
\]

The reduction of `a` modulo `m` is a cellular cocycle, and (1) is the cochain construction of its integral Bockstein. This identifies the classical invariant, but the proof below uses only (1), circle arguments, and native disk boundaries. In particular,

\[
 m[c]=[Da]=0. \tag{2}
\]

No fundamental-group word problem is solved. The input's closed attaching words and finite action suffice to derive all the data.

## 4. The constructive selection theorem

For every positive integer `k`, the following are equivalent:

\[
\begin{array}{ll}
\text{(A)} & \exists h_k:X\to S^1\text{ continuous with }h_k(gx)=\chi(g)^k h_k(x),\\
\text{(B)} & \exists n\in\mathbb Z^{E(B)}\text{ with }Dn=-kc,\\
\text{(C)} & k[c]=0.
\end{array} \tag{3}
\]

### Necessity, including arbitrary continuous choices

Suppose (A). At each representative vertex choose a real argument `t_v` of its image under `h_k`. On the normalized native lift of an oriented quotient edge `e : u -> v`, lift the circle path to a real argument. Its total increment has the form

\[
 t_v-t_u+\frac{k a_e}{m}+n_e,\qquad n_e\in\mathbb Z. \tag{4}
\]

Equivariance implies the same increment on every translated edge. Traversing a reversed edge negates the increment. Around any native face boundary, the vertex differences telescope, and the remaining winding is

\[
 (kc+Dn)_f.
\]

A continuous circle map on a disk has a real argument lift on that disk, so its boundary argument has total increment zero. Hence `Dn = -kc`. This proof excludes every continuous equivariant selection, including ones not expressed by the piecewise formulas used in the construction.

### Sufficiency and the actual marks

Suppose (B). Put

\[
 H_e=\frac{k a_e}{m}+n_e\in\mathbb Q. \tag{5}
\]

Assign the value `1` to every representative vertex, and `exp(2πi krj/m)` to its `j`th translate. On the normalized lift of `e`, with interval parameter `0 <= t <= 1`, set

\[
 h_k(e,t)=\exp(2\pi i H_e t). \tag{6}
\]

On a translated native edge `g^j e`, multiply (6) by `exp(2πi krj/m)`. The endpoint values agree with the assigned vertex values.

For a representative face, start with a real argument of its initial boundary vertex and concatenate the signed increments (5) in the *actual boundary-word order*. This gives a piecewise linear real boundary function `θ(s)`. Equation (B) says `θ(1)=θ(0)`. With radial disk coordinate `0 <= ρ <= 1`, extend it by

\[
 \Theta(\rho,s)=\theta(0)+\rho\bigl(\theta(s)-\theta(0)\bigr). \tag{7}
\]

At `ρ=0`, the value is independent of `s`; at the angular seam `s=0,1`, the two values agree. Exponentiate `2πiΘ` and define each translated face by the required factor `χ(g)^{kj}`. This agrees with the previously defined boundary map. The finite CW gluing property gives a continuous map on `X`, and the definition on each cell orbit proves equivariance.

The expressions (6) and (7) give native readback at every vertex, every edge point, and every face point. They prove (B) implies (A). Equivalence with (C) is the definition of the quotient group. This proves (3).

## 5. Exact plural and memory repairs

### 5.1 Unordered persistent marks

Suppose `R(x)` gives `k` distinct marks continuously and equivariantly. Multiplication on the circle is symmetric, so

\[
 P(x)=\prod_{z\in R(x)}z
\]

is a well-defined continuous circle map. It satisfies `P(gx)=χ(g)^kP(x)`. By (3), `k[c]=0`.

Conversely, construct `h_k` by (3) and return

\[
 R_k(x)=\{z\in S^1:z^k=h_k(x)\}. \tag{8}
\]

There are exactly `k` distinct roots. On any neighborhood with an argument `θ` for `h_k`, they are

\[
 \exp\bigl(2\pi i(\theta+j)/k\bigr),\qquad j=0,\ldots,k-1.
\]

This proves continuity in the unordered-configuration topology. The equation in (8) proves equivariance, since multiplication by `χ(g)` bijects the roots over `x` with the roots over `gx`. Notice that the product of the roots is `(-1)^(k-1) h_k(x)`; the phase map `h_k` itself need not equal that product.

The exact minimum persistent cardinality is therefore `d = ord([c])`, and every feasible positive cardinality is a multiple of `d`.

### 5.2 All finite remembered-state interfaces

Let `(F,p,w)` be any degree-`k` interface from Section 2.3. Define

\[
 P(x)=\prod_{y\in p^{-1}(x)}w(y).
\]

Local enumerations of a covering show that this product is continuous. A renaming permutes the states above the source point and multiplies each output by `χ(g)`, hence `P(gx)=χ(g)^kP(x)`. By (3), `d` divides `k`. This lower bound permits repeated output values and makes no assumptions about how the interface was designed.

It is attained by the following degree-`d` cover:

\[
 F_d=\{(x,z):z^d=h_d(x)\},\qquad p(x,z)=x,
\]

\[
 g(x,z)=(gx,\chi(g)z),\qquad w(x,z)=z. \tag{9}
\]

Local arguments exhibit `d` disjoint local sheets, so this is a covering. The action in (9) is well defined, has order dividing `m`, and gives the required native action above `X`. Path lifting and the output formula give a usable, recoverable selected mark through any finite concatenation of motions and renamings.

If `d>1`, forgetting the state cannot give a continuous equivariant singleton. Otherwise the forgotten-state answer would contradict (3) with `k=1`. The repaired task retains a chosen state; it does not promise to reset to the same value whenever the native point is revisited.

### 5.3 What the capacity statement charges

The optimum is `d` distinguishable states *per native point*, allowing local labels and transition permutations. Given a current chart and its installed transition rules, a binary encoding of those distinctions needs `ceil(log2 d)` bits. This does not assert a globally coherent numerical labeling or a trivial covering. The native point, source data, chart descriptions, synthesized maps, and transition rules are additional data and are not included in this residual-state count.

A specified prior value `z0` at a specified point `x0` can be admitted before initializing the interface: replace `h_d` by

\[
 \frac{z_0^d}{h_d(x_0)}h_d.
\]

Its equivariance is unchanged and `z0` is now one of the roots at `x0`. Retain that root. If *every arbitrary circle value* may instead arrive at runtime and no reconfiguration is allowed, the offset phase is additional continuous information. The `d`-state claim does not erase that cost.

## 6. An exact algorithm and independently checkable evidence

Compute integer unimodular matrices `U,V` for which

\[
 UDV=S=\operatorname{diag}(s_1,\ldots,s_\ell,0,\ldots),\qquad s_i>0.
\]

Smith divisibility order is unnecessary: Euclidean integer row and column operations giving any such diagonalization suffice. Let `b=Uc`. Since `mc=Da`, every zero row of `S` has corresponding `b_i=0`. Then

\[
 d=\mathop{\operatorname{lcm}}_{1\le i\le\ell}
       \frac{s_i}{\gcd(s_i,b_i)}, \tag{10}
\]

where the least common multiple of an empty list is `1`. In particular, the integer computation always terminates and returns a finite attainable capacity. There is no timeout interpretation disguised as nonexistence.

For construction, set `y_i=-d b_i/s_i` for the nonzero diagonal entries, set remaining coordinates to zero, and use `n=Vy`. Direct multiplication verifies `Dn=-dc`.

For a lower-bound certificate, use the rational row

\[
 \lambda_i=U_i/s_i.
\]

Every entry of `λ_i D` is an integer. If a capacity `k` were feasible, then

\[
 k\lambda_i c=-\lambda_i Dn\in\mathbb Z. \tag{11}
\]

Thus the reduced denominator of `λ_i c` must divide `k`. Taking their least common multiple gives (10). A checker needs only integer/rational arithmetic, the native quotient compilation, the proposed solution `n`, and these rational rows. It need not trust or rerun the diagonalization. In particular, a proposed upper bound and matching divisibility lower bound prove exact optimality without verifying the producer's intermediate row operations.

The certificate is native evidence: the coefficients of `λ_i` name a rational combination of actual quotient face boundaries. Its signed total for each edge is integral, while its charge `λ_i c` is not. Multiplying by a common denominator turns it into an integer combination of named native boundary words and an explicit impossible congruence.

The combinatorial extraction reads the cells and attaching words and follows finite permutations. The remaining cost is exact integer elimination, with integer-size growth included. This implementation makes no claimed small constant or bit-complexity bound for large inputs. Drawing all cells and writing all boundary words costs at least their output length. It does not make the underlying topology cheaper by hiding the input or an auxiliary case decomposition.

## 7. Native readback and combined-operation tests

A point query gives a native cell ID and its coordinates: no coordinates for a vertex, an interval parameter for an edge, or a radius and normalized boundary parameter for a face. The output gives exact rational turns for the `d` marks in (8), followed by numerical complex coordinates for plotting. Parameters specified as rational numbers are evaluated exactly in rational turns.

For a motion along a native edge, (5) gives the weight-`d` argument increment `H_e`. A selected root with current phase `β` continues as `β + H_e t/d`; reverse traversal negates the increment. A renaming `g^j` adds `rj/m` turns. The resulting state is checked against the root set at the resulting native point. For face motions, (7) gives the local argument from which root continuation is read.

A native test of success is therefore:

1. Ask for an actual point and read its mark or marks.
2. Move along a chosen native edge or a path in a chosen face and read the continuous values.
3. Apply a native renaming and compare the output with literal multiplication by `χ(g)^j`.
4. For a sequence returning to the original native point, compare both the root set and the remembered root. The root set must agree; a remembered root may be permuted.

A native test of failure asks for a certified face combination, reads its ordered boundary words, and checks the impossible winding congruence (11). It excludes arbitrary continuous maps by Section 4, not just the maps constructed by this program.

The included offline figure specializes these steps to the family in Section 8. It displays a cell-incidence diagram and parameterized face boundaries. Such a diagram is not a claim that the two-complex embeds in the plane. The JSON and the point reader provide the complete native incidences and disk coordinates for generic inputs.

## 8. A growing family with a source-sensitive exact repair

Fix `m >= 2` and `0 <= a < m`. Let `X_(m,a)` have:

\[
 v_j,\quad j\in\mathbb Z/m;
\]

\[
 t_j:v_j\longrightarrow v_{j+a},\qquad
 h_j:v_j\longrightarrow v_{j+1};
\]

and one disk `F_j` for each `j`, attached along the actual word

\[
 t_j\,t_{j+a}\,t_{j+2a}\cdots t_{j+(m-1)a}. \tag{12}
\]

Indices are modulo `m`. The generator increments every index. It acts freely on the native cells, and the `h`-edges establish connectedness for every `a`, including `a=0`. Every point has the same legal witness circle. Keep the target action faithful: `g` rotates a mark by `1/m` of a turn.

The quotient has one vertex, two edges `t,h`, and one face with boundary `t^m`. In the order `(t,h)`, the data derived from (12) are

\[
 D=(m\ \ 0),\qquad (s_t,s_h)=(a,1),\qquad c=a.
\]

Consequently,

\[
 \boxed{d(m,a)=m/\gcd(m,a).} \tag{13}
\]

This is a source-incidence change, not a target operation being turned off. For fixed `m`, all these inputs have exactly `m` vertices, `2m` edges, and `m` faces; the same cyclic permutations act on cell IDs. Changing the terminal vertices of the `t`-edges and their corresponding attaching words changes the joint verdict. Pointwise legality and both individual existence results stay unchanged. As `a` varies, (13) realizes every divisor of `m`, with singleton success at `a=0`.

### 8.1 Actual singleton obstruction

A hypothetical singleton has a real argument increment `a/m+n` along `t_0`, for an integer `n`. Equivariance gives that same increment on each translated edge in (12). The face boundary would then have winding

\[
 a+mn.
\]

Its disk forces winding zero. This is impossible for `0<a<m`. For a `k`-mark answer, apply the same argument to the product of its marks: the condition becomes `m | ka`. Its least positive solution is exactly (13).

### 8.2 Explicit optimal construction

Set `d=m/gcd(m,a)` and choose

\[
 n_t=-da/m,\qquad n_h=0.
\]

The weight-`d` phase map at `v_j` is `exp(2πi d j/m)`. It is constant on every `t`-edge and on its incident face as parameterized by (12), and its argument increases by `d/m` turns along each `h`-edge. Return its `d`th roots.

For `m=6,a=2`, the optimum is three marks. At `v_0` they have phases `0,1/3,2/3`. At `v_1` they have phases `1/6,1/2,5/6`. The singleton obstruction is the elementary equation `2+6n=0`; the optimal weight-three correction is `n_t=-1`.

### 8.3 The mixed operation a reader can perform

Start at `v_0` with the root `1` selected. Follow the native edge `t_0` to `v_a`. Its selected root stays fixed because the constructed phase map is constant on that edge. Now apply `g^(-a)`. The native point returns to `v_0`; the selected mark becomes `exp(-2πi a/m)`.

The unordered root set at `v_0` is unchanged. On its `d` members, this sequence acts by a cyclic permutation of exact order `d`, since `a/gcd(m,a)` is coprime to `d`. Remembered state recovers which root was followed. A request for a fresh memoryless singleton cannot make this recovery.

In the concrete `m=6,a=2` example, repeated mixed sequences give

\[
 1\longmapsto e^{-2\pi i/3}\longmapsto e^{2\pi i/3}\longmapsto1.
\]

By comparison, motion along `h_0` rotates the selected root by `1/m` of a turn, and applying `g^-1` returns it to its original value. The figure therefore distinguishes two native mixed sequences with different effects.

### 8.4 Prices against alternatives

| Interface for this same family | Capacity and retained data | What the reader can recover |
| --- | --- | --- |
| Original memoryless singleton | Exists exactly for `a=0` | One mark from the native point alone, continuously and equivariantly |
| Optimal persistent plural answer | Exactly `d=m/gcd(m,a)` marks | The whole set from the native point alone |
| Any finite covering interface following one initialized output | At least `d` states; (9) attains `d` | The same chosen mark through motions and renamings, with state retained |
| Constant full target orbit | `m` marks, or `m` remembered states | The same corresponding plural or tracking task, with excess capacity when `d<m` |
| Keep a local trivialization only | One local mark plus patch and transition data | Local singleton use; leaving the patch needs additional data |
| Restrict the domain to the one-dimensional skeleton | One mark suffices | Both operations on the restricted domain; face points are no longer served |
| Drop equivariance, or replace target rotation by the identity | One constant mark | A changed operation promise |

The `d` lower bounds compare all interfaces of the first two repaired kinds under their stated promises. The last three rows change coverage, information type, or operations; they are not cheaper solutions to the unchanged global singleton problem. No scalar minimum across those different tasks is asserted.

With a nonfaithful target weight `r`, the family formula becomes `d=m/gcd(m,ra)`. A constant target-orbit repair has `m/gcd(m,r)` marks, which is another attainable upper bound. The source-derived optimum can be smaller.

## 9. Interactions between native faces, beyond a single winding example

Take `m=2`, faithful target rotation, and two edge orbits `a,b` with shifts `1,0`. Attach two face orbits with quotient words

\[
 aab,\qquad bb.
\]

In native terms, there are vertices `v_0,v_1`, edges `a_j:v_j -> v_(j+1)` and loops `b_j:v_j -> v_j`, and faces with boundaries `a_j a_(j+1) b_j` and `b_j b_j`. The generator swaps each pair of cells. All data satisfy the native contract.

Compilation gives

\[
 D=\begin{pmatrix}2&1\\0&2\end{pmatrix},\qquad
 c=\binom10.
\]

The first face orbit alone allows a singleton: choose `n_a=0,n_b=-1`. The second face orbit alone allows a singleton: choose `n_a=n_b=0`. Together they require

\[
 2n_a+n_b=-1,\qquad 2n_b=0,
\]

which is impossible over the integers. These equations were obtained from the native edge lifts and disks, not supplied in a common chart.

A short certificate is

\[
 \lambda=(1/2,-1/4),\qquad \lambda D=(1,0),\qquad\lambda c=1/2.
\]

Any persistent capacity `k` must therefore be even. Capacity two is attained with `n_a=-1,n_b=0`. The construction provides the actual marks on both disks.

Now replace the second word `bb` by `b b^{-1}` in each native translate. This leaves every vertex, edge, face, action permutation, and boundary-word length unchanged. Every point still has a legal circle of witnesses, and both separate requirements still have the same existence proofs. The second matrix row becomes zero, the joint singleton becomes possible, and `n_a=0,n_b=-1` constructs it. This modification pinpoints a change in native comparison around a filled path that changes the attainable interface.

Arbitrary numbers of generators and arbitrary nonempty signed relator words are supported, provided their lifted native boundaries close. The executable constructor can generate their total native spaces, after which the solver uses only those native spaces. The coupled example is not a special branch of the solver.

The delivered fresh-input fixture uses `m=12`, target weight one, native edge shifts `t:1,u:4,v:6`, and disk words `u³`, `v²`, and `t u t^{-1} u^{-1}`. Its nonzero rows give `3n_u=-k` and `2n_v=-k`; the commutator row has zero signed total. Therefore the computed exact optimum is six. The source, certificate, and point readbacks are included, and `reproduce.py` regenerates them from the native incidence law.

## 10. Harmless re-descriptions

There are two distinct invariance statements.

**Decision and capacity.** A cell-ID bijection preserving endpoints, signed boundary words, and the action changes no native mathematics. It induces isomorphisms of the quotient cochain groups, carries `[c]` to the corresponding class, and preserves `d`. Reversing an entire edge orbit and negating its signs in all attaching words has the same effect after accounting for the reversed edge parameter.

**The actual selected marks.** If `φ : X -> X'` is such a re-description and `h` is a constructed solution, then `h' = h ∘ φ^{-1}` gives literally corresponding marks. The root sets and memory states are transported by the same formula. The executable transported reader implements this equality for cell-ID bijections preserving cell parameters. Edge reversal additionally replaces its interval parameter by `1-t`; the executable reversal test checks the invariant verdict, while literal witness transport follows the stated formula. Re-running synthesis may choose different construction coordinates or a different admissible solution; the theorem does not claim a canonical singleton where the native data have not distinguished one.

The representative choices used to derive (1) are also harmless. Changing representative vertex `v` to `g^{q_v}` times that vertex changes the edge shift by `q_u-q_v` modulo `m`. Choosing integer representatives gives

\[
 a'=a-r\delta q+mz
\]

for some integer edge column `z`, with the conventional coboundary `δq(e)=q_v-q_u`. Since `Dδq=0`,

\[
 c'=c+Dz.
\]

Thus the obstruction class and its order are unchanged. To preserve a previously constructed weight-`k` map literally, use arguments `t'_v=krq_v/m` at the new representative vertices and corrections `n'=n-kz`. Substitution into (4) recovers exactly the old edge increments, and the native disk maps can be transported. Resetting all new vertex arguments to zero would instead be a new admissible synthesis. A label ordering is not a new native operation.

A generator change `g' = g^u`, with `gcd(u,m)=1`, is harmless only if the target character is also rewritten: shifts become `u^{-1}s_e` modulo `m`, and the new weight is `ur` modulo `m`. Their product modulo `m` is unchanged. Changing just the target weight is a substantive change of the comparison promise.

## 11. The required controls

### 11.1 Four legal marks

For `σ=(12)` and `τ=(34)`,

\[
 \operatorname{Fix}(\sigma)=\{3,4\},\qquad
 \operatorname{Fix}(\tau)=\{1,2\}.
\]

Their intersection is empty. The joint permutation orbits are `{1,2}` and `{3,4}`. Every invariant subset is a union of joint orbits, so the two minimum nonempty plural answers are precisely these pairs. A marked member is exchanged by one permitted operation; forgetting which member was initially selected loses the selected singleton.

If the second operation becomes the identity, the joint fixed marks are `3` and `4`. The minimum cardinality becomes one, attained by `{3}` and `{4}`. If “smallest” means inclusion-minimal rather than minimum cardinality, `{1,2}` is also inclusion-minimal. These are different order notions and should not be conflated.

This finite control has a fixed base point and therefore does not meet the main theorem's free-action hypothesis. Its direct orbit proof is complete. The accompanying executable verification enumerates the invariant subsets. No topological conclusion is inferred from that finite calculation.

### 11.2 Sphere and fixed target circle

For `X=S²`, all `v ∈ S¹` are legal, and the antipodal operation requires `f(-x)=-f(x)`. Continuity alone permits `f=1`. Equivariance alone permits the sign of the first nonzero coordinate of `x`, interpreted as `1` or `-1`; this discontinuous rule is explicitly odd.

Suppose a continuous odd `f` existed. Parameterize the equator by `t ∈ ℝ` and lift this parameterized map to `F : ℝ -> ℝ`, so that `exp(i F(t)) = f(cos t, sin t, 0)`. This is a lift on the real parameter line; a single-valued real argument on the equatorial circle is not assumed. Oddness gives

\[
 F(t+\pi)-F(t)=\pi+2\pi n
\]

with `n` an integer independent of `t`, since the left side is continuous. Consequently the equatorial degree is `2n+1`. The equator bounds a hemisphere, so extension of `f` across that disk forces degree zero. This contradiction is the required obstruction. The same argument is the two-dimensional Borsuk–Ulam proof in [Hatcher, Theorem 1.10](https://pi.math.cornell.edu/~hatcher/AT/AT.pdf).

The main native calculation recovers it. Give `S²` two antipodal vertices, two semicircle edges, and the two hemispheres; antipodal maps exchange each cell pair and preserve the chosen parameterizations between paired cells. The quotient has one edge and one face with attaching word `a²`. Thus `m=2`, `D=(2)`, `c=1`, and `d=2`.

The constant pair `{1,-1}` attains the bound. A reader asking for one mark loses a continuous equivariant member-selection rule. A continuous function from connected `S²` to this fixed two-point set would be constant, so it could not be odd. More generally, the degree argument already rules out every other continuous odd singleton.

If only the equator is legal, delete the face interiors. There is no face obstruction; the identity `S¹ -> S¹` is continuous and odd. In the native calculation `D` has no rows and `d=1`.

A mixed sequence on the full sphere is a path from `x` to `-x`, followed by antipodal renaming back to `x`. In the constant-pair repair a selected root stays fixed during the motion and changes sign during renaming. The pair is recovered from the point; the selected member requires remembered state. This explicitly uses both kinds of change.

## 12. Reproducible construction and verification

`native_engine.py` is a complete Python 3 standard-library implementation. Its accepted JSON is the native cell contract from Section 2, with `m`, `r`, `vertices`, `edges`, `faces`, and the three action permutations. A source file contains neither `D`, `c`, a proposed solution, nor a proposed repair. The `construct` command expands a finite loop/relator description into this native format; `solve` accepts the expanded native format.

The solver validates the input, derives quotient cells and shifts, diagonalizes the integer matrix, emits the optimum, gives `n`, and supplies rational lower-bound rows. The checker recompiles from native incidences and verifies the upper and lower certificates using exact arithmetic. It also verifies vertex/edge agreement and every face-boundary segment against native point readback. It does not call the integer solver to establish optimality.

The tests exercise parameter families, coupled face interactions, exact boundary readback, malformed input rejection, invalid certificate rejection, and re-descriptions. The supplied report records the commands and outcomes actually run. The checker and producer use the same native parser and quotient compiler, so they are not wholly independent implementations of topology. The direct proofs above, the closed-form family formula (13), and the coupled hand certificate provide checks outside that compiled route.

The recorded full run passed 13 tests, including 285 shift-family inputs, 100 relation-family inputs, 80 newly generated native presentations, 200 integer-matrix checks, and 12 cell-ID re-descriptions. It also regenerated and checked 15 named native examples. The figure's JavaScript passed 10,938 exact phase, mixed-cycle, and intermediate-point assertions. The SVG was rendered and visually inspected; these claims do not imply browser screenshot testing of the HTML.

The theorem concerns arbitrary continuous motions. The executable trace command accepts finite oriented edge walks and renaming powers; it is not a parser for arbitrary analytic curves. Native point readback also evaluates all face sectors at supplied rational disk coordinates, using the global formulas proved above.

`figures/Q160-family.html` is an offline interactive figure for the growing family, including intermediate native edge points and the motion-then-renaming sequence. `figures/Q160-overview.svg` gives an exportable static figure. The renderer uses the proved family formulas; it does not advertise itself as a generic integer solver. Generic inputs use the CLI point reader and their source/certificate files.

The README gives complete commands, example source files, and exact expected conclusions. The implementation, examples, certificates, figures, and this proof are provided together; no unfinished code or required designer-supplied obstruction remains.

## 13. Relation to the cited project sources

The cited [natural-correspondences engine](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/253aed4/tools/engines/natural_correspondences/README.md) derives correspondences from constructor and collision laws, and explicitly prices retained distinctions for its own source and readout policies. Its finite-support naturality calculations do not supply a continuous joint circle selection on the inputs treated here.

The cited [selection-tracking engine](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/253aed4/tools/engines/selection_tracking/README.md) accepts finite control edges with supplied permutations. Its cubic example explains those particular permutations mathematically and says that general extraction from curve equations and paths requires a separate construction. Here the cell incidence and cyclic-action compiler derives the quotient shifts and face obligations; a supplied motion permutation is not used in place of that derivation.

[Q149-request-02](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/253aed4/docs/research/open/Q149-request-02.md) asks for source-derived compatible choices and specifically warns that loop tests can miss a global section obstruction. The face-extension calculation is the extra information used here. The source circle witnesses are continuous and have infinitely many possible values; the result is not obtained by intersecting finite pointwise fixed sets. The source action is free, so there is no point-stabilizer conflict to detect.

The symbolic baseline on these exact inputs is cellular Bockstein calculation followed by integer lattice membership. The present construction uses that baseline; its additional delivery is the derivation from native records, the exact plural/frame optimum, the constructive disk extensions, and the native operation/readback interfaces. No new general obstruction theory or computational advantage over exact symbolic algebra is claimed.

## 14. Transfer and precise limits

The transferable step is: derive the obstruction governing the *same* assignment under every promised change, then identify an operation on outputs that turns a proposed capacity into a multiple of that obstruction. Here the product of `k` circle marks gives a weight-`k` map, and roots give a matching construction. That is why the obstruction's order controls a visible design decision.

For a different finite group with a character into a finite cyclic group of circle rotations, one can use its cell orbits and composed edge character in place of cyclic shifts. One must establish that the native action and quotient charts are correctly represented and that the character comparison is the intended witness law. The direct circle argument then has the same form. The included parser accepts cyclic actions only.

For another witness space, neither a product reducing the repair to a scalar obstruction nor a root construction is automatic. One must prove the relevant section obstruction is complete on the accepted inputs and construct a readback map. A loop-permutation test alone does not replace higher-dimensional extension data. For irreversible operations, one must specify actual maps or relations on witnesses and prove compatibility after the operation, including whatever distinctions it destroys; the reversible covering-state lower bound does not by itself settle that task.

The minimum `d` applies to fixed-cardinality distinct configurations, to fixed-total-multiplicity symmetric multisets by the same product proof, and to finite covering interfaces. It is not a lower bound for every Hausdorff-continuous finite-subset interface allowing births, collisions, and changing cardinality. Across such events the product used in the proof is not a fixed symmetric power. Such an interface changes the persistent-following promise; no claim about its optimum is needed for or implied by this theorem.

The theorem is about a specified global singleton interface. A nonzero obstruction does not say the native subject cannot be drawn. The delivered figure draws its incidence data, all relevant face boundaries, an optimal plural answer, and a recoverable remembered-state answer. What is excluded is exactly a continuous, equivariant, memoryless single mark under the stated original promise.

## 15. Request closure

| Q160 requirement | Resolution |
| --- | --- |
| Native input and witness comparison | Section 2 and checked JSON contract |
| No individual choices or obstruction supplied | Sections 2–3 derive both separate feasibility and the joint data |
| Constructive principle on growing families | Theorem (3), algorithm (10), arbitrary finite native two-complexes |
| Exclude every prohibited singleton | Necessity proof for arbitrary continuous maps; certificates (11) |
| Attainable alternative | Root construction (8) and covering interface (9) |
| Price a minimal repair against the same task | Exact divisibility lower bound for every persistent configuration and every finite covering interface |
| Source change preserves separate feasibility but changes joint result | Fixed-size incidence family in Section 8; same-size face edit in Section 9 |
| Harmless re-description | Section 10 and transported native point reader |
| Both controls | Section 11, including inclusion versus cardinality minimality |
| Operation sequence using both changes | Section 8.3 and sphere path followed by antipodal renaming |
| Inspectable figures and original-witness readback | Section 7, offline HTML, SVG, exact CLI reader |
| Reproducibility and scope of implementation | Section 12 and README |
| Transfer and interface-specific impossibility | Section 14 |

Within the explicit input and repair contracts above, every instance receives a constructive exact answer and there is no residual search or unresolved selection case.
