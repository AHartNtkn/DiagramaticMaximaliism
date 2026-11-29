# Q39 resolution: finite-state order synthesis is undecidable under the slice promise

## Result

**The requested existence decision is undecidable.** More precisely, existence of the requested comparator is recursively enumerable complete, with a hardness reduction whose every output satisfies the finite-slice promise. The reduction can be restricted further so that every length slice is a finite forest and admits an induced embedding into a hypercube realized by disjoint adjacent handle pairs.

There is an effective positive synthesis procedure: enumerate finite automata, check every obligation, and return the first valid comparator. There is no algorithm that always terminates and correctly decides existence on the promised inputs.

The proof below gives the missing promise-preserving reduction. Its only external undecidability input is Barceló, Figueira, and Morvan's reversible-machine reachability-regularity theorem [1, Lemma 4.2 and Appendix A]. The bounded-degree modification, padding argument, induced cube construction, word encoding, and comparator reduction are proved here. The independent-labels result linked in the request is not used.

## 1. Definitions and verification

Write \([n]=\{1,\ldots,n\}\). A state \(w\in L\cap A^n\) has exactly these handles, identified across all states of that length. Let \(\prec_w\) be the strict total order specified by a proposed comparator. Let \(\mathsf P_n\) be the graph whose vertices are the strict total orders on \([n]\), with an edge exactly when one order is obtained from the other by interchanging two consecutive handles.

The comparator must give an injective induced-graph map

\[
 (L\cap A^n,E_n)\longrightarrow\mathsf P_n
\]

for every \(n\). Here “induced” means that both edges and nonedges between represented states are preserved. It says nothing about unrepresented orders.

### 1.1 Verification is decidable

The comparator alphabet can be taken to be \(A\times\{0,I,J\}\), restricted to words with exactly one \(I\)-mark and one distinct \(J\)-mark. Acceptance means that the handle marked \(I\) precedes the handle marked \(J\).

All the following counterexample languages are effectively regular.

1. **Totality and asymmetry:** some \(w\in L\) and distinct \(i,j\) have either both comparison directions accepted or neither accepted.
2. **Transitivity:** some \(w\in L\) and pairwise distinct \(i,j,k\) satisfy \(i\prec_w j\), \(j\prec_w k\), and \(i\not\prec_w k\).
3. **Failure of injectivity:** two distinct equal-length states have identical comparisons on every pair of handles.
4. **Failure of edit equivalence:** two distinct equal-length states satisfy exactly one of the input edit relation and output adjacent-swap relation.

For the last two checks, define

\[
 D(u,v)=\{(i,j):i<j\text{ in the input order and }
 [(i\prec_u j)\mathbin\oplus(i\prec_v j)]\}.
\]

The output orders agree exactly when \(D(u,v)=\varnothing\). They are adjacent exactly when \(|D(u,v)|=1\).

To justify the second statement, suppose the unique reversed pair is \(a,b\). If a third handle lies strictly between them in the first order, keeping both of its comparisons with \(a,b\) would contradict their reversal in the second order. Thus \(a,b\) were consecutive. Their reversal, with every other pair unchanged, is precisely the required adjacent swap. The converse follows by inspecting a swap of consecutive handles.

An automaton can recognize \(D\ne\varnothing\) by guessing a marked pair. It can recognize \(|D|\ge2\) by guessing two distinct unordered pairs, allowing those pairs to have a handle in common. Complement and intersection therefore recognize \(|D|=1\). Universal quantification is obtained by complementing, projecting, and complementing again, relative to the appropriate regular domains. These constructions also handle equality of orders and the three-position transitivity check.

Thus each obligation reduces to emptiness of an explicitly constructible finite automaton. For lengths zero and one, the comparison conditions are vacuous, and the injectivity check still applies. In particular, the empty word, when present, receives the unique empty order.

### 1.2 Positive synthesis

Enumerate all complete DFAs over the marked alphabet in increasing number of states, using any effective enumeration within each size. Run the preceding finite verification procedure on each. Return the first comparator that passes.

This terminates exactly on the positive inputs and returns the requested automaton. It proves recursive enumerability, without assuming a computable upper bound on comparator size.

## 2. A comparator necessarily gives a regular two-colouring

**Lemma 1.** From any DFA comparator defining strict total orders, one can effectively construct a DFA computing their permutation signs. Consequently, if the comparator satisfies the edit condition, its sign is a regular proper two-colouring of the edit graph.

**Proof.** For a state \(w\), define

\[
 s(w)=\bigl|\{(i,j):i<j\text{ and }j\prec_w i\}\bigr|\pmod2.
\]

This is the inversion parity relative to the input order of the handles. The fact that the comparator is regular does imply that this parity is regular; ordinary existential projection alone would not prove it.

Let \(Q\) be the comparator's states. Work over \(\mathbb F_2\), and for each input letter \(a\), let \(D_0(a),D_I(a),D_J(a)\) be the linear maps on \(\mathbb F_2^Q\) induced by its unmarked, \(I\)-marked, and \(J\)-marked transitions. A basis vector for state \(q\) is sent to the basis vector for the corresponding successor state.

Maintain three vectors, initialized to

\[
 (x_0,x_1,x_2)=(e_{q_0},0,0).
\]

On reading \(a\), update simultaneously:

\[
\begin{aligned}
 x'_0&=D_0(a)x_0,\\
 x'_1&=D_0(a)x_1+D_J(a)x_0,\\
 x'_2&=D_0(a)x_2+D_I(a)x_1.
\end{aligned}
\]

The three vectors count, modulo two, deterministic runs with no mark yet, with one earlier \(J\)-mark, and with an earlier \(J\)-mark followed by a later \(I\)-mark. Therefore

\[
 s(w)=\sum_{q\in F}x_2(q).
\]

The vector triple takes values in the finite set \((\mathbb F_2^Q)^3\), so it is a finite-state computation. The additions retain the multiplicities of different marking choices, including when they lead to the same comparator state.

An adjacent swap reverses exactly one unordered pair of handles. It therefore changes \(s\) by one modulo two. Hence \(s\) is a regular proper two-colouring whenever every edit is represented by an adjacent swap. ∎

This lemma applies to every possible comparator. It does not assume that the comparator uses the particular pair-swapping construction introduced below.

## 3. A bounded-degree automatic tree with an undecidable regular-colouring problem

### 3.1 The external theorem used

Reversible-machine halting is recursively enumerable complete: an effective reversible simulation preserves whether an ordinary machine halts. Bennett gives such a simulation and discusses the one-tape version [2]. Thus the source used below is an r.e.-complete halting problem, not merely an unspecified undecidable problem.

Barceló, Figueira, and Morvan prove the following effective reduction [1, Lemma 4.2, pp. 7–8; proof in Appendix A, p. 16]. From a deterministic reversible machine on empty input, construct a well-founded reversible machine \(T\) such that:

- its configuration language \(\mathrm{Conf}\subseteq\Sigma^*\) is regular;
- its one-step relation \(c\to_T c'\) is automatic;
- every configuration has at most one predecessor and one successor;
- its initial configuration \(c_0\) has no predecessor;
- there is no infinite backward configuration path;
- if the original machine halts, the set \(\mathrm{Reach}\) reachable from \(c_0\) is finite;
- if the original machine does not halt, \(\mathrm{Reach}\) is not regular.

Their construction adds a growing pair of unary counters to the simulated computation; the final two alternatives give a reduction from the halting problem. We use this precise theorem, not a claim that arbitrary automatic graphs already meet the order-realizability promise.

Here and in this section, “automatic” permits the usual right-padding of unequal-length words when a synchronous automaton reads their convolution. Section 4 converts the graph to a relation only between words of equal length.

### 3.2 Replacing the unbounded-degree root by a prefix tree

Let

\[
 I=\{c\in\mathrm{Conf}:\text{no }c'\text{ satisfies }c'\to_T c\},
 \qquad P=\operatorname{Pref}(I).
\]

Both languages are effectively regular. For \(I\), project the step relation to obtain configurations having predecessors, then complement relative to \(\mathrm{Conf}\). For \(P\), accept a prefix exactly when some continuation leads to an accepting state of an automaton for \(I\).

Choose five fresh one-letter tags \(t,m,b,r,z\). Form the regular vertex language

\[
 V_T=tP\;\cup\;m(P\setminus\{\varepsilon\})
 \;\cup\;b\mathrm{Conf}\;\cup\;r\mathrm{Conf}\;\cup\;\{zc_0\}.
\]

Put in exactly the following undirected edges:

| Endpoints | Condition |
|---|---|
| \(tu\;—\;mua\) | \(ua\in P\), \(a\in\Sigma\) |
| \(mv\;—\;tv\) | \(v\in P\setminus\{\varepsilon\}\) |
| \(bc\;—\;rc\) | \(c\in\mathrm{Conf}\) |
| \(rc\;—\;bc'\) | \(c\to_T c'\) |
| \(tc\;—\;bc\) | \(c\in I\setminus\{c_0\}\) |
| \(tc_0\;—\;zc_0\) and \(zc_0\;—\;bc_0\) | Always |

Each row specifies an effective automatic relation. The first uses equality of the prefix followed by one extra symbol; the other rows use equality, the configuration-step automaton, or regular restrictions. The tags keep the vertex types distinct.

The \(t\)- and \(m\)-vertices form the prefix tree of \(I\), with each tree edge subdivided once. Every configuration has a finite predecessor chain ending at an element of \(I\), because predecessors are unique and there is no infinite backward path. Thus each alternating \(b/r\) computation path attaches to the prefix tree exactly once. The path starting at \(c_0\) attaches by two edges; every other computation path attaches by one edge.

Consequently \(G_T\) is a connected tree. Its maximum degree is at most

\[
 d=|\Sigma|+2:
\]

a \(t\)-vertex has at most one parent, \(|\Sigma|\) children, and one computation attachment; all other vertices have degree at most two.

Normalize its unique proper two-colouring by giving \(t\varepsilon\) colour zero. It is then exactly

\[
\begin{aligned}
 \chi(tu)&=0, &\chi(mv)&=1, &\chi(zc_0)&=1,\\
 \chi(bc)&=0\iff c\in\mathrm{Reach},
 &\chi(rc)&=1-\chi(bc).
\end{aligned}
\]

Indeed, every original prefix-tree edge now has length two, every simulated configuration step goes from \(bc\) to \(bc'\) in two edges, and exactly the distinguished attachment has even length.

If \(\mathrm{Reach}\) is regular, these equations define regular colour classes. Conversely, for any regular proper colouring \(f\), regardless of its choice of colour names,

\[
 \mathrm{Reach}=\{c:f(bc)=f(t\varepsilon)\},
\]

which is regular. We have proved

\[
 G_T\text{ has a regular proper two-colouring}
 \iff \mathrm{Reach}\text{ is regular}
 \iff\text{the original machine halts}.
 \tag{1}
\]

The unbounded degree in the original colouring reduction is therefore unnecessary.

## 4. Converting to equal-length edges without losing the obstruction

**Lemma 2.** Any automatic graph can be converted effectively to an equal-length automatic graph, preserving existence of a regular proper two-colouring. Each new length slice is isomorphic to an induced finite restriction of the original graph.

**Construction.** For a graph \(G=(V,F)\) over \(\Delta\), choose a fresh symbol \(\#\), and put

\[
 V^\#=\{x\#^k:x\in V,\ k\ge0\}.
\]

Two words \(x\#^k,y\#^\ell\) are adjacent exactly when they have equal length and \(F(x,y)\) holds. The original convolution automaton checks the unpadded relation; a final \((\#,\#)\)-tail is ignored. The new language and relation are effectively regular.

The length-\(n\) slice is isomorphic to

\[
 G[V\cap\Delta^{\le n}],
\]

since each \(x\) of length at most \(n\) has exactly one padded copy of length \(n\). In particular, bounded degree and being a forest are preserved.

**Colouring equivalence.** A regular colouring of \(G\) extends by ignoring trailing \(\#\)'s. The converse needs an argument because a colouring of the padded graph can choose different orientations at different lengths.

Suppose a DFA computes a proper colouring \(f\) of \(V^\#\). Let \(\tau:Q\to Q\) be its transition on \(\#\). Since \(Q\) is finite, choose integers \(a\ge0\), \(b\ge1\) satisfying

\[
 \tau^{a+b}=\tau^a.
\]

For each \(x\), let \(k(x)\) be the unique integer in \([a,a+b-1]\) satisfying

\[
 |x|+k(x)\equiv0\pmod b,
\]

and define

\[
 g(x)=f(x\#^{k(x)}).
\]

This is regular: remember the DFA state after \(x\) and \(|x|\bmod b\), then use the appropriate fixed power of \(\tau\) in the acceptance condition.

For an original edge \(F(x,y)\), choose a common integer \(N\equiv0\pmod b\) with

\[
 N\ge\max(|x|,|y|)+a.
\]

Powers of \(\tau\) with exponents at least \(a\) and equal residues modulo \(b\) agree. Hence

\[
 g(x)=f(x\#^{N-|x|}),\qquad
 g(y)=f(y\#^{N-|y|}).
\]

The padded words on the right are adjacent, so their colours differ. Thus \(g\) is a regular proper colouring of \(G\). ∎

Finally, encode the finite alphabet \(\Delta\cup\{\#\}\) injectively by binary blocks of one fixed positive length. Regular languages and synchronous equal-length relations remain regular under this block coding. A regular colouring transfers in either direction by running a DFA on the fixed block encoding or by taking its inverse image. The tagged source vertices are nonempty, so every resulting binary vertex has length \(m\ge1\).

Combining this coding with Lemma 2 gives an effectively presented graph

\[
 G=(V,F),\qquad V\subseteq\{0,1\}^+,
\]

whose edges preserve length, whose degree is at most \(d\), whose length slices are forests, and whose regular two-colourability is equivalent to (1).

## 5. Odd subdivisions with induced cube embeddings

This section gives the geometric step needed for the promise.

**Lemma 3.** Let \(G=(V,F)\) be a length-preserving automatic graph on nonempty binary words, of maximum degree at most \(d\ge1\), and suppose each length slice is bipartite. One can effectively construct an automatic odd subdivision \(H\) of its slices such that:

1. every slice of \(H\) embeds inducedly in a cube with a linear number of coordinates;
2. a regular proper two-colouring of \(G\) yields a regular comparator for \(H\);
3. any regular comparator for \(H\) yields a regular proper two-colouring of \(G\).

### 5.1 Balanced binary codes and ports

Define the fixed block code

\[
 B(0)=11110000,\qquad B(1)=00001111,
\]

and extend it by concatenation. For a length-\(m\) vertex \(x\), let \(C_x=B(x)\).

Orient each undirected edge by \(e=(u,v)\), \(u<_{\rm lex}v\), and define its interleaved code

\[
 R_e=B(u_1)B(v_1)\cdots B(u_m)B(v_m).
\]

The code properties follow directly from the two eight-bit blocks:

\[
\begin{aligned}
 |C_x|&=8m, &\operatorname{wt}(C_x)&=4m,\\
 |R_e|&=16m, &\operatorname{wt}(R_e)&=8m,\\
 d_H(C_x,C_y)&=8d_H(x,y).
\end{aligned}
\tag{2}
\]

Moreover, for distinct edges \(e,f\) at the same length,

\[
 |\operatorname{supp}(R_e)\setminus\operatorname{supp}(R_f)|\ge4.
\tag{3}
\]

Some bit of their canonical endpoint pairs differs; its block contributes four 1-coordinates of \(R_e\) where \(R_f\) has zero.

Number the incident edges at each vertex by the lexicographic ranks of its neighbours:

\[
 p(x,\{x,y\})=1+|\{z:F(x,z),\ z<_{\rm lex}y\}|\in[d].
\]

Different edges incident to one vertex receive different ports. These port relations are effective automatic relations. For fixed \(k\le d\), require \(F(x,y)\) and exactly \(k-1\) distinct neighbours below \(y\). Fixed finite existential quantification, equality, lexicographic comparison, and the negation of another such witness are implemented by projection and complement of synchronous automata.

### 5.2 Coordinates and the route for one edge

Fix a length \(m\) and any proper colouring \(c\) of its finite graph. This colouring is used only to prove finite realizability; it need not be regular or supplied in the constructed input.

Use

\[
 D(m)=8m+16m+d+1=24m+d+1
\]

Boolean coordinates, written as four registers \((X,Y,P,z)\) of those respective lengths. Assign an original vertex \(x\) the cube vector

\[
 \Phi_c(x)=(C_x,0,0,c(x)).
\]

For an edge \(e=(u,v)\), set \(p=p(u,e)\) and \(q=p(v,e)\). Replace it by the following path of single-coordinate flips:

1. Turn on \(P_p\).
2. Write \(R_e\) into \(Y\), turning on its 1-coordinates in coordinate order.
3. If \(p\ne q\), turn off \(P_p\), then turn on \(P_q\). If \(p=q\), perform neither action.
4. Change \(X=C_u\) to \(X=C_v\), flipping each differing coordinate once, in coordinate order.
5. Flip \(z\) once.
6. Erase \(Y\), turning off the 1-coordinates of \(R_e\) in coordinate order.
7. Turn off \(P_q\).

Because \(c(v)=1-c(u)\), the last vector is exactly \(\Phi_c(v)\). The coordinate names in this action list depend only on \(u,v,p,q\), not on \(c\).

The path length is

\[
 \ell(e)=16m+8d_H(u,v)+2[p\ne q]+3.
\tag{4}
\]

It is odd and at most \(24m+5\). Define the abstract graph \(H\) by replacing each edge by this action-indexed path, with new internal vertices for that edge. The first and last vertices are the original endpoints; internal action records are distinct records. Thus \(H\), including all its path lengths, is defined without choosing a colouring.

### 5.3 Proof that the assignment is injective and induced

Call the part of a route with \(Y=R_e\) its **central path**. The two portions with a one-hot port vector and \(Y\ne R_e\), excluding the original endpoints, are its **source arm** and **target arm**. An arm based at \(x\) has fixed \(X=C_x\), fixed colour \(c(x)\), and the one-hot port assigned to its edge at \(x\). Its \(Y\)-support is a subset of \(\operatorname{supp}(R_e)\).

Every arm is a cube geodesic, since its eligible \(Y\)-coordinates are changed once each. Every central path is a cube geodesic: its port coordinates, differing \(X\)-coordinates, and colour coordinate are each changed at most once.

The following cases exclude every unwanted identification or adjacency.

| Two assigned vertices | Separation or exact adjacency condition |
|---|---|
| Distinct original vertices | Their \(X\)-coordinates differ at least 8 times by (2). |
| Central vertices of distinct edges | Their full edge codes differ at least 8 times. |
| A central vertex of \(e\) and an arm vertex of \(f\ne e\) | Their \(Y\)-coordinates differ at least 4 times by (3), because the arm uses only 1-coordinates of \(R_f\). |
| Arm vertices based at different original vertices | Their \(X\)-coordinates differ at least 8 times. |
| Arms of distinct edges at the same original vertex | Their distinct one-hot port vectors differ in two coordinates. |
| An original vertex and a central vertex | The latter has \(8m\ge8\) ones in \(Y\); the former has none. |
| An original vertex and an arm with a different base | Their \(X\)-coordinates differ at least 8 times. |
| An original vertex and an arm based there | Their distance is \(1+\operatorname{wt}(Y)\), equal to one exactly at that arm's intended endpoint connection. |

For completeness, consider the remaining cases within one route. Vertices on the same arm or the same central path are adjacent exactly when consecutive, since those paths are geodesics. The two opposite arms have \(X\)-distance at least eight, because \(u\ne v\).

For a source-arm vertex and a central vertex, the distance is exactly

\[
 (\text{number of edge-code 1s still unwritten})
 + (\text{number of central flips already performed}).
\]

The first summand is positive under the arm convention above. Their distance is one exactly for the last source-arm vertex and the first central vertex. At the other end, the corresponding formula is

\[
 (\text{number of edge-code 1s already erased})
 + (\text{number of central flips still unperformed}),
\]

which gives precisely the intended target-boundary edge. Every stage boundary is recorded once.

The same inequalities exclude distance zero for distinct abstract vertices. Thus \(\Phi_c\) is injective, and cube distance one occurs exactly on the edges of \(H\). This proves inducedness, not merely edge preservation.

## 6. Exact regular word encoding and handle allocation

We now specify a word presentation of \(H\), with enough input positions to realize the preceding cube. This also establishes that the construction is effective and does not smuggle a colouring or permutation into the input.

### 6.1 Alphabet and state records

For a source length \(m\ge1\), use output length

\[
 N(m)=2D(m)=48m+2d+2.
\tag{5}
\]

A word has a header of \(2d+2\) symbols, followed by \(m\) blocks of 48 symbols. Choose a finite alphabet consisting of:

- header symbols carrying a phase and two port numbers;
- body symbols \(\langle a,b,\mu\rangle\), where \(a,b\in\{0,1\}\) and \(\mu\in\{0,1,\ldots,24\}\);
- a separate filler symbol.

Only the first header position carries a header symbol; every remaining header position is filler. Only the first position of each 48-symbol block carries a body symbol; its remaining 47 positions are filler.

An **original-vertex record** has phase `BASE`, ports zero, body symbols \(\langle x_i,x_i,0\rangle\), and \(x\in V\).

An **internal record** stores the canonical edge \(e=(u,v)\), \(u<v\), by body symbols \(\langle u_i,v_i,\mu_i\rangle\). Its header records the correct ports \(p,q\) and one of these phases, describing the most recently executed action:

| Phase | Action just executed | Cursor condition |
|---|---|---|
| `ON` | Turn on source port \(p\) | All \(\mu_i=0\) |
| `WRITE` | Write one eligible \(Y\)-coordinate | Exactly one \(\mu_i\in\{9,\ldots,24\}\), pointing to a 1 of \(R_e\) |
| `OFF_OLD` | Turn off \(p\) | All cursors zero; allowed only if \(p\ne q\) |
| `ON_NEW` | Turn on \(q\) | All cursors zero; allowed only if \(p\ne q\) |
| `VERTEX` | Flip one differing \(X\)-coordinate | Exactly one \(\mu_i\in\{1,\ldots,8\}\), pointing to a difference between \(B(u_i)\) and \(B(v_i)\) |
| `FLIP` | Flip the colour coordinate | All cursors zero |
| `ERASE` | Erase one eligible \(Y\)-coordinate | Exactly one \(\mu_i\in\{9,\ldots,24\}\), pointing to a 1 of \(R_e\) |

Offsets 1–8 in a block name the local \(X\)-coordinates; offsets 9–16 name \(B(u_i)\) in \(Y\); offsets 17–24 name \(B(v_i)\) in \(Y\). The cursor marks an action coordinate, not an output comparison value.

The domain automaton checks the fixed header/block format, the phase and cursor requirements, \(F(u,v)\), lexicographic orientation, and both port ranks. All these conditions are regular by the constructions already given. There is one record per internal action except the final port-off action, which is identified with the target original vertex.

### 6.2 The synchronous edge automaton

The directed successor relation consists exactly of these cases; the final edit relation is its symmetric closure.

| From | To |
|---|---|
| `BASE` for \(u\) | `ON` for an edge \((u,v)\) |
| `ON` | `WRITE` at the first eligible \(Y\)-coordinate |
| `WRITE` before the last eligible coordinate | `WRITE` at the next eligible coordinate |
| Last `WRITE`, \(p\ne q\) | `OFF_OLD` |
| `OFF_OLD` | `ON_NEW` |
| `ON_NEW` | `VERTEX` at the first differing \(X\)-coordinate |
| Last `WRITE`, \(p=q\) | `VERTEX` at the first differing \(X\)-coordinate |
| `VERTEX` before the last differing coordinate | `VERTEX` at the next differing coordinate |
| Last `VERTEX` | `FLIP` |
| `FLIP` | `ERASE` at the first eligible \(Y\)-coordinate |
| `ERASE` before the last eligible coordinate | `ERASE` at the next eligible coordinate |
| Last `ERASE` | `BASE` for \(v\) |

Successive internal records must store the same endpoint pair and ports. Endpoint connections compare the original record's source projection with the appropriate endpoint track. Within a coordinate phase, a finite automaton checks that no eligible coordinate lies strictly between the two cursors; first and last eligibility are checked the same way. The tests refer only to fixed offsets and the symbols of the current block. There is at least one differing \(X\)-coordinate because \(u\ne v\), and there are \(8m\) eligible \(Y\)-coordinates.

The last row performs the final port-off action. Its source still has \(P_q=1\), so it is distinct from the target original vertex even though \(Y\) is already zero.

This specifies an effective synchronous irreflexive edit automaton. All its edges preserve the exact word length (5). Lengths not of that form, or corresponding to empty source slices, have empty state languages.

### 6.3 Allocating the handles

The \(N(m)\) input positions are grouped into the fixed adjacent pairs

\[
 (1,2),(3,4),\ldots,(2D(m)-1,2D(m)).
\]

Use the first \(d\) pairs for port bits and the next pair for the colour bit. In each 48-position body block, its first eight pairs are the local \(X\)-coordinates, its next eight pairs the local \(B(u_i)\)-coordinates of \(Y\), and its final eight pairs the local \(B(v_i)\)-coordinates of \(Y\).

Thus every cube coordinate is assigned exactly one pair of persistent input handles. The interleaving is essential to this explicit finite-state address scheme: it never requires locating the midpoint of an unbounded word or comparing two unbounded block lengths.

## 7. Regular colourings and regular comparators are equivalent for the constructed graph

### 7.1 A regular colouring yields the requested comparator

Suppose \(c:V\to\{0,1\}\) is a regular proper colouring. The cube bit assigned to any one marked handle pair of a state record is a regular predicate. Here are all its values.

- **Original-vertex record:** \(X=C_x\), \(Y=P=0\), and \(z=c(x)\).
- **Colour bit of an internal record:** \(z=c(u)\) in `ON`, `WRITE`, `OFF_OLD`, `ON_NEW`, and `VERTEX`; \(z=1-c(u)\) in `FLIP` and `ERASE`.
- **Vertex register:** \(X=C_u\) before `VERTEX`; during `VERTEX`, use the target bit at differing coordinates at or before the cursor and the source bit at the remaining coordinates; after `VERTEX`, \(X=C_v\).
- **Edge register:** zero in `ON`; in `WRITE`, retain the 1-coordinates of \(R_e\) at or before the cursor; full \(R_e\) in `OFF_OLD`, `ON_NEW`, `VERTEX`, and `FLIP`; in `ERASE`, retain its 1-coordinates strictly after the cursor.
- **Port register:** one-hot \(p\) in `ON` and `WRITE`; zero in `OFF_OLD`; one-hot \(q\) in `ON_NEW`, `VERTEX`, `FLIP`, and `ERASE`.

A DFA obtains \(c(u)\) by reading the source projection. The other tests use the finite phase, finite offset, the bits in the marked block, and whether that block/offset is before or after the action cursor. They are all finite-state tests. A mark may precede the information needed to answer it; the DFA remembers the finite local data and decides after reading the whole word.

Given cube bits \(a_1,\ldots,a_D\), define the displayed order by keeping the fixed handle pairs in their numerical order and reversing pair \((2k-1,2k)\) exactly when \(a_k=1\).

This is a strict total order and is injective as a function of the bit vector. Two such orders disagree exactly on the handle pairs whose bits differ. By Section 1.1, they are adjacent exactly when the bit vectors have Hamming distance one.

The comparator therefore works as follows: handles in different fixed pairs are compared by input order; handles in the same pair are compared by its regular bit predicate. Pair identity and the two offsets within a pair are regular tests. Section 5 proves exactly the required injectivity and edit equivalence on all state records.

This is an effective comparator construction given the colouring DFA. No output colouring, permutation, or comparison answer was supplied in the input state language.

### 7.2 Any comparator yields a regular colouring of the source

Conversely, suppose the constructed graph has any valid DFA comparator. Lemma 1 gives a regular proper sign colouring of \(H\), regardless of how that comparator orders the handles.

Restrict this colouring to original-vertex records. Every source edge was replaced by an odd-length path, by (4), so its two original endpoints have different colours. Taking the inverse image under the fixed header/block encoding of original vertices gives a regular proper two-colouring of \(G\).

Thus

\[
 H\text{ has a DFA comparator}
 \iff G\text{ has a regular proper two-colouring}.
 \tag{6}
\]

Together with Section 5.3, this completes Lemma 3.

## 8. Completing the undecidability reduction and checking the promise

Given an instance of the r.e.-complete reversible-machine halting problem, perform these effective constructions:

1. Apply the theorem in Section 3.1 and build the bounded-degree automatic tree \(G_T\).
2. Right-pad and fixed-block encode its vertices to obtain the equal-length binary graph \(G\) of Section 4.
3. Build the regular action records and synchronous edit relation for \(H\) in Sections 5–6.

By (1), Lemma 2, and (6),

\[
 \boxed{
 H\text{ has the requested comparator}
 \iff\text{the original machine halts}.
 }
\]

**Every generated input satisfies the promise, in both halting cases.** Each length slice of \(G\) is a finite induced subgraph of a tree, hence a forest and bipartite. Choose any proper colouring of that one finite graph. Section 5 gives an induced injection of its odd subdivision into \(Q_{D(m)}\). Section 7.1's fixed-pair construction turns that finite cube injection into an induced injection into \(\mathsf P_{2D(m)}\). This argument uses only existence of a finite colouring, not regularity across lengths.

The graph \(H\) is itself a forest in each slice, because subdivision creates no cycles. The degree bound is preserved, with every new internal vertex of degree two. Empty slices cause no difficulty, and the reduction has an empty length-zero slice, which the promise permits.

All inputs produced in the reduction therefore meet even stronger promises than requested. A decision procedure on the promised domain would decide machine halting. This proves undecidability. Together with the enumeration in Section 1.2, it proves the stated recursively enumerable completeness: the hardness reduction maps every machine, whether halting or not, into the promised domain.

## 9. Controls and an explicit promised negative instance

### 9.1 Controls from the request

For \(L=(00\mid01)^*\), retain the input order of the two-handle blocks and reverse a block precisely when its second letter is 1. The resulting orders agree exactly when every block bit agrees, and two orders are adjacent exactly when one block bit differs. Its comparator reads only block membership, relative input order, and the relevant second letter, all finite-state properties.

A triangle cannot embed in any \(\mathsf P_n\), since inversion parity changes on each edge and cannot change an odd number of times around a cycle. Such an input violates the promise.

All six permutations of three handles form a six-cycle under adjacent swaps: each has exactly two such neighbours, the six vertices are connected, and parity excludes a three-cycle. Encoding those six vertices by distinct length-three words supplies the stated finite positive control. A finite lookup comparator implements any selected such encoding.

There is no shortest-path or isometry assumption anywhere in the proof. The paths (4) deliberately can be longer than the cube distance between their original endpoints. Only induced adjacency among represented states is required.

### 9.2 A concrete promised input with no uniform comparator

The main reduction already proves the existence of negative promised inputs. The following elementary example makes that distinction explicit without referring to an unknown halting outcome.

Start with \(L_0=a^*b^*c^*\). In the length-\(m\) slice let \(r_m=c^m\). Put in the edges

\[
 a^p b^q c^r\;—\;a^{p+1}b^{q+1}c^{r-2}\qquad(r\ge2)
\]

and

\[
 r_m\;—\;a^p c^{m-p},\qquad
 r_m\;—\;b^p c^{m-p}\qquad(1\le p\le m).
\]

Both relations are synchronous regular. For the first, the two block boundaries shift by respectively one and two positions, so a finite automaton tracks the two constant displacements. For the root edges, the convolutions are directly of the forms \((c,a)^+(c,c)^*\) and \((c,b)^+(c,c)^*\), together with their reverses.

Every slice is a tree consisting of paths meeting only at \(r_m\). An arm is determined by \(p-q\), with the \(p=q\) path starting directly at the root. There are at most \(2m+1\) arms, and their maximum depth is at most \(\lceil m/2\rceil\).

Such a tree embeds inducedly into a cube as follows. Give each arm \(s\) two private coordinates \(e_s,f_s\), and use additional coordinates \(t_1,t_2,\ldots\) for depth. Assign

\[
 r_m\mapsto\varnothing,\qquad
 (s,1)\mapsto\{e_s\},\qquad
 (s,j)\mapsto\{e_s,f_s,t_1,\ldots,t_{j-2}\}\quad(j\ge2).
\]

Within one arm these sets differ in one coordinate exactly at consecutive depths. Different arms differ in at least two private coordinates. Thus the map is induced. At most \(6m\) coordinates suffice for \(m\ge1\): for \(m=1\), the bound \(2(2m+1)\le6m\) suffices; for \(m\ge2\), the required number is at most \(4m+2+(m-2)=5m\). The length-zero slice is a singleton.

Encode each letter by a distinct fixed block of length 12, for example \(a\mapsto a^{12}\), \(b\mapsto b^{12}\), \(c\mapsto c^{12}\). The length-\(12m\) slice now has \(12m\) handles, enough for the cube realization by adjacent pairs. If fewer than \(6m\) cube coordinates are used, keep every unused handle pair in numerical order. This is a regular presentation with the required promise.

Suppose it had a regular comparator. Pull its regular sign colouring back through the block encoding, and normalize at each length by XOR with the sign at \(c^m\). This normalized colouring is regular: \(w\mapsto c^{|w|}\) is a letterwise map, and XOR is a finite product construction.

The unique root-normalized colouring of the tree is

\[
 \bar s(a^pb^qc^r)=
 \begin{cases}
 p\bmod2,&p=q,\\
 (\min(p,q)+1)\bmod2,&p\ne q.
 \end{cases}
\]

Restrict to words in \((aa)^*(bb)^*\), so \(r=0\) and \(p,q\) are even. The colour-zero language would then be exactly

\[
 \{a^{2t}b^{2t}:t\ge0\}.
\]

This language is not regular: the prefixes \(a^{2t}\) are pairwise distinguishable by the suffixes \(b^{2t}\), so no finite-state automaton can recognize it. This contradiction proves that the explicitly described input has every finite realization required by the promise and no uniform comparator.

## 10. Verification artifact and scope

The accompanying `Q39-verify.py` is complete, uses only the Python standard library, and runs as:

```bash
python3 Q39-verify.py
```

It implements the exact balanced-code route from Section 5, including the interleaved coordinate allocation. It checks every graph on one through four labelled vertices with every proper binary colouring, 120 fixed-seed additional cases, and a complete bipartite graph \(K_{3,3}\). For each case it checks injectivity, odd path lengths, and all cube neighbours of every assigned vector against precisely the intended subdivision edges. Separate checks verify the cube-to-order map, the block-flip example including the empty word, and the six-cycle control.

The run completed with:

```text
PASS: 317 routing cases (196 exhaustive, 121 additional).
Checked 106546 encoded vertices; largest case 2024.
Maximum cube dimension 105; maximum edge-path length 101.
All images injective; all routes odd; all induced adjacencies exact.
Cube/order translation, block-flip control, empty word, and six-cycle controls passed.
```

These computations check the finite construction and controls. The all-length result follows from the proofs above; it is not inferred from finite testing.

## References

[1] Pablo Barceló, Diego Figueira, and Rémi Morvan. **Separating Automatic Relations.** Full version, arXiv:2305.08727v2, 2023. The source theorem used is Lemma 4.2 with its Appendix A proof; Theorem 4.4 supplies the related regular-colouring context. [Abstract](https://arxiv.org/abs/2305.08727v2) · [Full text](https://arxiv.org/pdf/2305.08727) · [Published MFCS version](https://doi.org/10.4230/LIPIcs.MFCS.2023.17).

[2] Charles H. Bennett. **Logical Reversibility of Computation.** *IBM Journal of Research and Development* 17(6), 525–532, 1973. The main theorem gives an effective reversible simulation preserving halting; the discussion addresses one-tape reversible machines. [Full text](https://www.cs.princeton.edu/courses/archive/fall06/cos576/papers/bennett73.html) · [DOI](https://doi.org/10.1147/rd.176.0525).

**Status:** The existence decision, positive synthesis procedure, finite-slice promise, regularity implications in both directions, explicit synchronous encoding, adjacency reflection, and supplied controls are resolved.
