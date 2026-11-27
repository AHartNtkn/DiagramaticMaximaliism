# Q09 · Complete resolution: finite ternary relations and incidence diagrams

This resolves every obligation in `Q09-request-01.md` for its specified categories and morphisms. Ordered coordinates, repeated coordinates, empty element sets, and empty relations are all allowed throughout.

## Results

Write \(F\) for the incidence realization. Its essential image consists exactly of the diagrams whose joint-port map \(T\to V^3\) is injective.

| Question | Answer |
|---|---|
| Is \(F\) fully faithful? | Yes. |
| Binary products | Preserved and reflected. |
| Induced substructures on specified element subsets | Preserved and reflected, using all tuple vertices whose three ports lie in the subset. |
| Coequalizers of arbitrary parallel homomorphisms | Reflected; preservation fails in general. |
| When is a particular coequalizer preserved? | Exactly when its geometric coequalizer has an injective joint-port map; an explicit criterion on the parallel pair is proved in §5. |
| Does merging tuple vertices with identical ordered ports recover the relational coequalizer? | Yes, functorially, by a left adjoint \(L\dashv F\). |

The only failed preservation claim among those requested is preservation of all coequalizers. Section 6 gives a finite counterexample, proves the universal-property failure, and proves minimality in total input size.

## 1. Categories and notation

Let \(\mathsf{Rel}_3\) denote the category whose structures are pairs \(A=(X_A,R_A)\), with \(X_A\) finite and \(R_A\subseteq X_A^3\). A morphism \(f:A\to B\) is a function \(f:X_A\to X_B\) satisfying

\[
f^3[R_A]\subseteq R_B,
\qquad
f^3(a_1,a_2,a_3)=(f(a_1),f(a_2),f(a_3)).
\]

Let \(\mathsf{Inc}_3\) denote the category of finite diagrams

\[
D=(V_D,T_D,p_1^D,p_2^D,p_3^D),
\qquad p_i^D:T_D\to V_D.
\]

A morphism \((u,v):D\to E\) consists of functions \(u:V_D\to V_E\) and \(v:T_D\to T_E\) satisfying

\[
u\circ p_i^D=p_i^E\circ v\quad(i=1,2,3).
\]

Define

\[
j_D:T_D\to V_D^3,
\qquad j_D(t)=(p_1^D(t),p_2^D(t),p_3^D(t)).
\]

The realization is

\[
F(A)=(X_A,R_A,\pi_1,\pi_2,\pi_3),
\qquad F(f)=(f,f^3|_{R_A}).
\]

If \(J\) has two sorts \(T,V\), three distinct arrows \(T\to V\), and no other nonidentity arrows, then \(\mathsf{Inc}_3=\mathsf{FinSet}^{J}\). Riehl's theorem on limits and colimits in functor categories applies with this finite \(J\) and \(\mathsf{FinSet}\): the requested products and coequalizers are computed separately on the two sets, with induced port maps. See [R1], Proposition 3.4.9 in the linked edition. Explicit universal-property proofs are also given below.

## 2. Full faithfulness and essential image

### Proposition 1: full faithfulness

For all \(A,B\), the function

\[
\mathsf{Rel}_3(A,B)\longrightarrow
\mathsf{Inc}_3(F(A),F(B)),\qquad f\longmapsto F(f)
\]

is a bijection.

**Proof.** Let \((u,v):F(A)\to F(B)\) be an incidence morphism. For every \(r=(r_1,r_2,r_3)\in R_A\), the port equations force

\[
v(r)_i=u(r_i)\quad(i=1,2,3),
\qquad\text{hence}\qquad v(r)=u^3(r).
\]

Since \(v(r)\in R_B\), the function \(u\) is relation preserving. Conversely, every relation-preserving \(u\) gives exactly this incidence morphism. The vertex function determines the morphism uniquely. Thus the displayed function is bijective. ∎

The availability of additional diagrams with parallel tuple vertices does not change this conclusion: full faithfulness concerns maps between the realized diagrams.

### Proposition 2: essential image

\[
D\in\operatorname{EssIm}(F)
\quad\Longleftrightarrow\quad
j_D\text{ is injective}.
\]

**Proof.** For \(F(A)\), the joint-port map is the inclusion \(R_A\hookrightarrow X_A^3\), so it is injective. Injectivity is invariant under incidence isomorphism.

Conversely, if \(j_D\) is injective, set \(R_D=j_D[T_D]\subseteq V_D^3\). Then

\[
(\operatorname{id}_{V_D},j_D):D\xrightarrow{\cong}F(V_D,R_D)
\]

is an incidence isomorphism, because its two functions are bijections and commute with every port. ∎

Thus the condition is exactly

\[
\forall t,t'\in T_D,\quad
\bigl(p_1(t)=p_1(t')\land p_2(t)=p_2(t')\land p_3(t)=p_3(t')\bigr)
\Longrightarrow t=t'.
\]

No individual port map must be injective. Equalities such as \(p_1(t)=p_2(t)\), and element vertices incident to no tuple, are permitted.

## 3. Merging duplicate port triples is a reflector

Define

\[
L:\mathsf{Inc}_3\to\mathsf{Rel}_3,
\qquad L(D)=(V_D,j_D[T_D]),
\qquad L(u,v)=u.
\]

This is a functor: for an incidence morphism \((u,v):D\to E\),

\[
u^3(j_D(t))=j_E(v(t)),
\]

so \(u\) preserves the relation. Identities and composition follow from those of the vertex functions.

### Proposition 3: adjunction

\[
L\dashv F,\qquad LF=\operatorname{id}_{\mathsf{Rel}_3}.
\]

**Proof.** For a relational structure \(A\), a function \(u:V_D\to X_A\) defines a morphism \(L(D)\to A\) precisely when

\[
u^3(j_D[T_D])\subseteq R_A.
\]

The same condition is necessary and sufficient for an incidence morphism \(D\to F(A)\) with vertex function \(u\). Its tuple function is forced to be

\[
t\longmapsto u^3(j_D(t)).
\]

This gives a bijection of the two hom-sets, natural in \(D\) and \(A\). Also \(LF(A)=A\) on structures and morphisms. ∎

The unit is

\[
\eta_D=(\operatorname{id}_{V_D},j_D):D\longrightarrow F L(D).
\]

It identifies exactly the tuple vertices with equal ordered port triples. Equivalently, quotient \(T_D\) by \(t\equiv t'\iff j_D(t)=j_D(t')\). Using the triple itself as the quotient label makes no choice of representatives.

This is also a specialization of Grilliette's simplification theorem [R3], Theorem 2.5 and Corollary 2.6. Indeed,

\[
\mathsf{Inc}_3\cong
(\operatorname{id}_{\mathsf{FinSet}}\downarrow(-)^3).
\]

Vertex evaluation has right adjoint \(K(V)=(V,V^3,\pi_1,\pi_2,\pi_3)\). Its unit \((\operatorname{id}_V,j_D)\) factors through \((V,j_D[T_D])\) by a surjection on tuples followed by an injection. In \(\mathsf{FinSet}^{J}\), this is a regular-epimorphism/monomorphism factorization, since finite-set quotients and injections apply separately to both sorts. Thus the theorem's hypotheses hold. Corollary 3.2 identifies its simplicity condition with injectivity of \(j_D\).

## 4. Products and induced substructures

### Proposition 4: binary products are preserved and reflected

For \(A=(X,R)\) and \(B=(Y,S)\), their relational product is

\[
A\times B=(X\times Y,P),
\]

where

\[
P=\{((x_1,y_1),(x_2,y_2),(x_3,y_3)):
(x_1,x_2,x_3)\in R,
(y_1,y_2,y_3)\in S\}.
\]

The projections preserve relations. Given homomorphisms \(a:C\to A\), \(b:C\to B\), the unique underlying function \(c\mapsto(a(c),b(c))\) preserves relations by the displayed definition of \(P\). This proves the relational universal property.

The incidence product has vertex set \(X\times Y\), tuple set \(R\times S\), and ports

\[
p_i(r,s)=(r_i,s_i).
\]

Its universal property follows by pairing the two vertex functions and the two tuple functions of any cone. The bijection

\[
P\longrightarrow R\times S,
\qquad
((x_1,y_1),(x_2,y_2),(x_3,y_3))
\longmapsto
((x_1,x_2,x_3),(y_1,y_2,y_3))
\]

together with the identity on \(X\times Y\) is an incidence isomorphism commuting with the projections. Therefore \(F\) preserves binary products.

For reflection, suppose a cone in \(\mathsf{Rel}_3\) becomes a product cone after applying \(F\). Apply its incidence universal property to each realized relational cone. Proposition 1 uniquely converts the mediating incidence map to a relational map and transfers its factorization equations and uniqueness. Hence the original cone is a product cone. This is the full-faithfulness reflection principle in [R1], Lemma 3.4.5.

### Proposition 5: induced substructures are preserved and reflected

For a specified subset \(U\subseteq X\), the induced relational structure is

\[
A|_U=(U,R\cap U^3).
\]

For an incidence diagram \(D\) and \(U\subseteq V_D\), its induced restriction on element vertices is

\[
D|_U=
\left(U,T_U,p_1|_{T_U},p_2|_{T_U},p_3|_{T_U}\right),
\qquad
T_U=\bigcap_{i=1}^3 p_i^{-1}(U).
\]

For \(D=F(A)\), this set of tuples is exactly \(R\cap U^3\). Consequently,

\[
F(A|_U)=F(A)|_U,
\]

including the specified inclusion maps.

Conversely, let \(A'=(U,R')\) with \(R'\subseteq R\cap U^3\). Its realized inclusion into \(F(A)\) is induced on \(U\) if and only if

\[
R'=\bigcap_i\pi_i^{-1}(U)=R\cap U^3,
\]

which is exactly the condition that \(A'\) be the induced relational substructure. This also covers inclusions given by injective maps after identification with their specified vertex images.

An arbitrary incidence subdiagram may omit some tuples whose ports lie in \(U\); it need not be this induced restriction. The assertion concerns precisely the restriction defined above.

## 5. Arbitrary parallel pairs and both coequalizers

Let \(f,g:A\rightrightarrows B\), where \(A=(X_A,R_A)\) and \(B=(X_B,R_B)\). For a set of pairs \(S\), write \(\operatorname{Eq}(S)\) for the least equivalence relation \(E\) on the specified set satisfying \(S\subseteq E\).

Define two different equivalence relations:

\[
E=\operatorname{Eq}\{(f(a),g(a)):a\in X_A\}
\quad\text{on }X_B,
\]

\[
H=\operatorname{Eq}\{(f^3(r),g^3(r)):r\in R_A\}
\quad\text{on }R_B.
\]

Let \(Q=X_B/E\), with quotient \(q:X_B\to Q\), and let \(h:R_B\to R_B/H\) be the tuple quotient.

### 5.1 Relational coequalizer

It is

\[
B\xrightarrow{q}C_{\mathrm{rel}}
=\bigl(Q,q^3[R_B]\bigr).
\tag{1}
\]

**Proof.** The displayed \(q\) is relation preserving and satisfies \(qf=qg\). If a homomorphism \(a:B\to C\) satisfies \(af=ag\), its underlying function factors uniquely as \(a=\bar a q\). For every \(q^3(r)\in q^3[R_B]\),

\[
\bar a^3(q^3(r))=a^3(r)\in R_C.
\]

Thus \(\bar a\) is relation preserving. Its uniqueness as a function proves uniqueness as a homomorphism. ∎

### 5.2 Geometric coequalizer

It is

\[
F(B)\xrightarrow{(q,h)}C_{\mathrm{inc}}
=\bigl(Q,R_B/H,\bar p_1,\bar p_2,\bar p_3\bigr),
\qquad
\bar p_i([r]_H)=[r_i]_E.
\tag{2}
\]

The ports are well-defined. Each generating pair \(f^3(r),g^3(r)\) for \(H\) has corresponding coordinates related by \(E\). Equality of quotient coordinates then persists along any finite chain of such pairs in either direction.

**Proof of the universal property.** Suppose an incidence map \((a,b):F(B)\to D\) coequalizes \(F(f),F(g)\). There are unique functions

\[
\bar a:Q\to V_D,\qquad
\bar b:R_B/H\to T_D,
\qquad
a=\bar a q,\quad b=\bar b h.
\]

They commute with the ports because, for every \(r\in R_B\),

\[
p_i^D\bar b([r]_H)
=p_i^D b(r)
=a(r_i)
=\bar a([r_i]_E)
=\bar a\bar p_i([r]_H).
\]

Thus \((\bar a,\bar b)\) is the unique factorization in \(\mathsf{Inc}_3\). ∎

### 5.3 Necessary and sufficient condition on the parallel pair

Define

\[
K=\ker(q^3|_{R_B})
=\{(r,s)\in R_B^2:r_i\mathrel E s_i\text{ for }i=1,2,3\}.
\]

We always have \(H\subseteq K\), by the port well-definedness argument. The joint-port map of (2) is

\[
\bar j:R_B/H\to Q^3,
\qquad [r]_H\longmapsto q^3(r).
\]

### Theorem 6: exact preservation criterion

The following are equivalent:

1. \(C_{\mathrm{inc}}\in\operatorname{EssIm}(F)\).
2. \(\bar j\) is injective.
3. \(H=K\).
4. Whenever \(r,s\in R_B\) satisfy \(r_i\mathrel E s_i\) for all three coordinates, there is a finite chain from \(r\) to \(s\) in which each step is \(f^3(a)\leftrightarrow g^3(a)\) for some \(a\in R_A\).
5. \(F\) preserves the coequalizer of this particular pair \(f,g\).

**Proof.** Proposition 2 proves (1) iff (2). Since \(H\subseteq K\), injectivity of \(\bar j\) is exactly equality of these equivalence relations. The chain description is precisely the definition of \(H\), including chains of length zero.

For (5), the canonical comparison is

\[
\kappa:C_{\mathrm{inc}}\to F(C_{\mathrm{rel}}),
\qquad
\kappa_V=\operatorname{id}_Q,
\quad
\kappa_T([r]_H)=q^3(r).
\tag{3}
\]

It satisfies \(F(q)=\kappa\circ(q,h)\). Its tuple function is surjective onto \(q^3[R_B]\), so \(\kappa\) is an isomorphism exactly when \(\bar j\) is injective. If it is an isomorphism, the coequalizer property of (2) transfers to \(F(q)\). Conversely, if \(F(q)\) is a coequalizer, uniqueness of coequalizers makes this canonical comparison an isomorphism. ∎

**Finite graph formulation.** Put an undirected edge \(f(a)-g(a)\) on \(X_B\) for each \(a\in X_A\). Separately put an undirected edge \(f^3(r)-g^3(r)\) on \(R_B\) for each \(r\in R_A\). Their reachability equivalences are \(E\) and \(H\). Preservation means that every nonempty set

\[
R_B\cap(C_1\times C_2\times C_3),\qquad C_i\in X_B/E,
\]

is connected by the second graph. Its edges never leave such a set.

The obstruction is therefore precise: identifying vertices coordinate by coordinate can make two distinct \(H\)-classes have identical port triples. Incidence coequalizers do not identify those classes unless the tuple maps generate that identification.

The criterion also applies to a parallel pair of arbitrary incidence maps \((f_V,f_T),(g_V,g_T):D\rightrightarrows E'\). Quotient \(V_{E'}\) by the equivalence generated by \((f_V(x),g_V(x))\), and \(T_{E'}\) by the equivalence generated by \((f_T(t),g_T(t))\). If \(q\) is the vertex quotient and \(H_T\) the latter equivalence, the quotient is in the essential image exactly when \(H_T=\ker(q^3\circ j_{E'})\). The same proofs apply; this version does not assume either diagram is realized.

### 5.4 Reflection of coequalizers

Suppose a relational morphism \(e:B\to C\) becomes a coequalizer of \(F(f),F(g)\) after applying \(F\). Faithfulness first gives \(ef=eg\). For every homomorphism \(a:B\to D\) with \(af=ag\), the incidence universal property gives a unique map \(k:F(C)\to F(D)\) satisfying \(kF(e)=F(a)\). Fullness writes \(k=F(\bar a)\); faithfulness gives \(\bar a e=a\) and uniqueness. Hence \(e\) is a relational coequalizer.

Thus \(F\) reflects every coequalizer, despite the failure of unrestricted preservation.

## 6. Finite counterexample

Take

\[
A=(\{a\},\varnothing),
\qquad
B=(\{0,1\},\{(0,0,0),(1,1,1)\}),
\qquad
f(a)=0,\quad g(a)=1.
\]

Both functions are homomorphisms because \(R_A=\varnothing\). The relation \(E\) identifies \(0\) with \(1\), whereas \(H\) is equality on the two triples: it has no generating pairs.

Consequently:

| Category of coequalizer | Element vertices | Tuple vertices / relation |
|---|---|---|
| \(\mathsf{Inc}_3\) | One vertex \(*\) | Two distinct tuple vertices, both with ports \((*,*,*)\) |
| \(\mathsf{Rel}_3\) | One element \(*\) | The one-element relation \(\{(*,*,*)\}\) |

The realized relational quotient is not a geometric coequalizer. For a direct witness, take as target \(D\) the first row's incidence diagram. There is a map \(F(B)\to D\) sending both element vertices to \(*\) and sending the two tuple vertices to distinct tuple vertices. It coequalizes \(F(f),F(g)\), because \(F(A)\) has no tuple vertices. It cannot factor through the realized relational quotient: a function from that quotient's singleton tuple set cannot recover two different tuple images.

This example is minimal for the size \(\lvert X_A\rvert+\lvert R_A\rvert+\lvert X_B\rvert+\lvert R_B\rvert\). A failure requires at least two tuples of \(B\), hence at least two elements of \(B\), since a set of size at most one has at most one ordered triple. Some nontrivial vertex identification is also required, so \(X_A\) must be nonempty. The resulting lower bound is \(2+2+1=5\), achieved here.

## 7. Functorial recovery of the relational coequalizer

Apply \(L\) to (2). Its relation is the image of \(\bar j\), namely

\[
\{q^3(r):r\in R_B\}.
\]

Therefore

\[
L\bigl(\operatorname{coeq}_{\mathsf{Inc}_3}(F(f),F(g))\bigr)
=\operatorname{coeq}_{\mathsf{Rel}_3}(f,g)
\tag{4}
\]

for the displayed choices of quotient sets. Equation (3) is precisely the unit \(\eta_{C_{\mathrm{inc}}}\).

To make functoriality explicit, let \(f',g':A'\rightrightarrows B'\), and let homomorphisms \(a:A\to A'\), \(b:B\to B'\) satisfy

\[
bf=f'a,\qquad bg=g'a.
\]

Then \(b\) sends each generating vertex pair for \(E\) to a generating pair for \(E'\), and \(b^3\) sends each generating tuple pair for \(H\) to a generating pair for \(H'\). Thus the quotient map is

\[
[x]_E\longmapsto[b(x)]_{E'},
\qquad
[r]_H\longmapsto[b^3(r)]_{H'}.
\]

After merging equal port triples, its tuple function sends \(q^3(r)\) to \((q')^3(b^3(r))\). These maps commute with \(\kappa\), and identities and composition follow from those of \(a,b\). Hence (4) is natural in the parallel pair. It also follows from the adjunction \(L\dashv F\).

Merging duplicates recovers the relational coequalizer. When \(\kappa\) is not invertible, the merged diagram is no longer a coequalizer in the original incidence category; the counterexample's target \(D\) detects that loss of universality. In particular, the endofunctor \(FL\) need not preserve incidence coequalizers, although \(L:\mathsf{Inc}_3\to\mathsf{Rel}_3\) does.

## 8. Size bounds and finite construction

Put \(n_A=\lvert X_A\rvert\), \(m_A=\lvert R_A\rvert\), and similarly for \(B\). Every relational structure satisfies \(m_A\le n_A^3\).

| Construction | Number of element vertices | Number of tuple vertices / relation triples |
|---|---:|---:|
| \(F(A)\) | \(n_A\) | \(m_A\) |
| Product of \(A,B\), in either category | \(n_A n_B\) | \(m_A m_B\) |
| Induced restriction to \(U\subseteq X_A\), \(u=\lvert U\rvert\) | \(u\) | \(m_U=\lvert R_A\cap U^3\rvert\le\min(m_A,u^3)\) |
| Geometric coequalizer of \(F(f),F(g)\) | \(k=\lvert X_B/E\rvert\le n_B\) | \(\ell=\lvert R_B/H\rvert\le m_B\) |
| Relational coequalizer of \(f,g\) | The same \(k\) | \(h=\lvert q^3[R_B]\rvert\le\min(\ell,k^3)\) |
| \(L(D)\), where \(\lvert V_D\rvert=n,\lvert T_D\rvert=m\) | \(n\) | \(\lvert j_D[T_D]\rvert\le\min(m,n^3)\) |

Each diagram with \(n\) element vertices and \(m\) tuple vertices has \(n+m\) vertices of its two sorts and exactly \(3m\) labeled port incidences. Repeated coordinates do not reduce that last count: the incidences are indexed by \((t,i)\) with \(i\in\{1,2,3\}\).

Additional bounds follow by counting possible identifications:

\[
\max(1,n_B-n_A)\le k\le n_B\quad(n_B>0),
\]

\[
\max(1,m_B-m_A)\le\ell\le m_B\quad(m_B>0).
\]

There are at most \(n_A\) generating edges for \(E\) and \(m_A\) generating edges for \(H\); each can reduce the number of equivalence classes by at most one. If the set being quotiented is empty, its quotient size is zero. Also \(h=0\) exactly when \(m_B=0\), and otherwise \(1\le h\le\ell\). Preservation is equivalent to \(h=\ell\), because \(\kappa_T\) is a surjection between finite sets.

For induced restrictions, the exact universal interval is

\[
\max(0,m_A-(n_A^3-u^3))\le m_U\le\min(m_A,u^3).
\]

At most \(n_A^3-u^3\) relation triples can belong to \(X_A^3\setminus U^3\), which proves the lower bound. Both endpoints are attainable whenever the input counts are feasible.

There is no general bound \(\ell\le k^3\). For any \(n\ge1\), take \(X_B=\{0,\ldots,n-1\}\), \(R_B=X_B^3\), \(X_A=\{1,\ldots,n-1\}\), \(R_A=\varnothing\), \(f(a)=0\), and \(g(a)=a\). Then

\[
k=1,\qquad\ell=n^3,\qquad h=1.
\]

Thus the geometric quotient can retain all \(m_B\) tuple vertices even after all its element vertices have been identified. The bounds by \(n_B,m_B\) are attained by identity parallel pairs; the product counts are exact.

**Construction and decision algorithm.** Compute reachability in the two finite graphs of §5.3. For each tuple class under \(H\), compute its ordered triple of vertex classes under \(E\). The criterion holds exactly when no two distinct tuple classes produce the same triple. Replacing all equal triples by a single triple constructs \(L(C_{\mathrm{inc}})\).

For indexed input lists, the construction uses \(O(n_A+n_B+m_A+m_B)\) storage. A deterministic implementation can sort \(R_B\), find \(f^3(r),g^3(r)\) by binary search, construct both adjacency lists, compute reachability, and sort the resulting triples. It uses

\[
O\bigl(n_A+n_B+(m_A+m_B)\log(2+m_B)\bigr)
\]

word operations, assuming element identifiers and input-map lookup fit in one word. This bound follows from at most two tuple lookups per \(r\in R_A\), two linear graph traversals, and sorting at most \(m_B\) triples. No search over structures or maps is required.

## 9. Comparison with directed hypergraphs

Fritz–Liang define directed hypergraphs by vertex sets, a separate edge set for each input/output arity, ordered port maps, and morphisms preserving all those maps [R2], Definitions 3.1–3.2. Restrict to finite sets and edges of arity \((2,1)\), and identify

\[
\operatorname{in}_1=p_1,\qquad
\operatorname{in}_2=p_2,\qquad
\operatorname{out}_1=p_3.
\]

This gives exactly \(\mathsf{Inc}_3\). The two source positions and one target position are a fixed convention for the three ordered ports. Repeated endpoints, loops, and different edges with equal ordered endpoints are allowed. No acyclicity or restriction on morphisms is imposed here.

Under this identification, \(F\) gives an equivalence from \(\mathsf{Rel}_3\) to the full subcategory of simple hypergraphs of this fixed ordered arity, where “simple” means at most one edge at any ordered endpoint triple. A simple hypergraph may use independently named edges; its joint-port map identifies them bijectively with a relation. Repeated endpoints remain permitted.

The dependence on set-valued relations is exact:

1. **Uniqueness of a tuple map from a vertex map.** It holds when the target joint-port map is injective. It is the reason vertex functions alone suffice for relational homomorphisms. In a multihypergraph target, a vertex function can have several edge-map lifts: a single loop can be sent to either of two parallel loops.
2. **The essential-image restriction.** Injectivity of \(T\to V^3\) expresses precisely the absence of multiple tuple records for the same ordered triple.
3. **The coequalizer discrepancy.** The relational quotient must be a set of triples, so all equal quotient triples denote the same relation member. The incidence quotient retains independent edge identities unless the parallel pair forces their equality. This is exactly why preservation can fail.
4. **Product, restriction, and quotient formulas for incidence diagrams.** These work without injectivity of the joint-port map. If the source category is instead the category of finite sets \(V,T\) with \(T\to V^3\), with both vertex and edge functions as morphisms, its incidence realization is an equivalence with the entire target category. It then preserves and reflects all the requested constructions.
5. **The cubic tuple bound.** \(m\le n^3\) follows from injectivity of \(T\to V^3\). A multihypergraph with one vertex may have arbitrarily many distinct tuple vertices.

Ordering and repeated coordinates are separate issues from simplicity. For \(a\ne b\), the distinct triples \((a,b,c)\) and \((b,a,c)\) have the same source set \(\{a,b\}\) and target set \(\{c\}\), while \((a,a,c)\) has only one element in its source set. A convention using unordered source/target sets would forget this information. The comparison above is to ordered, fixed-arity hypergraphs with independent edge identities and port-preserving pairs of functions.

## 10. Empty cases and obligation audit

If \(V_D=\varnothing\), the total functions \(T_D\to V_D\) force \(T_D=\varnothing\). If \(X_B=\varnothing\), the existence of \(f,g\) forces \(X_A=\varnothing\). If \(X_A=\varnothing\), the two arrows coincide and both coequalizers are identities. If \(R_B=\varnothing\), then \(R_A=\varnothing\), both tuple quotients are empty, and preservation holds. If only \(R_A=\varnothing\), vertex identification can still occur; preservation is then exactly injectivity of \(q^3|_{R_B}\). All product and induced-restriction formulas also allow empty sets. No argument requires distinct coordinates.

| Requested obligation | Resolution |
|---|---|
| Full faithfulness | Proposition 1. |
| Essential-image incidence condition | Proposition 2. |
| Binary product preservation and reflection | Proposition 4. |
| Specified induced-substructure preservation and reflection | Proposition 5. |
| Both coequalizers for every parallel pair | Equations (1) and (2), with universal-property proofs. |
| Coequalizer reflection | §5.4. |
| Counterexample and precise obstruction | Theorem 6 and §6. |
| Necessary and sufficient condition on a pair | Theorem 6, especially \(H=\ker(q^3|_{R_B})\). |
| Functorial merging and recovery | Proposition 3 and §7. |
| Input-size bounds and effective criterion | §8. |
| Directed-hypergraph comparison and dependence on relation-as-set | §9. |
| Empty sets and repeated coordinates | Formulas throughout and §10. |

No obligation in the attached request remains unresolved.

## References

- **[R1]** Emily Riehl, *Category Theory in Context*. [Author-hosted text](https://emilyriehl.github.io/files/context.pdf). Proposition 3.4.9 in the linked edition gives pointwise limits and colimits in functor categories; Lemma 3.4.5 gives reflection of limits and colimits by fully faithful functors. The pointwise result is Proposition 3.3.9 in the 2016 first edition.
- **[R2]** Tobias Fritz and Wendong Liang, “Free gs-Monoidal Categories and Free Markov Categories,” *Applied Categorical Structures* **31**, article 21 (2023). [Published article](https://doi.org/10.1007/s10485-023-09717-0), Definitions 3.1–3.2. These definitions, restricted to one fixed arity, identify the stated incidence category with the indicated category of directed hypergraphs.
- **[R3]** Will Grilliette, “Simplification for Graph-like Objects,” [arXiv:2012.08772v4](https://arxiv.org/abs/2012.08772), 16 February 2024, preprint. Theorem 2.5, Corollary 2.6, and Corollary 3.2 give a general formulation of the reflector proved directly in §3.
