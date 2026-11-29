# Q41 resolved: simultaneous simplicial recognition is undecidable

## 1. Result

There is no algorithm that decides the endpoint in Q41 on every promised input.

More precisely, the set of positive instances is recursively enumerable, and a positive instance admits an effectively discoverable witness with real algebraic coefficients. The set of positive instances is not decidable. Consequently, the set of negative instances is not recursively enumerable.

Undecidability already holds under all of the following additional restrictions:

- Both targets are separately parameterized copies of the fixed square \(Y=[0,1]^2\).
- The source is a finite disjoint union of closed rational rectangles, embedded in \(\mathbb R^3\); its dimension is two.
- Both maps are continuous rational piecewise-affine surjections.
- Every fiber of either map has at most two points.
- Each map separately admits a simplicial triangulation.

The proof below gives an effective reduction from the finite-order problem in the Brin–Thompson group \(2V\). It uses a partial affine map between finite unions of closed rectangles. All five sets submitted to the recognition problem are semialgebraic; the Cantor square is used only to prove the reduction correct.

## 2. Two external theorems used in the proof

### 2.1. Undecidability of finite order in \(2V\)

Let \(\Omega=\{0,1\}^{\mathbb N}\). An element \(\theta\in2V\) is specified by a finite table

\[
(u_i,v_i)\longmapsto(r_i,s_i),\qquad 1\le i\le m,
\]

where the sets \(u_i\Omega\times v_i\Omega\) partition \(\Omega^2\), the sets \(r_i\Omega\times s_i\Omega\) also partition \(\Omega^2\), and

\[
\theta(u_i\xi,v_i\eta)=(r_i\xi,s_i\eta).
\]

Belk and Bleak prove that deciding whether an element of \(2V\) has finite order is impossible. Their finite-table description is effective: a generator word can be converted into such a table, and equality of two table-defined elements is decidable. The undecidability therefore applies to this input format. See [BB, Theorem 1.1, Definition 3.1, and Propositions 3.2–3.4].

### 2.2. Bryant's sufficient condition for a PL span

For a diagram of compact polyhedra and PL maps

\[
Q\xleftarrow{a}P\xrightarrow{b}R,
\]

suppose there is an integer \(N\) such that every sequence of distinct points \(q_1,\ldots,q_t\in Q\) satisfying

\[
b(a^{-1}(q_j))\cap b(a^{-1}(q_{j+1}))\ne\varnothing
\qquad(1\le j<t)
\]

has \(t\le N\). Then there are triangulations of the three polyhedra making both maps simplicial. This is the first triangulation result stated in the author abstract of [Bryant90]. These are PL triangulations, as also explained in [BryantSurvey, p. 5]. In the compact case they are finite, and their coordinate homeomorphisms are semialgebraic.

The condition is sufficient. We do not claim it is necessary for arbitrary spans.

## 3. Replacing a finite prefix table by rational rectangles

For a finite binary word \(w=w_1\cdots w_\ell\), put

\[
a_w=\sum_{j=1}^{\ell}\frac{2w_j}{3^j},
\qquad
I_w=[a_w,a_w+3^{-\ell}].
\]

For the empty word \(\varepsilon\), set \(a_\varepsilon=0\) and \(I_\varepsilon=[0,1]\). All endpoints are rational.

Let

\[
C=\left\{\sum_{j=1}^{\infty}\frac{2\xi_j}{3^j}:
\xi\in\{0,1\}^{\mathbb N}\right\}.
\]

The map from \(\Omega\) to \(C\) in this formula is a bijection. If two binary sequences first differ at position \(j\), their leading difference has magnitude \(2/3^j\), whereas the sum of all possible subsequent differences is \(1/3^j\); their real values are distinct. Under this bijection, \(w\Omega\) corresponds to \(C\cap I_w\), whose convex hull is \(I_w\). Its two endpoints correspond to the sequences \(w0^\infty\) and \(w1^\infty\), so both endpoints belong to \(C\).

### 3.1. Separation of the closed intervals

Two intervals \(I_u,I_v\) are nested when one word is a prefix of the other. If neither word is a prefix of the other, let \(p\) be their longest common prefix. One interval is a subset of \(I_{p0}\), and the other is a subset of \(I_{p1}\). These last two intervals are separated by a gap of length

\[
3^{-|p|-1}>0.
\]

Thus two prefix intervals either are nested or are disjoint, including their endpoints. In particular, a nonempty intersection of two prefix intervals is another full prefix interval, never just a single endpoint.

If two symbolic prefix rectangles in \(\Omega^2\) are disjoint, the corresponding closed rectangles in \(\mathbb R^2\) are disjoint: at least one pair of coordinate words is not prefix-comparable. This applies to both partitions in the table for \(\theta\).

### 3.2. Affine extension of a prefix replacement

The prefix replacement \(u\xi\mapsto v\xi\) extends to

\[
F_{u,v}:I_u\longrightarrow I_v,
\qquad
F_{u,v}(x)=a_v+3^{|u|-|v|}(x-a_u).
\tag{1}
\]

This is a rational affine bijection. The identity

\[
a_{uw}=a_u+3^{-|u|}a_w
\]

shows that

\[
F_{u,v}(I_{uw})=I_{vw}.
\tag{2}
\]

For the given finite table, define

\[
R_i=I_{u_i}\times I_{v_i},\qquad
S_i=I_{r_i}\times I_{s_i},
\]

\[
D=\bigcup_{i=1}^{m}R_i,
\qquad
E=\bigcup_{i=1}^{m}S_i.
\]

The \(R_i\) are pairwise disjoint closed rectangles; so are the \(S_i\). Define

\[
h:D\longrightarrow E,
\qquad
h(x,y)=\bigl(F_{u_i,r_i}(x),F_{v_i,s_i}(y)\bigr)
\quad\text{for }(x,y)\in R_i.
\tag{3}
\]

This is a rational PL homeomorphism. Continuity follows from continuity on finitely many pairwise disjoint compact rectangles; its inverse has the same description with each table entry reversed. The restrictions of \(h\) and \(h^{-1}\) to \(C^2\) are the everywhere-defined Cantor action \(\theta\) and its inverse. We henceforth use \(\theta\) also for this conjugate action on \(C^2\).

## 4. The exact two-map input

Take

\[
Y=[0,1]^2,
\qquad
X=(Y\times\{0\})\cup(D\times\{1\}),
\qquad
A=B=Y,
\tag{4}
\]

where \(A\) and \(B\) retain independently chosen coordinate homeomorphisms in the endpoint. Define

\[
f(z,0)=z,\qquad f(z,1)=z,
\]

\[
g(z,0)=z,\qquad g(z,1)=h(z).
\tag{5}
\]

Every part of this construction is effective from the finite table.

| Required property | Verification for (4)–(5) |
|---|---|
| Compact source and targets | Finite unions of closed bounded rational rectangles. |
| Rational semialgebraic descriptions | Rectangle membership uses rational linear inequalities; (1), (3), and (5) use rational affine equalities. |
| Continuity | The two tagged subsets are disjoint and closed; each affine branch of \(h\) has a disjoint closed domain. |
| Surjectivity of both maps | Both restrict to the identity \(Y\times\{0\}\to Y\). |
| Exactly two maps with one source | The maps are precisely \(f:X\to A\) and \(g:X\to B\). |
| Fiber sizes | Each fiber has one point in \(Y\times\{0\}\) and at most one in \(D\times\{1\}\). For \(g\), use injectivity of \(h\). |
| Individual triangulability | Both maps are PL maps between compact polyhedra; see [RS, Theorem 2.14]. |

The Cantor set is not one of the input sets and does not occur in any input formula.

We will prove

\[
\boxed{
\text{(4)–(5) admits the requested simultaneous model}
\quad\Longleftrightarrow\quad
\theta\text{ has finite order in }2V.
}
\tag{6}
\]

## 5. Finite order implies a simultaneous model

Assume \(\theta^n=\mathrm{id}_{C^2}\) for some \(n\ge1\).

### 5.1. Every defined real partial iterate of length \(n\) is the identity

First consider the one-dimensional partial composition

\[
F_{p,q}\circ F_{u,v}.
\]

Its domain consists of the points of \(I_u\) whose first image belongs to \(I_p\). There are three possibilities:

| Prefix relation | Domain of the composition | Affine formula on that domain |
|---|---|---|
| \(p,v\) are not prefix-comparable | \(\varnothing\) | No branch. |
| \(p=vw\) | \(I_{uw}\) | \(F_{uw,q}\). |
| \(v=pw\) | \(I_u\) | \(F_{u,qw}\). |

When \(p=v\), the last two rows agree with \(w=\varepsilon\). These formulas follow directly from (1)–(2).

Apply the table independently in both coordinates and induct on the length of a prescribed branch sequence. The domain of that sequence is either empty or one full rectangle \(I_U\times I_V\). On a nonempty domain, the composite is affine. There are no additional boundary cases, by the strict separation proved in Section 3.1.

Now prescribe any length-\(n\) branch sequence with nonempty domain \(R=I_U\times I_V\). Its four corners belong to \(C^2\). They follow that same branch sequence, because the branch domains are disjoint even at their boundaries. The composite fixes those corners since \(\theta^n=\mathrm{id}_{C^2}\). An affine map fixing the four corners of a nondegenerate rectangle is the identity on the rectangle. Therefore

\[
h^n(z)=z
\quad\text{for every }z\text{ for which the partial iterate }h^n(z)
\text{ is defined}.
\tag{7}
\]

This statement includes real points outside \(C^2\).

### 5.2. Verification of Bryant's bound

For every \(z\in Y\), formulas (4)–(5) give

\[
g(f^{-1}(z))=
\begin{cases}
\{z,h(z)\},&z\in D,\\
\{z\},&z\notin D.
\end{cases}
\tag{8}
\]

For distinct \(z,z'\), the two sets in (8) intersect exactly when

\[
z'=h(z)\quad\text{or}\quad z=h(z'),
\tag{9}
\]

with the relevant partial map defined. The only other possible intersection would give \(h(z)=h(z')\), which contradicts injectivity of \(h\).

Consider any sequence of distinct points satisfying Bryant's consecutive-intersection condition. Equation (9) makes it a sequence of edges of the partial bijection \(h\). Its arrows must all have the same orientation: changing orientation would give either two distinct images of one point or two distinct preimages of one point. Either case is impossible.

If the sequence had \(n+1\) points, its first \(n\) edges, read in the appropriate direction, would form a defined \(n\)-fold iterate with distinct endpoints. This contradicts (7). Hence every such sequence has at most \(n\) points.

Bryant's theorem applies with \(N=n\). It gives finite simultaneous PL triangulations of (4)–(5), hence the semialgebraic homeomorphisms required by Q41. Section 7 below shows that real algebraic coefficients can also be obtained.

## 6. A simultaneous model implies finite order

Suppose (4)–(5) has a model

\[
\kappa:|K|\xrightarrow{\cong}X,
\qquad
\alpha:|L|\xrightarrow{\cong}Y,
\qquad
\beta:|M|\xrightarrow{\cong}Y,
\]

with simplicial maps \(F:K\to L\) and \(G:K\to M\) satisfying

\[
f\kappa=\alpha|F|,
\qquad
g\kappa=\beta|G|.
\tag{10}
\]

### 6.1. The identity summand identifies the two target complexes

The two tagged subsets \(Y\times\{0\}\) and \(D\times\{1\}\) are clopen in \(X\). Their inverse images under \(\kappa\) are realizations of subcomplexes \(K_0,K_1\): a connected simplex cannot meet two disjoint clopen subsets.

The restrictions

\[
F_0:K_0\to L,\qquad G_0:K_0\to M
\]

are simplicial homeomorphisms because both original maps on \(Y\times\{0\}\) are identity maps onto \(Y\). A simplicial map whose realization is a homeomorphism is a simplicial isomorphism: no simplex can have distinct vertices identified, and injectivity and surjectivity force its image simplices to be exactly the target simplices.

Consequently,

\[
J=F_0\circ G_0^{-1}:M\xrightarrow{\cong}L
\]

is a simplicial isomorphism, and (10) gives

\[
\alpha|J|=\beta.
\tag{11}
\]

Thus the two independent target coordinate choices have been identified by a map already present in the input.

### 6.2. The other summand gives a partial simplicial isomorphism

Both maps on \(D\times\{1\}\) are injective. Hence

\[
F_1:K_1\longrightarrow L_D:=F_1(K_1),
\qquad
JG_1:K_1\longrightarrow L_E:=JG_1(K_1)
\]

are simplicial isomorphisms onto subcomplexes of \(L\). Their realizations have images \(\alpha^{-1}(D)\) and \(\alpha^{-1}(E)\), respectively. Therefore

\[
T=JG_1F_1^{-1}:L_D\xrightarrow{\cong}L_E
\]

is a partial simplicial isomorphism satisfying

\[
\alpha|T|=h\alpha
\quad\text{on }|L_D|.
\tag{12}
\]

### 6.3. A finite vertex permutation bounds every defined iterate

Let \(V\) be the vertex set of \(L\), and put \(v=|V|\). The vertex bijection of \(T\) extends to a permutation \(\pi:V\to V\): its domain and image have equal cardinality, so the complementary vertex sets do too.

Use the standard realization \(|L|\subset\mathbb R^V\), in which the coordinates are barycentric weights. The coordinate permutation induced by \(\pi\) agrees with \(|T|\) on \(|L_D|\). Along any defined \(k\)-fold iterate of \(T\), the barycentric vector is therefore transformed by \(\pi^k\). Since \(\pi^{v!}=\mathrm{id}\),

\[
|T|^{v!}(x)=x
\quad\text{whenever that partial iterate is defined}.
\tag{13}
\]

There is no assertion that \(\pi\) preserves every simplex of \(L\); it need only agree with \(T\) along the iterates in question.

Every point of \(C^2\) has all its \(h\)-iterates defined and remaining in \(C^2\). Apply (12)–(13) to \(\alpha^{-1}(C^2)\). This gives

\[
\theta^{v!}=\mathrm{id}_{C^2}.
\]

Thus \(\theta\) has finite order, proving the reverse implication in (6).

## 7. Algorithmic consequences and positive synthesis

### 7.1. No total recognition algorithm

If Q41 had a total decision algorithm, apply the effective construction (1)–(5) to a finite table for \(\theta\in2V\), then run that algorithm. Equivalence (6) would decide whether \(\theta\) has finite order, contradicting [BB]. This proves the negative answer with every input promise preserved.

### 7.2. Complete synthesis on positive instances

The positive search stated in the request is valid. A precise implementation can proceed as follows.

1. Enumerate finite abstract complexes \(K,L,M\), including empty complexes, and all pairs of simplicial vertex maps \(p:K\to L\), \(q:K\to M\).
2. Use their standard realizations, given by rational linear formulas for nonnegative barycentric weights and simplex membership.
3. Enumerate finite Boolean formula formats for the graphs of three candidate coordinate maps. Treat the polynomial coefficients as real variables.
4. Form a first-order formula asserting that each graph defines a total continuous bijection onto its assigned input set and that the two required map equations hold.
5. Apply quantifier elimination while leaving the coefficient variables free. Decide whether the resulting rational semialgebraic parameter set is nonempty. On success, compute a real algebraic sample point and output the complexes, vertex maps, and graph formulas with those coefficients.

Continuity is expressible by the usual quantified epsilon–delta condition. The bijections are homeomorphisms because their domains are compact and their codomains are Hausdorff. The map equations can be expressed using the supplied graph formulas for \(f\) and \(g\). Effective real quantifier elimination and algebraic sample-point computation supply step 5; see [Coste, Theorem 2.6 and Section 2.3.3, pp. 28–29 and 38–39].

For completeness, fix the format of any witness initially using real coefficients. The assertion that some coefficient tuple makes that format a witness is a first-order sentence over the rationals. The real algebraic numbers form a real closed field, and real closed fields have quantifier elimination. The sentence is therefore true over the real algebraic numbers whenever it is true over \(\mathbb R\). Equivalently, the nonempty rational semialgebraic parameter set has an algebraic sample point. The resulting graph formulas also satisfy the required sentence over \(\mathbb R\).

This search halts and supplies the requested data on every positive input. It need not halt on a negative input.

### 7.3. No semidecision procedure for all negative instances

If negative instances also had a semidecision procedure, run it in parallel with the positive search. Exactly one would eventually halt, yielding a total decision. Section 7.1 excludes this.

### 7.4. No computable uniform vertex bound

There is not even a computable function \(b(s)\) such that every positive input of encoding length \(s\) in the restricted family (4)–(5) has a witness with at most \(b(s)\) vertices in its \(A\)-target complex.

Otherwise, given \(\theta\), compute its corresponding input and its length \(s\). By Section 6, finite order would imply

\[
\theta^{\max(1,b(s))!}=\mathrm{id}.
\]

Conversely, this equality implies finite order. Equality in \(2V\) is decidable [BB, Proposition 3.2], so the displayed test would decide the forbidden finite-order problem. Thus the lack of a supplied mesh bound is essential in a computability sense, even when dimensions and polynomial degrees are fixed.

## 8. What the cited triangulation results do and do not imply

### 8.1. Triangulating sets and graphs

Coste's compatible triangulation theorem triangulates a compact semialgebraic set while respecting a finite family of specified semialgebraic subsets [Coste, Theorem 3.12]. This gives triangulations of the three spaces and of the graphs. It does not assert simultaneous vertex-simpliciality of the graph projections with a common source coordinate map. The reduction proves that no general existence theorem of that stronger form can hold.

### 8.2. Properness and the Thom hypothesis

The input maps are proper: a continuous map from a compact space to a Hausdorff space has compact inverse images of compact sets. Properness does not imply the Thom \(a_f\) condition.

For example, the compact polynomial surjection

\[
b:[0,1]^2\longrightarrow
\{(u,v):0\le v\le u\le1\},
\qquad b(x,y)=(x,xy),
\]

collapses \(\{0\}\times[0,1]\) to a point and has zero-dimensional fibers wherever \(x>0\). At a point of a one-dimensional stratum of the collapsed edge, the tangent space to that stratum's fiber has dimension one. Along an adjacent two-dimensional stratum with \(x>0\), the tangent spaces to fibers are zero. Their limit cannot contain the one-dimensional tangent space. Any finite smooth stratification adapted to this map has such an adjacent pair, so compactness cannot supply a Thom stratification.

Shiota's Theorem 1.1 requires closed Euclidean source and target sets and a proper Thom \(C^\infty\) map. His semialgebraic Theorem 1.2 requires a semialgebraic Thom \(C^1\) map between closed semialgebraic sets. It gives embeddings onto unions of open simplices in finite complexes and a simplicial extension of the transformed map. For compact source and target, these images are closed unions of open simplices and therefore are realizations of subcomplexes, yielding finite simplicial models. The Thom hypothesis is explicit in both statements [Shiota, pp. 1–2].

Even when each map separately satisfies an individual triangulation theorem, that theorem does not give one common source triangulation for both. Our hard instances are already rational PL maps, so failure to make the individual maps PL is not the source of undecidability.

## 9. The two controls

For the square projections, use vertices \((0,0),(1,0),(0,1),(1,1)\), the diagonal from \((0,0)\) to \((1,1)\), and one edge in each target interval. Assign each source vertex its first or second coordinate. On either triangle, affine extension gives exactly the corresponding coordinate projection.

For the two-interval example, each of the four restricted maps is a homeomorphism. In a simultaneous model it would therefore be a simplicial isomorphism. Their loop around the two source intervals and the two targets would be an automorphism of a finite complex and have finite order. In the given coordinates that loop is \(t\mapsto t^2\), whose \(n\)-th iterate is \(t\mapsto t^{2^n}\). These are distinct, for example by evaluation at \(t=1/2\). Thus the stated negative control is correct.

The control supplies one negative instance. Equivalence (6) supplies the algorithmic obstruction for the full recognition problem.

## References

- **[BB]** James Belk and Collin Bleak, *Some undecidability results for asynchronous transducers and the Brin–Thompson group \(2V\)*, Transactions of the American Mathematical Society **369** (2017), 3157–3172. [DOI](https://doi.org/10.1090/tran/6963); [author preprint](https://arxiv.org/pdf/1405.0982). Theorem 1.1; Definition 3.1; Propositions 3.2–3.4.
- **[Bryant90]** J. L. Bryant, *Triangulation and general position of PL diagrams*, Topology and its Applications **34** (1990), 211–233. [DOI](https://doi.org/10.1016/0166-8641(90)90039-5); [publisher abstract with the exact bounded-chain criterion](https://www.sciencedirect.com/science/article/pii/0166864190900395).
- **[BryantSurvey]** J. L. Bryant, *Piecewise Linear Topology*, author survey, p. 5, discussion of triangulating diagrams and reference [9]. [PDF](https://webhomes.maths.ed.ac.uk/~v1ranick/papers/pltop.pdf).
- **[Coste]** Michel Coste, *An Introduction to Semialgebraic Geometry* (2002), Chapters 1–3, especially Theorem 3.12. [Original link supplied in Q41](https://perso.univ-rennes1.fr/michel.coste/polyens/SAG.pdf); [accessible university-hosted copy](https://users.fmf.uni-lj.si/cimpric/courses04/seminar/SAG.pdf).
- **[RS]** C. P. Rourke and B. J. Sanderson, *Introduction to Piecewise-Linear Topology*, Springer, 1972. Theorems 2.14–2.15 and Lemma 2.16, pp. 17–19. [PDF](https://webhomes.maths.ed.ac.uk/~v1ranick/papers/rsplx.pdf).
- **[Shiota]** Masahiro Shiota, *Triangulations of non-proper semialgebraic Thom maps*, arXiv:1006.4719 (2010), Theorems 1.1–1.2. [PDF](https://arxiv.org/pdf/1006.4719).
