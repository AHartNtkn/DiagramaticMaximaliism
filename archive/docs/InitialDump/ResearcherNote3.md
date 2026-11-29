**Exact combinatorial-proof identity is incompatible with treating every classical cut reduction as a reversible geometric deformation.** There is an explicit counterexample involving one propositional variable and one cut.

This obstructs one interpretation of the conjecture. Your conditions do not explicitly require every cut reduction to become a geometric equivalence, so a construction using a specified composition operation remains possible in principle. I have not established such a construction.

## 1. The category \(\mathcal C\) requires additional structure

For the unit-free fragment, a precise choice of potential arrows is
\[
\operatorname{CP}(A,B)
=
\left\{
h:P\longrightarrow G(\neg A\lor B)
\;\middle|\;
h\text{ is a classical combinatorial proof}
\right\}\big/\cong_{\partial}.
\]

Here \(P\) is a nicely coloured cograph, \(h\) satisfies skew lifting, and each colour class maps to dual literals. The equivalence \(\cong_{\partial}\) means a colour-preserving graph isomorphism commuting with the map to the **fixed conclusion graph**. These are Hughes’s combinatorial proof data. His formula graphs factor out associativity, commutativity, double negation and De Morgan duality; they do not identify formulas under arbitrary Boolean equivalence. [annals.math.princeton.edu](https://annals.math.princeton.edu/wp-content/uploads/annals-v164-n3-p09.pdf?utm_source=chatgpt.com)

In particular, two vertices labelled \(p\) remain distinct vertices. Formula isomorphisms can transport boundary data, but an isomorphism between proofs of a fixed conclusion must respect that boundary.

These sets do not yet specify a category. One still needs
\[
\operatorname{CP}(B,C)\times\operatorname{CP}(A,B)
\longrightarrow
\operatorname{CP}(A,C)
\]
with associative composition and identities. Ordinary composition of the graph maps does not supply this operation: their domains and codomains have the wrong types.

Cut elimination is a candidate mechanism, but Hughes’s classical combinatorial cut elimination is nonconfluent. [arxiv.org](https://arxiv.org/pdf/math/0504028?utm_source=chatgpt.com) The following example shows exactly why that matters.

## 2. An explicit obstruction

Hughes’s atomic-cut reduction permits two substitution directions, written \(g[h]\) and \(h[g]\). His *Towards Hilbert’s 24th Problem*, §6, manuscript p. 20, gives an explicit fork. The unequal-arity example below is a calculation from the same rule; it makes the two results distinguishable even after forgetting all labels. See the [author manuscript](http://boole.stanford.edu/~dominic/papers/invar/invar.pdf). [sciencedirect.com](https://www.sciencedirect.com/science/article/pii/S1571066106005135?utm_source=chatgpt.com)

Consider the proofs
\[
\mu:p\lor p\longrightarrow p,
\qquad
\delta:p\longrightarrow p\land p\land p.
\]

Their cut has external conclusion
\[
J=(\neg p\land\neg p)\lor(p\land p\land p).
\]

Name the two negative boundary vertices \(n_1,n_2\), and the three positive boundary vertices \(q_1,q_2,q_3\). These names distinguish vertices; all \(n_i\) have literal label \(\neg p\), and all \(q_j\) have literal label \(p\).

### The common proof with one cut

Introduce source vertices
\[
a_i,v_i\quad(i=1,2),
\qquad
b_j,u_j\quad(j=1,2,3).
\]

The boundary map is
\[
a_i\mapsto n_i,\qquad
b_j\mapsto q_j,\qquad
u_j\mapsto c_-,\qquad
v_i\mapsto c_+,
\]
where \(c_-,c_+\) are the negative and positive vertices of the marked cut formula.

The colour classes are
\[
\{a_i,v_i\},\qquad \{b_j,u_j\}.
\]

The graph edges are exactly
\[
\{a_1,a_2\},
\qquad
\{b_j,b_\ell\}\quad(j<\ell),
\qquad
\{u_j,v_i\}\quad\text{for every }i,j.
\]

Thus the source graph is
\[
K_2\sqcup K_3\sqcup K_{3,2}.
\]

The two projections used by the atomic-cut rule give:

- \(g\), with vertices \(a_i,v_i\), representing \(\mu\);
- \(h\), with vertices \(b_j,u_j\), representing \(\delta\).

The rule allows
\[
F\longrightarrow g[h],
\qquad
F\longrightarrow h[g].
\]

### The two cut-free results

Both results have twelve vertices
\[
x_{ij},y_{ij},
\qquad i\in\{1,2\},\quad j\in\{1,2,3\},
\]
with colour classes
\[
\{x_{ij},y_{ij}\}
\]
and boundary map
\[
x_{ij}\mapsto n_i,
\qquad
y_{ij}\mapsto q_j.
\]

Their edge relations are:

| Vertex pair | \(g[h]\) | \(h[g]\) |
|---|---|---|
| \(x_{ij},x_{k\ell}\) | Adjacent iff \(i\ne k\) | Adjacent iff \(j=\ell\) and \(i\ne k\) |
| \(y_{ij},y_{k\ell}\) | Adjacent iff \(i=k\) and \(j\ne\ell\) | Adjacent iff \(j\ne\ell\) |
| \(x_{ij},y_{k\ell}\) | Never adjacent | Never adjacent |

The substitution calculation is direct. In \(g[h]\), insert a separate copy of \(h\) at each of the two cut vertices of \(g\). The negative vertices inherit the adjacency between \(a_1\) and \(a_2\), while each inserted copy retains its positive triangle. In \(h[g]\), insert a separate copy of \(g\) at each of the three cut vertices of \(h\). Each copy retains its negative edge, while the positive vertices inherit adjacency from the triangle on the \(b_j\).

Consequently:

| Reduct | Graph induced by negative vertices | Graph induced by positive vertices | Degrees in the whole graph |
|---|---|---|---|
| \(g[h]\) | \(K_{3,3}\) | \(K_3\sqcup K_3\) | Six vertices of degree \(3\), six of degree \(2\) |
| \(h[g]\) | \(K_2\sqcup K_2\sqcup K_2\) | \(K_{2,2,2}\) | Six vertices of degree \(1\), six of degree \(4\) |

Therefore
\[
g[h]\not\cong h[g]
\]
even as unlabelled graphs.

### Verification of correctness

The distinction survives the correctness criterion and garbage collection.

First, all the displayed graphs are cographs: they are built by disjoint unions and joins of discrete graphs. Every colour class maps to dual literals.

Second, the boundary maps preserve edges. More strongly, for every source vertex and every neighbour of its image, some neighbour of that source vertex maps exactly to that target neighbour. Since the graphs have no loops, this implies skew lifting.

It remains to check niceness: no nonempty union of colour classes may induce a matching.

For \(g[h]\), select any nonempty set of colour classes. Let \(t\) be their total number and let \(s_i\) be the number selected with first index \(i\). For a selected class \(\{x_{ij},y_{ij}\}\), the two induced degrees are
\[
t-s_i,\qquad s_i-1.
\]
If the selected vertices induced a matching, both degrees would equal \(1\). Hence every occupied row would have size \(2\), while \(t=3\). A sum of occupied row sizes, each equal to \(2\), cannot equal \(3\). The same argument applies to \(h[g]\), using columns.

For the original cut proof, select \(k\) classes of the form \(\{a_i,v_i\}\) and \(\ell\) of the form \(\{b_j,u_j\}\). When \(k,\ell>0\), the induced degrees at selected \(a_i\) and \(u_j\) are \(k-1\) and \(k\), which cannot both equal \(1\). If either \(k\) or \(\ell\) is zero, selected vertices over the cut are isolated.

Thus the original proof and both reducts satisfy the combinatorial correctness criterion. Both reducts are cut-free, and garbage collection removes nothing.

### Consequence for surfaces

Suppose a realization \(R\) satisfies:

1. On cut-free proofs, geometric equivalence reflects combinatorial-proof isomorphism:
   \[
   R(P)\simeq_{\mathrm{geom}}R(Q)
   \Longrightarrow
   P\cong_{\partial}Q.
   \]

2. Every permitted cut reduction becomes a geometric equivalence:
   \[
   K\longrightarrow P
   \Longrightarrow
   R(K)\simeq_{\mathrm{geom}}R(P).
   \]

Then the fork gives
\[
R(g[h])
\simeq_{\mathrm{geom}}
R(F)
\simeq_{\mathrm{geom}}
R(h[g]).
\]
Condition 1 would imply \(g[h]\cong_{\partial}h[g]\), contradicting their degree distributions.

Equivalently, if both reductions were permitted deformations of the single glued surface
\[
R(\delta)\cup_p R(\mu),
\]
your exact-fibre condition would fail.

**Therefore exact proof identity and reversible realization of all these cut reductions cannot coexist.**

## 3. What this leaves possible

The obstruction depends on which operations are equations.

A construction preserving your exact proof identity could choose a particular composition operation and prove that it is associative and unital. If that operation is defined by a selected normalization \(N\), determinism alone is insufficient: one must establish
\[
(r\star q)\star p
\cong_{\partial}
r\star(q\star p),
\qquad
1_B\star p\cong_{\partial}p
\cong_{\partial}p\star1_A,
\]
where
\[
q\star p=N(\operatorname{cut}(q,p)).
\]

Alternatively, a geometry could retain reductions as **directed, noninvertible higher morphisms**. Then
\[
F\longrightarrow g[h],
\qquad
F\longrightarrow h[g]
\]
need not identify the two endpoints. That changes the requested theorem into a higher-categorical realization theorem.

Identifying the two endpoints by a coarser quotient is another mathematical possibility, but it changes the stipulated identity of combinatorial proofs.

There is also a useful implication in the other direction: a sufficiently strong surface construction would itself solve the composition problem.

### Gluing determines composition

Suppose, for each \(A,B\), there are admissible surfaces \(\operatorname{Adm}(A,B)\), with:

- associative gluing and identity surfaces modulo \(\simeq_{\mathrm{geom}}\);
- geometric equivalence preserved by gluing;
- a surjection
  \[
  \pi:\operatorname{Adm}(A,B)\twoheadrightarrow\operatorname{CP}(A,B);
  \]
- the exact-fibre property
  \[
  \pi(S)=\pi(T)
  \iff
  S\simeq_{\mathrm{geom}}T.
  \]

Choose lifts \(S,T\) of \(p,q\), and define
\[
q\star p=\pi(T\cup_B S).
\]

The exact-fibre property and compatibility with gluing make this independent of the chosen lifts. Associativity and identity laws descend from gluing.

Thus your proposed surface theorem would construct a category on the exact combinatorial-proof classes. The category structure can be an output of the geometric theorem, but it cannot be assumed to follow merely from the existence of combinatorial proofs.

## 4. What Dunn–Vicary actually establishes

Dunn–Vicary’s published theorem concerns **nonsymmetric multiplicative linear logic with units**. Their Theorem 3.2 states that two sequent proofs have equal interpretations in the free \(*\)-autonomous category precisely when their associated surface diagrams are equivalent. Definition 3.1 generates surface equivalence using coherence equations, adjunction equations, isotopy/monoidal-bicategory equations, and replacement within larger diagrams. Thus the equivalence uses more than ambient isotopy alone. [lmcs.episciences.org](https://lmcs.episciences.org/5645/pdf?utm_source=chatgpt.com)

Their §3.1 proposes and illustrates the interpretation of proof nets as projections. It does not establish the particular theorem requested here:
\[
\pi(S)\cong\pi(S')
\iff
S\simeq_{\mathrm{geom}}S',
\]
with \(\pi\) taking values in classical combinatorial proofs, together with correctness characterized by existence of a lift. [lmcs.episciences.org](https://lmcs.episciences.org/5645/pdf?utm_source=chatgpt.com)

Consequently, their result supplies a geometric coherence precedent. The classical projection, its fibres, and its compatibility with a chosen classical composition remain separate obligations.

## 5. The geometric admissibility condition must be independent

The lifting requirement has substantive content only after “admissible” is defined independently of combinatorial correctness.

Otherwise, one can attach an entire proof as a decoration and declare its surface admissible exactly when that proof passes the original correctness test. Likewise, for any category already given, rectangles labelled by its arrows can be equipped with the local replacement
\[
(g,f)\longleftrightarrow g\circ f.
\]
Evaluation then classifies the resulting equivalence classes by construction. This yields no geometric explanation of proof correctness or identity.

A precise realization problem therefore needs the following data fixed before proving the correspondence:

1. **Geometric data:** permitted strata, incidence relations, boundary identifications and decorations.
2. **Admissibility:** an explicitly stated predicate on those geometric data.
3. **Deformations:** specified moves generating \(\simeq_{\mathrm{geom}}\), compatible with gluing.
4. **Projection:** an effective construction of the coloured graph and its map to the conclusion graph.
5. **Correspondence theorems:** correctness equals existence of a lift; lifts of the same proof form exactly one deformation class; gluing realizes the specified composition.

Requiring finitely many local models and move schemata would exclude some arbitrary encodings. It would not, by itself, establish geometric significance: finite local rules can also implement syntactic calculations. The mathematical work is proving the correspondence from independently specified geometric definitions.

## 6. The stronger conjecture must preserve different proof identities

The proposed common framework cannot silently replace each combinatorial proof formalism by its more familiar categorical semantics.

| Logic | Established result relevant to the conjecture | Obligation for a common geometry |
|---|---|---|
| Multiplicative linear logic | Hughes gives a category of multiplicative nets with units whose composition is path composition. The treatment of nets with explicit unit attachments is distinct from quotienting them by rewiring to obtain the intended categorical coherence. [arxiv.org](https://arxiv.org/pdf/math/0507003?utm_source=chatgpt.com) | Specify the precise net notion and whether attachment choices are identified. |
| Classical propositional logic | The cut reduction above has distinct correct normal forms. | Specify composition and distinguish reduction from equality. |
| Intuitionistic conjunction–implication logic | Intuitionistic combinatorial proofs identify nonduplicating proof transformations while retaining distinctions erased by unfolding. Their translation to ordinary normal lambda terms is surjective and can identify distinct combinatorial proofs. [purehost.bath.ac.uk](https://purehost.bath.ac.uk/ws/portalfiles/portal/194174544/icp.pdf?utm_source=chatgpt.com) | Preserve the finer combinatorial identity if that is the target of the equivalence. |
| Classical first-order logic without equality | First-order combinatorial proofs are skew bifibrations from fonets, with soundness, completeness and a full-completeness theorem. Binding, unification and dependency data participate in the construction. [arxiv.org](https://arxiv.org/pdf/2104.13124?utm_source=chatgpt.com) | Recover those data and their correctness conditions geometrically, including their behaviour under composition. |

There is a positive normalization result on the intuitionistic side: Heijltjes–Hughes–Straßburger prove confluence and strong normalization using trees whose vertices are intuitionistic combinatorial proofs and whose edges are cuts. Their mechanism corresponds to closed-cut reduction. That supplies additional structure for an intuitionistic realization project, but it does not establish the requested surface projection theorem. [drops.dagstuhl.de](https://drops.dagstuhl.de/storage/00lipics/lipics-vol228-fscd2022/LIPIcs.FSCD.2022.19/LIPIcs.FSCD.2022.19.pdf?utm_source=chatgpt.com)

The result established here is therefore a specific impossibility theorem: **a realization preserving exact classical combinatorial-proof identity cannot make every Hughes cut reduction an invertible geometric deformation.** A realization with a specified associative composition, an independently defined geometric admissibility condition, and the exact projection-fibre theorem remains unconstructed in this analysis.
