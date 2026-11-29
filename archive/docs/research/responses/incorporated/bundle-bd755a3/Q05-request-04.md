# Q05-request-04 — Complete resolution

**Status: resolved. The quotient is thin on every boundary.**

## 1. Classification

Let \(\mathcal Q\) be exactly the category in the request: formula objects with fixed boundary occurrences, Hughes combinatorial proofs as generating arrows, linear identities identified with categorical identities, and every cut-free strict reduct of either ordinary cut direction, with every legal garbage-collection schedule, identified with the corresponding composite.

**Theorem.** For all formulas \(A,B\),
\[
\boxed{
\mathcal Q(A,B)\cong
\begin{cases}
\{*\},& A\models B,\\
\varnothing,& A\not\models B.
\end{cases}}
\]
Every two parallel paths are equal, including paths through different intermediate formulas. The category is isomorphic, by a functor that is the identity on formula objects, to the preorder category of classical entailment.

Thus no distinction between parallel classical proofs survives the stated quotient. Fixed boundary occurrences remain part of the names of the formula objects, but do not distinguish parallel arrows. Formula objects are isomorphic precisely when they are classically equivalent.

Sections 3–7 prove thinness directly from the specified reductions. Section 8 gives the independent semantic description, the map from the earlier single-object quotient, and the consequence for compositional models. The proof uses no assumed tensor functor, no assumed closure of equality under formula substitution, and no assumed closure under taking disjoint copies.

## 2. Conventions and reduction facts

Formulas are written in negation normal form. A leaf means a fixed literal position. Let \(c(A)\) be the number of binary \(\land\) and \(\lor\) nodes of \(A\). Negation exchanges the connectives and dualizes literals, so \(c(\neg A)=c(A)\).

Write \(e_A\) for the linear identity proof and \([f]\) for the arrow denoted by a raw proof. In \(g\circ f\), \(f\) is applied first. The notation \(f;g\) denotes the ordinary marked cut before reduction, not an additional operation on the quotient. Let \(R(f,g)\) be its set of cut-free strict reducts under the allowed rules and schedules.

A proof over \(\neg A\lor B\) has an **input fibre** over \(\neg A\) and an **output fibre** over \(B\). There is no ordinary graph edge between these fibres, because their boundary images are disjunctively related. A colour pair may join the two fibres. An input-only proof has no output vertices; an output-only proof has no input vertices.

For a coupling \(P\), let \(|P|\) be its hub, obtained by exhaustive legal garbage collection. A nonempty hub is a strict combinatorial proof. Hub formation is well defined [2, Definition 5.1 and Lemma 5.2]. In a disjoint union of coloured graphs, the hubs can be computed independently: an ordinary neighbour in another summand cannot provide a skew lift. In particular, a disjoint strict summand cannot be garbage-collected.

Write \(nf\), or \(nP\), for the disjoint union of \(n\) fresh copies of a coloured graph with the same boundary map. This is notation for a concrete graph. It does **not** assume that \([f]=[g]\) implies \([nf]=[ng]\).

The reduction rules used below are Hughes's original rules [2, §6]:

- A projection deletes whole colour pairs meeting a discarded conjunct.
- A compound cut gives three projected copies, followed by the specified fusion edges.
- A literal cut takes its two projections and inserts the opposite projection at each original host vertex in either permitted direction. The opposite-cut vertices take the **host's mate's** boundary image and ordinary neighbourhood; the host pair is deleted.
- Garbage collection may be delayed, partial, or interleaved with reduction.

Two direct consequences will be used. First, a cut on a formula \(C\) with **both cut fibres empty** multiplies the remaining coupling by
\[
M_C=3^{c(C)}.
\tag{2.1}
\]
Each compound step has three identical projections; empty literal steps add nothing. Second, if one side of a cut is empty, every vertex over the other side is garbage: any leaf on the missing side is adjacent to the vertex's boundary image, and every existing cut neighbour also maps adjacent to that leaf. Hence no skew lift exists.

Hughes's soundness and completeness give a strict proof over \(\neg A\lor B\) exactly when \(A\models B\) [1, Theorem 3.1; 2, Theorem 2.4]. His normalization results apply to every ordinary marked composition [2, Lemmas 6.1–6.2 and Theorems 6.3–6.4]. To check their initial-laxness hypothesis explicitly, if either cut fibre is empty, the proof with that empty fibre remains a disjoint strict external proof. If both fibres are nonempty, the non-neighbour observation proved in §6.1 supplies every new cross-cut skew lift, so the marked coupling is strict. Its ordinary graph is a disjoint union of the external fibres and the complete join of the two cut fibres, hence a cograph. A hypothetical induced matching using a new join edge would select exactly one cut vertex from each proof; each proof would then have an odd number of remaining selected vertices to match internally, which is impossible. The original matching conditions handle selections using no new join edge. Thus the marked coupling is a valid lax proof in every case.

Reduction preserves laxness and the final hub is nonempty. Every composable marked cut therefore has a cut-free strict reduct. Consequently every finite path in \(\mathcal Q\) equals a single generating proof; an empty path equals \(e_A\). Thinness can be proved for parallel generating proofs.

There is also an exact contravariant duality
\[
 f:A\to B\quad\longmapsto\quad f^*: \neg B\to\neg A.
\tag{2.2}
\]
It exchanges the two boundary halves, reverses composition, and leaves the coloured graph unchanged up to the indicated boundary permutation. The two insertion directions, the compound rules, garbage collection, and linear identities are preserved. Thus duality descends to this particular quotient without adding any formula-context equation.

## 3. Unit normalization and tripling

### 3.1 Straight proofs must use every fixed leaf

Call an endoproof over \(\neg A\vee A\) straight when every colour pair joins
the input copy and the output copy of the same fixed leaf index of \(A\).
This condition refers to fixed indices, not merely to equality of atom
labels. It therefore makes sense when labels repeat or are dual.

**Lemma 1.** Every strict straight endoproof uses every leaf index of \(A\).
Consequently, a straight coupling with no vertices at a fixed input/output
leaf index has empty hub.

**Proof.** First replace the label at each leaf index \(i\) of \(A\) by a
different positive atom \(x_i\), and replace the corresponding input label
by its dual. The graph conditions and all colour-duality conditions remain
valid. Thus we may assume that \(A\) is a read-once positive formula.

Suppose leaf \(\ell\) is unused. Relabel its input index by \(\neg y\) and
its output index by \(z\), for fresh distinct atoms \(y,z\). Since neither
index has a preimage, no domain label or colour-duality condition changes.
The same graph would therefore be a strict proof of
\[
  \neg A[y/\ell]\ \vee\ A[z/\ell].
\]
Assign the other leaves along the path from \(\ell\) to the root so that
every sibling of a conjunction evaluates to true and every sibling of a
disjunction evaluates to false. For example, assign all leaves of such a
sibling uniformly true or uniformly false, respectively. Then
\(A[t/\ell]\) evaluates to \(t\). Taking \(y=1,z=0\) falsifies the displayed
boundary, contradicting soundness.

If the hub of a straight coupling omitting \(\ell\) were nonempty, that hub
would itself be a strict straight proof omitting \(\ell\), which is
impossible. \(\square\)

The following deletion rule will be used repeatedly. A disjoint summand
whose colours are straight and which omits \(\ell\) can be garbage-collected
completely, even if another disjoint summand is a strict proof. No vertex
of the other summand can supply a skew lift across the disjoint union.

### 3.2 A literal duplicated at one leaf gives a genuine retraction

Fix any leaf \(\ell\) of \(A\). Put
\[
 E=A[\ell\leftarrow(\ell_1\wedge\ell_2)],
\]
where both new leaves have the old literal label but have distinct fixed
indices.

Define \(\delta:A\to E\) from \(e_A\) as follows. Replace the colour pair at
\(\ell\) by two colour pairs. Their input vertices are independent twins
with the old input neighbourhood. Their output vertices map to
\(\ell_1,\ell_2\), have the old output neighbourhood, and are adjacent to
each other. All other vertices, colours, maps, and edges are unchanged.

Define \(\pi_i:E\to A\) by mapping the input vertex of the old \(\ell\)
identity pair to \(\ell_i\); the other input leaf of \(E\) is unused.

These are strict combinatorial proofs. For \(\delta\), the source graph is
the old source cograph with one vertex replaced by two independent twins,
and the target graph replaces one vertex by a two-vertex clique. Both are
cographs. For matching correctness, a selected set of colour pairs using
at most one new pair reduces to the corresponding selected set in \(e_A\).
If it uses both new pairs, their source vertices have identical
neighbourhoods: they are either isolated in the selected graph or have a
common neighbour of degree at least two. Hence the selected graph cannot
be a disjoint union of edges. Skew lifting follows directly from the
copied neighbourhoods and the edge between the two new output vertices.
For \(\pi_i\), its graph is \(e_A\), and the unused other input leaf has
the same adjacency to all old input leaves as the selected one, while
the two new negative leaves are nonadjacent. The old skew lifts therefore
still witness all required lifts.

**Lemma 2.**
\[
 [\pi_i][\delta]=1_A.
\]

**Proof.** We give the proof for \(i=1\). Start with the marked cut
\(e_A;e_A\). Reduce all nonliteral cuts and all literal cuts except
\(\ell\), postponing every garbage-collection step. Let \(P\) be the
resulting coupling with its sole remaining cut \(\ell^+,\ell^-\).

Every colour pair involving this remaining cut has one of the forms
\[
  \text{input }\ell\;-\;\ell^+,
  \qquad
  \ell^-\;-\;\text{output }\ell.
\]
Every other colour pair is straight at a different leaf index. This is
immediate initially and is preserved by all reductions at other indices.

Let \(g=P^-\) be the projection deleting the positive-cut pairs, and let
\(h=P^+\) be the projection deleting the negative-cut pairs. Write
\[
  g_0=g\setminus\{\text{negative-cut pairs}\},
  \qquad
  h_0=h\setminus\{\text{positive-cut pairs}\}.
\]
Both are copies of the induced external coupling obtained from \(P\) by
deleting all \(\ell\)-cut pairs. They are straight, omit \(\ell\), and have
empty hubs by Lemma 1.

Define an expansion \(D(P)\): replace every positive-cut colour pair by
the two-pair pattern used in \(\delta\), with its cut vertices labelled
\(\ell_1^+,\ell_2^+\); relabel every negative-cut vertex as \(\ell_1^-\).
The edge between each pair of new positive-cut vertices is retained.

The initial marked cut \(\delta;\pi_1\) is exactly the expansion of the
initial marked cut \(e_A;e_A\). Expansion commutes with each reduction
performed away from the distinguished leaf:

* A projection at another cut deletes or retains both duplicated pairs
  together, because it cannot distinguish \(\ell_1\) from \(\ell_2\)
  before their own compound cut is split.
* Fusion adds complete cross edges between the appropriate cut fibres;
  duplicating the distinguished fibre before or after adding those edges
  gives the same graph.
* Literal insertion at another index does not change a distinguished
  pair or its boundary labels. Copying and resetting an external
  neighbourhood commute with replacing the distinguished source vertex
  by twins and its positive-cut vertex by the two-vertex clique.

No commutation claim about garbage collection is required, since it has
been postponed. Thus \(\delta;\pi_1\) reaches \(D(P)\), with the compound
cut \(\ell_1\wedge\ell_2\) still unsplit.

Splitting this last compound cut gives three disjoint projections
\[
  g\ \sqcup\ h_1\ \sqcup\ h_2,
\]
where \(h_j\) is \(h\) with its positive cut renamed \(\ell_j^+\).
Fusion adds the \(\ell_1\)-cut edges between \(g\) and \(h_1\).
There is no negative \(\ell_2\) fibre.

Every positive \(\ell_2\) vertex is now isolated in the ordinary graph,
so each of its colour pairs is legally garbage. After deleting all these
pairs, the residual \(h_2\) is a copy of \(h_0\) and can be deleted
completely by Lemma 1.

The final compound split may add more cut edges than were present in \(P\). This does not affect the comparison: both literal projections delete every cut edge, so literal insertion depends only on \(g\) and \(h\).

The remaining \(\ell_1\) cut is on \(g\sqcup h_1\). Its negative projection
is \(g\sqcup h_0\), and its positive projection is \(h_1\sqcup g_0\).
If \(b\) is the number of negative-cut vertices of \(g\), negative-base
insertion gives exactly
\[
  g[h_1]\ \sqcup\ h_0\ \sqcup\ b g_0.
\]
The additional summands are disjoint: resetting the positive-cut vertices
of each inserted \(h_1\) uses only the neighbourhood of the corresponding
host mate in \(g\), and never creates an edge to a copied \(g_0\) or to
the separate \(h_0\). These summands have empty hubs.

Consequently the strict reduct is
\[
  u=\lvert g[h]\rvert.
\]
It is exactly the strict reduct of \(e_A;e_A\) obtained by taking the
negative-base literal step at its final \(\ell\) cut and then its hub.
Thus both \([\pi_1][\delta]\) and \([e_A]^2=1_A\) equal \([u]\).
The case \(i=2\) exchanges the leaf indices. \(\square\)

### 3.3 A unit reduct and three copies of it are both units

**Lemma 3.** For every \(A\), some strict reduct \(u\) of \(e_A;e_A\)
satisfies
\[
 [u]=[3u]=1_A.
\]

**Proof.** Use the coupling \(P\), projections \(g,h\), and unit reduct
\(u=\lvert g[h]\rvert\) from Lemma 2. Let \(a\) be the number of
positive-cut vertices of \(h\), and \(b\) the number of negative-cut
vertices of \(g\). Both are positive. No garbage collection has yet occurred: every compound reduction retains a copy of each untouched distinguished pair, and a literal reduction at another index preserves or copies it. Thus neither distinguished cut fibre can have disappeared.

This time, in the last compound split of \(\delta;\pi_1\), retain \(h_2\)
while reducing the active \(\ell_1\) cut. The negative-base insertion
gives exactly
\[
 g[h_1]\ \sqcup\ h_0\ \sqcup\ b g_0\ \sqcup\ (b+1)h_2.
\]
Take the hub of the first summand to obtain \(u\), and delete the two
types of empty-hub residual. Leave the copies of \(h_2\) untouched.
The resulting state is
\[
 u\ \sqcup\ (b+1)h_2
\]
with its sole cut at \(\ell_2\), whose negative fibre is empty.

There are \(a(b+1)\ge2\) positive \(\ell_2\) vertices, each isolated in
the ordinary graph and therefore a legal individual garbage-deletion
site. Delete all but exactly two of their colour pairs. Now take the
positive-base \(\ell_2\) reduction. Its negative projection has no cut
vertices; it consists of \(u\) and external residuals omitting \(\ell\).
Each of the two insertions adds a disjoint copy of \(u\), and no reset
operation is performed because the opposite cut fibre is empty.
After the two host pairs are removed, every remaining residual omits
\(\ell\). Their hubs are empty. The strict result is exactly \(3u\).

The proofs \(u\) and \(3u\) are reducts of the same composite \(\pi_1\delta=1_A\). \(\square\)

## 4. Retractions through a fresh tautology

Fix a fresh atom \(r\), put \(T=r\vee\neg r\), and let \(\tau\) be its
two-vertex, one-colour closed proof.

For every positive integer \(n\), define
\[
 J_A^n:A\longrightarrow A\wedge T
\]
from \(e_A\sqcup n\tau\) by adding all edges between the output vertices
of \(e_A\) and all vertices of \(n\tau\).
Define
\[
 \Pi_A:A\wedge T\longrightarrow A
\]
as \(e_A\) using only the \(\neg A\) part of its input boundary
\(\neg A\vee\neg T\).

Both are strict proofs. The only extra matching check for \(J_A^n\) is
that selecting any \(\tau\) pair together with any identity pair gives
the selected output vertex of the identity pair at least two neighbours.
Selecting no identity pair leaves the selected \(\tau\) vertices isolated.
The skew lifts at a \(\tau\) vertex use the output identity vertex mapped
to the requested leaf of \(A\); the lifts from \(A\) toward \(T\) use the
appropriate member of an axiom pair.

**Lemma 4.**
\[
 [\Pi_A][J_A^n]=1_A \qquad(n\ge1).
\]

**Proof.** Split the marked cut on \(A\wedge T\). The three projections
give exactly one active marked \(e_A;e_A\) cut and the disjoint coupling
\(n\tau\) over the positive \(T\) part; the negative \(T\) fibre is empty.
Delete the \(n\tau\) pairs, all of which fail skew lifting toward the
empty negative \(T\) fibre. Normalize the active \(A\) cut to the unit
reduct \(u\) supplied by Lemma 3. The remaining empty compound \(T\) cut
has three identical projections, so it gives \(3u\); its two empty
atomic cuts do not copy anything further. Lemma 3 gives \([3u]=1_A\).
\(\square\)

This lemma does not use an assumed tensor functor or any transport of
an equality through a formula context.

## 5. Copy cancellation for fixed unit normal forms

**Lemma 5.** Suppose \(B\) is not a tautology. Fix \(f:A\to B\), any
\[
  f_0\in R(e_A,f),
  \qquad
  w\in R(e_A,f_0).
\]
Then, for every positive integer \(m\),
\[
  [w]=[3m\,w]=[f].
\]
The same raw proof \(w\) works for every \(m\).

**Proof.** Let \(W_T(f_0):A\wedge T\to B\) be \(f_0\) with its input
boundary \(\neg A\) included in the disjoint union
\(\neg A\vee\neg T\). The marked composition \(\Pi_A;f\) has exactly
the graph of the marked composition \(e_A;f\), with this larger unused
input boundary. All reductions and garbage tests are unchanged.
Consequently \(W_T(f_0)\) is a strict reduct of \(\Pi_A;f\), and
\[
 [W_T(f_0)][J_A^n]
 = [f][\Pi_A][J_A^n]
 = [f]
\]
by Lemma 4.

Consider the marked cut \(J_A^n;W_T(f_0)\), and split its outer
\(A\wedge T\) cut. Let \(\rho\) be the input-free projection of \(f_0\):
delete every colour pair having an input vertex. The exact state after
the outer split is one active marked \(e_A;f_0\) cut, two further
disjoint copies of \(\rho\), and \(n\tau\) over the positive \(T\) part.
The two copies of \(\rho\) must not be silently discarded. Each maps
entirely to \(B\), and a nonempty hub would be a strict closed proof of
\(B\). Soundness and the assumption on \(B\) imply that their hubs are
empty. They can therefore be legally deleted without changing the active
cut or the retained axiom pairs.

Now execute the fixed ordinary normalization of \(e_A;f_0\) yielding
\(w\), while retaining every \(\tau\) pair. These pairs are disjoint from
the active graph and have no vertex at an active cut index. A nonliteral
active step triples their number; an atomic insertion with \(t\) base
hosts multiplies their number by \(t+1\). Active garbage collection does
not require deleting them. Thus, at the end, the exact state is
\[
  w\ \sqcup\ nM\tau
\]
with the compound \(T\) cut still present and its negative fibre empty.
Here \(M\ge1\) is an integer determined by the chosen normalization of the
active cut. It is independent of \(n\): changing \(n\) changes no active
host count or active edge.

Split the \(T=r\vee\neg r\) cut. The positive projection retains
\(nM\tau\); the other two projections delete those pairs. All three
projections retain \(w\). The resulting state is exactly
\[
  3w\ \sqcup\ nM\tau
\]
with two atomic cuts, both having empty negative fibres. Every vertex
of every retained \(\tau\) pair is isolated in the ordinary graph.

Choose \(n\) so large that \(nM\ge m-1\), and delete all but \(m-1\)
of the \(\tau\) pairs. Reduce the \(r\) cut in the positive-base
direction. Its negative projection is \(3w\). Each retained positive
\(r\) token therefore inserts a disjoint copy of \(3w\), deletes its
entire axiom pair (including the positive \(\neg r\) token), and performs
no reset because the opposite fibre is empty. The exact strict result is
\[
  3w+(m-1)(3w)=3m\,w.
\]
The remaining atomic cut is empty and disappears without duplication.
This proves \([3m\,w]=[f]\). The two unit equations already give
\([w]=[f_0]=[f]\). \(\square\)

Taking \(m=3^{k-1}\) shows
\[
 [3^k w]=[f]\quad(k\ge1),
\]
and \(k=0\) is the ordinary unit equation.

**Dual lemma.** If \(A\) is satisfiable, fix
\[
 f_0\in R(f,e_B),\qquad w\in R(f_0,e_B).
\]
Then \([3m\,w]=[w]=[f]\) for every \(m\ge1\).
This follows by applying Lemma 5 to the reversed, negated proof
\(\neg B\to\neg A\). The target \(\neg A\) is nontautological exactly
when \(A\) is satisfiable. The ordinary reduction rules include both
insertion directions and commute with this reversal.


## 6. A guarded selector with an exact normal form

We now construct a pair of composable proofs whose reductions select either of two arbitrary parallel proofs. The precise normal form matters: its extra copies will be removed by Lemma 5, without transporting an equality through a graph operation.

### 6.1 A skew-lifting observation

Let \(V\to G(B)\) be a nonempty skew fibration. For every boundary leaf \(b\) of \(B\), some vertex of \(V\) maps to a leaf nonadjacent to \(b\). Otherwise every image would be adjacent to \(b\); choosing any vertex and applying skew lifting toward \(b\) would give an image nonadjacent to \(b\), a contradiction.

The input and output fibres of a strict proof, considered as uncoloured induced graphs, separately satisfy their skew-lifting conditions. If \(A\) is satisfiable, every strict proof \(f:A\to B\) has a nonempty output fibre. An empty output fibre would give a strict proof of \(\neg A\), contradicting soundness.

### 6.2 Construction and correctness

Suppose \(A\) is satisfiable and \(f,g:A\to B\) are strict proofs. Choose a fresh atom \(r\), and set
\[
D=(B\land r)\lor(B\land\neg r).
\]
Construct \(H:A\to D\) from disjoint copies of \(f,g\). Map their input fibres to the same fixed input boundary \(\neg A\). Map the output fibre of \(f\) to the first displayed copy of \(B\), and the output fibre of \(g\) to the second. Add a new colour pair \(\{x,y\}\), with images \(r\) and \(\neg r\). Join \(x\) to every output vertex of \(f\), and \(y\) to every output vertex of \(g\). Add no other edges.

Using \(I_f,O_f,I_g,O_g\) for the input and output induced graphs, the ordinary graph of \(H\) is
\[
I_f\sqcup I_g\sqcup(O_f*\{x\})\sqcup(O_g*\{y\}),
\]
where \(*\) denotes complete graph join. It is a cograph. Existing skew lifts are unchanged; lifts toward the new guard use the guard vertex, and lifts from a guard toward \(B\) use §6.1. The new colour is dual.

For matching correctness, a selected set of colours omitting \(\{x,y\}\) reduces to the original correctness checks for \(f,g\). If the new colour is selected and an induced matching existed, \(x\) would be adjacent to exactly one selected output vertex of \(f\). If \(k\) original \(f\)-colours were selected, the remaining \(2k-1\) selected vertices of \(f\) would all be input vertices and would have to match among themselves. This is impossible because their number is odd. Thus \(H\) is a strict combinatorial proof.

Construct \(K:D\to B\) from two copies of \(e_B\). Their input vertices map to the two \(\neg B\) subformulas of
\[
\neg D=(\neg B\lor\neg r)\land(\neg B\lor r),
\]
and their output vertices both map to the single external \(B\). Join every input vertex of one copy to every input vertex of the other. Both guard input positions are unused.

This graph is a cograph. For matching correctness, a selection using both copies would require exactly one selected input vertex from each, since the two input sets are completely joined. Their output mates would then be isolated, contradicting an induced matching. A selection using only one copy is checked by \(e_B\). Existing skew lifts are unchanged; a lift toward an opposite guard uses any input vertex in the opposite copy, while a lift toward its \(\neg B\) uses §6.1. Thus \(K\) is strict.

### 6.3 Exact reductions

**Lemma 6 (selector).** The same ordinary marked cut \(H;K\) has, for every
\[
u\in R(f,e_B),\qquad v\in R(g,e_B),
\]
strict reducts
\[
3^{c(B)+1}u\quad\text{and}\quad3^{c(B)+1}v.
\tag{6.1}
\]

**Proof.** Split the outer \(D\) cut. Its disjunctive-side projection retains \(H\), and its two conjunctive-side projections retain the respective copies of \(e_B\). The latter projections also retain input-only projections of \(f,g\). These extra graphs are disjoint and have empty hubs: a nonempty hub would prove \(\neg A\), contrary to satisfiability. Delete them.

To select \(f\), split the first \(B\land r\) cut next, including all fusion edges of that compound step. In the resulting fused graph, the three projections contribute the following surviving parts after garbage collection:

| Projection | Surviving part after the indicated legal garbage collection |
| --- | --- |
| Whole negative side | The first copy of \(e_B\) |
| Positive \(B\) side | The copy of \(f\) |
| Positive \(r\) side | Empty |

Here is why the other pairs disappear. In the first two projections, deleting the guard colour removes \(y\). Every output vertex of the unselected \(g\) then fails skew lifting toward that missing positive guard. Its remaining ordinary neighbours map either to its own \(B\) or to the negative side of that cut; all those boundary leaves are adjacent to the guard. Delete the output-touching \(g\)-pairs. Its residual input-only graph has empty hub because \(A\) is satisfiable. The unselected identity's input vertices then have no required positive-cut neighbours, so their colour pairs also delete. In the third projection, the positive \(r\) token is isolated and has no negative counterpart. Deleting its pair starts the same deletion chain. Any additional input-only projection of \(f\) also has empty hub.

After these deletions the exact remaining coupling is one ordinary marked \(f;e_B\) cut, an empty atomic \(r\) cut, and an empty compound cut on the other formula \(B\land\neg r\). Normalize the active \(B\) cut to the chosen \(u\) **before** reducing the empty compound cut. Equation (2.1) then gives precisely
\[
3^{c(B\land\neg r)}u=3^{c(B)+1}u.
\]
The empty atomic cut has no effect. Selecting the second branch first gives the corresponding result for \(g\). \(\square\)

Dualizing gives the form needed below: if \(B\) is not tautological, for any \(f,g:A\to B\) there is a common composite having strict reducts
\[
3^{c(A)+1}u,\qquad3^{c(A)+1}v
\tag{6.2}
\]
for any chosen \(u\in R(e_A,f)\) and \(v\in R(e_A,g)\). This follows by applying Lemma 6 to \(f^*,g^*:\neg B\to\neg A\). Its source is satisfiable exactly when \(B\) is not tautological.

## 7. Global thinness

### 7.1 Nontautological targets

Let \(B\) be nontautological and \(f,g:A\to B\). Choose
\[
f_0\in R(e_A,f),\qquad g_0\in R(e_A,g),
\]
then choose
\[
w_f\in R(e_A,f_0),\qquad w_g\in R(e_A,g_0).
\]
Apply the **dual selector** (6.2) to \(f_0,g_0\). A single composite equates
\[
[3^{c(A)+1}w_f]=[3^{c(A)+1}w_g].
\]
Lemma 5 applies to these exact raw proofs \(w_f,w_g\). With \(m=3^{c(A)}\), it gives
\[
[f]=[w_f]=[3^{c(A)+1}w_f]
=[3^{c(A)+1}w_g]=[w_g]=[g].
\tag{7.1}
\]
This proves thinness for every hom-set with nontautological target. No equality was passed through a disjoint union or a normalization operation: the two constructions were explicitly aligned at the same double left-unit reducts.

### 7.2 Satisfiable sources

Apply §7.1 to the dual proofs \(f^*,g^*:\neg B\to\neg A\). If \(A\) is satisfiable, \(\neg A\) is nontautological. Hence \([f^*]=[g^*]\), and duality gives \([f]=[g]\).

Equivalently, apply the forward selector to single right-unit reducts and use the dual of Lemma 5 on the resulting double right-unit reducts. Both arguments use the same established reduction equations.

### 7.3 Contradictory source and tautological target

Only \(A\) false under every valuation and \(B\) true under every valuation remain.

Choose a strict closed proof of \(\neg A\), and use it as a source-only endoproof
\[
\alpha:A\to A.
\]
Choose a strict closed proof of \(B\), and use it as an output-only endoproof
\[
\beta:B\to B.
\]
Completeness supplies both. Section 7.1 makes \(\mathcal Q(A,A)\) thin, because \(A\) is nontautological. Section 7.2 makes \(\mathcal Q(B,B)\) thin, because \(B\) is satisfiable. Therefore
\[
[\alpha]=1_A,\qquad[\beta]=1_B.
\tag{7.2}
\]

For an arbitrary \(f:A\to B\), normalize \(\alpha;f\). Its positive \(A\)-cut fibre is empty. Every input-touching colour pair of \(f\) is therefore garbage. Delete all of them and then take the hub of the remaining output-only graph, denoted \(\gamma_f\); it may be empty. The source-only \(\alpha\) is a disjoint strict summand and remains. The empty \(A\) cut produces
\[
M_A\alpha\sqcup M_A\gamma_f,
\qquad M_A=3^{c(A)}.
\]
Compose this strict reduct with \(\beta\). Now the negative \(B\)-cut fibre is empty, so all \(\gamma_f\)-pairs are garbage. What remains is \(M_A\alpha\sqcup\beta\). The empty \(B\) cut produces the fixed proof
\[
D_{A,B}=M_AM_B\alpha\sqcup M_B\beta,
\qquad M_B=3^{c(B)}.
\tag{7.3}
\]
It is independent of \(f\). Thus
\[
[f]=[\beta][f][\alpha]=[D_{A,B}].
\]
Every two proofs in the remaining hom-set are equal. This argument uses neither a general copying congruence nor a prior theorem about closed-proof uniqueness.

Together, §§7.1–7.3 prove thinness for all parallel generating proofs. The path normalization in §2 proves the same for arbitrary parallel paths. This completes the theorem's thinness assertion.

## 8. Independent description, contexts, and models

### 8.1 Reachability and equality without quotient derivability

Let \(V\) be the finite set of atom names appearing in \(A,B\). The hom-set can be determined directly by the finite Boolean condition
\[
\forall\nu:V\to\{0,1\},\qquad
\operatorname{eval}_{\nu}(A)\le\operatorname{eval}_{\nu}(B).
\tag{8.1}
\]
If (8.1) holds, the hom-set is a singleton; if it fails, the hom-set is empty. This condition does not refer to a derivation in the quotient.

Indeed, every generating proof is sound, and classical entailment is transitive, so every path \(A\to B\) implies (8.1). Conversely, (8.1) makes \(\neg A\lor B\) a tautology, and Hughes's completeness supplies a generating proof. Section 7 identifies all such proofs and all paths.

Define \(\mathsf{Ent}\) to have the same fixed formula objects, a single arrow \(A\to B\) when (8.1) holds, and no arrow otherwise. Composition is the unique arrow supplied by transitivity. Sending a proof to its entailment arrow gives
\[
\mathcal Q\xrightarrow{\cong}\mathsf{Ent},
\]
an isomorphism that is the identity on objects. The hom-set maps are bijective by the theorem, and their inverses preserve composition because each relevant hom-set is a singleton.

For valid parallel paths the complete invariant is therefore the constant value \(*\). Preservation and reflection are immediate from §7: equal paths have the same invariant, and paths with the same boundary are equal. There is no nonthin case and hence no pair of parallel proofs requiring separation. Reachability is computable by enumerating the \(2^{|V|}\) valuations in (8.1); equality of already-valid parallel paths is always affirmative.

### 8.2 The earlier single-object collapse

Put \(C=p\land q\), with distinct atom names, and let \(M_C\) be the earlier one-object presentation from [3]. Map each of its generating endoproofs to the identically named generating arrow of \(\mathcal Q\). Every defining relation of \(M_C\) is one of the relations imposed in \(\mathcal Q\), so this defines a monoid homomorphism
\[
M_C\longrightarrow\operatorname{End}_{\mathcal Q}(C).
\]
Every endopath at \(C\), including a path through other formulas, equals a strict endoproof of \(C\) by normalization. Thus the map is surjective. The result in [3] makes \(M_C\) the one-element monoid, and the present theorem makes the target the one-element monoid as well; the map is an isomorphism.

The local result alone did not license substitution into arbitrary formula contexts. The global proof supplies the missing equations by actual ordinary composites: the leaf expansion \(A\to E\to A\), the padding retractions \(A\to A\land T\to A\), and the selector \(A\to D\to B\). Every equality used is a unit equation, a defining cut equation, or an ordinary categorical consequence of those equations.

For a path \(A\to X\to B\), soundness gives \(A\models X\models B\). In particular, every intermediate formula on an endopath at \(A\) is classically equivalent to \(A\). This explains why simply transporting the \(p\land q\) calculation through unrelated objects would not have been justified. The constructions above work within the required entailment intervals and already account for all additional equations induced by ordinary contexts.

### 8.3 What a compositional geometric model can distinguish

Suppose a model assigns an object to each boundary formula and a morphism to each combinatorial proof, sends every linear identity to the corresponding identity morphism, and sends every allowed ordinary strict reduct to the composite of its two input proofs. By the defining universal property, this assignment extends to a functor from \(\mathcal Q\).

The theorem forces that functor to assign the same morphism to every parallel proof and every parallel path. Such a model retains no proof distinction at a fixed boundary. It factors through the entailment category \(\mathsf{Ent}\). Classically equivalent formulas are sent to isomorphic objects, because their two entailment arrows compose to identities. The theorem does not identify their formula names as literal object identities.

## 9. Resolution of the requested obligations

| Obligation | Resolution |
| --- | --- |
| Characterize every hom-set | Empty or singleton, exactly as in the theorem and (8.1) |
| Decide global thinness | Thin, by §§3–7 |
| Prove collapse of arbitrary parallel paths | Normalize each path to a generating proof; apply §7 |
| Identify the reachability preorder | Classical entailment, by soundness, completeness, and (8.1) |
| Give a characterization independent of quotient derivability | The finite valuation condition (8.1) and the category \(\mathsf{Ent}\) |
| Relate the single-object result to the full category | The explicit monoid isomorphism in §8.2 |
| Account for contexts through other objects | The actual retractions, selector composites, path normalization, and entailment-interval argument |
| Supply a complete invariant or prove noncomputability if nonthin | The nonthin alternative does not arise; the constant invariant is complete for parallel paths |
| Identify remaining mathematical obligations | None for the stated presentation; all cases and all required bridges are proved above |

The external results used are Hughes's soundness/completeness, hub properties, and original normalization rules. Global thinness is established by the explicit argument in this document; it is not inferred from a theorem whose additional categorical hypotheses have been left unverified.

## References

1. Dominic J. D. Hughes, **Proofs without syntax**, *Annals of Mathematics* 164 (2006), 1065–1076. In particular Theorem 3.1, soundness and completeness. [Primary PDF](https://annals.math.princeton.edu/wp-content/uploads/annals-v164-n3-p09.pdf).
2. Dominic J. D. Hughes, **Towards Hilbert's 24th Problem: Combinatorial Proof Invariants (Preliminary version)**, *Electronic Notes in Theoretical Computer Science* 165 (2006), 37–63. Definitions 2.1–2.3; Theorem 2.4; Definition 5.1 and Lemma 5.2; §6, especially the two insertion directions and the explicit permission to interleave garbage collection arbitrarily. [DOI](https://doi.org/10.1016/j.entcs.2006.05.036). [Author's preprint](http://boole.stanford.edu/~dominic/papers/invar/invar.pdf). The cut rules are on pp. 19–20 of that preprint; these are not journal page numbers.
3. **Q05R2: reduction rules and the local collapse at \(p\land q\)**, the reference supplied with the request, at commit `3d72736fe4987cee59bcb52f849b25099cc0fa0c`. [Fixed-version source](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/3d72736fe4987cee59bcb52f849b25099cc0fa0c/docs/research/responses/incorporated/bundle-4720319/Q05R2.md).

## Appendix: original request

The original request is preserved verbatim below.

````markdown
# Q05-request-04 · Which classical proof distinctions survive the universal cut quotient?

Use all unit-free classical propositional formulas over a countable atom alphabet as objects, with boundary occurrences fixed. Generate a category with arrows the Hughes combinatorial proofs A→B over ¬A∨B modulo boundary-preserving coloured isomorphism. For each formula A impose that its linear identity proof equals the categorical identity. For every composable pair impose gf=h for every cut-free strict reduct h of the ordinary Hughes marked cut, allowing both insertion directions and all legal garbage-collection schedules. Equality is the least categorical congruence with those equations. At p∧q, p and q distinct atoms, these equations already collapse every endoproof. [Reduction rules and local collapse proof](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/3d72736fe4987cee59bcb52f849b25099cc0fa0c/docs/research/responses/incorporated/bundle-4720319/Q05R2.md)

Characterize the hom-sets of this quotient: is it thin on all boundaries? If so, prove collapse for arbitrary parallel paths and identify its reachability preorder. If thinness fails, give a complete invariant for parallel paths, with proofs of preservation and reflection of equality, or prove that no computable complete invariant exists. Exhibit explicit parallel proofs separated by the invariant in any nonthin case. A characterization must be given independently of derivability in the defining quotient. Show how the single-object collapse maps into the full category and account for equalities induced by contexts through other objects. This determines exactly what a compositional geometric model respecting all ordinary reductions can distinguish. A counterexample settles thinness even if the full classification remains partial.

An existing theorem settles the request when its hypotheses and conclusion cover the stated target. Identify outstanding obligations for partial results.
````
