# Q136 resolved: deriving reusable graphical rules from multiset actions

## Result

There is a uniform construction on the two exact fragments defined below. It uses directed incidence drawings with integer marks. From the raw rules it derives repeatable directions, finite carry operations, guarded movement between marker kinds, and residue thresholds. A reader can choose an initial state and targets afterwards. The resulting proof applies to every legal history, and positive readings reconstruct histories in the original rules.

The design decision is settled by a **representation criterion**, rather than a claim of lower cost than an equally preprocessed symbolic reader. For a component with attainable increments \(H\), two count marks may be identified in a deterministic compositional membership drawing exactly when

\[
n\equiv_H n'
\quad\Longleftrightarrow\quad
\forall t\in\mathbb N\;[n+t\in H\iff n'+t\in H].
\tag{1}
\]

For yields \(m,m+1\), this forces exactly \(m(m-1)+1\) distinguishable mark states. It also determines which distinctions can be discarded. The marker graph supplies a second factorization: select the set of mutually accessible marker kinds, then use its count marks. Section 10 proves both claims and their precise scope.

The executable evidence comprises a producer, an independently written checker, a reader, nine example rule lists with certificates and transcripts, and six figures. The implementation and the mathematical proofs are separate: finite tests check the implementation; the proofs establish the unbounded assertions.

## 1. Source semantics, scope, and the chosen medium

Let \(S\) be the finite set of piece kinds. A state is a function \(x:S\to\mathbb N\). Write \(x\ge u\) for coordinatewise comparison. A rule \(r=(u_r,v_r)\) denotes the partial function

\[
f_r(x)=x-u_r+v_r,\qquad \operatorname{dom}(f_r)=\{x:x\ge u_r\}.
\tag{2}
\]

The zero-length history is allowed. Every rule's input and output multiplicities remain part of the source. In particular, a kind retained by a rule still contributes to its enabling condition.

The implemented exact fragments are:

1. **Planar pure production.** There are two piece kinds; every input multiset is empty; and the nonzero production vectors span a two-dimensional cone. Multiplicities, initial states, and history lengths are unbounded. The same mathematical construction works for a simplicial production cone in any rank, but the supplied planar compiler handles rank two.
2. **A nondecreasing resource and zero or one marker.** The compiler finds a candidate resource kind \(a\) by inspecting each possible kind. Every rule preserves the total number of all other kinds. A rule enabled with zero or one marker consumes no \(a\). The zero-yield marker moves divide the marker kinds into sets in which each vertex has a directed path to every other, and no zero-yield edge goes between these sets. Every positive-yield move with one input marker has both marker endpoints in one such set. Rules requiring at least two markers remain recorded with their guards and are disabled in these sectors. Unconditional production of \(a\) is allowed.

The second fragment includes every undirected graph and every finite list of positive local yields in the request, including isolated vertices and components with no yield. It also includes zero-yield shortcuts and positive-yield moving shortcuts derived by composition. Its exact later queries allow arbitrary initial resource counts and arbitrary final marker locations in the same component. An initial state with two or more markers can be placed as a raw multiset, but the implemented exact count charts report inconclusive unless a separately applicable invariant already excludes the target. Section 6 proves the stronger elementary result for arbitrary multiplicities of the single catalyst in that control.

Outside these fragments the producer may emit no exact chart. The reader then reports **inconclusive**, except that identical initial and final states always have the zero-step witness. Failure to compile a chart is never a proof of nonreachability.

### Common elementary marks

The designer chooses the following common medium before receiving a rule list:

- A dot with an exact integer tuple as its label; an opaque species name identifies a tuple coordinate.
- Directed segments with identified endpoints and integer labels.
- Juxtaposition and addition of integer marks, repetition a specified nonnegative number of times, and concatenation of segments at matching endpoints.
- Finite alternatives, and identification only when a proved equality or a stated reading equivalence licenses it.
- Exact integer equality, order, divisibility, and incidence inspection.

A segment's physical length has no numerical meaning. The drawing is finite because a repeated rail is a schema, for example \(b+np+n'q\) for all \(n,n'\ge0\). Integer labels can be written in binary. Replacing a label by that many individual ticks is a different output choice and costs that many ticks.

These primitives do not come with a table saying that a particular named invariant should receive a particular renderer. The compiler derives the directions, repetitions, carries, guards, and identifications by the constructions below. The choices made by the designer are the integer-mark medium, the exact fragments to recognize, the use of additive directions and repeated paths, the class of future readings in (1), and page layout. The rules do not uniquely force colors, page positions, or this choice of primitives.

### Meaning of the visible marks

| Mark | Original meaning |
|---|---|
| A raw state label \(x\) | Exactly \(x(s)\) copies of each kind \(s\) |
| A rule arrow with gate \(u\) | The partial function (2), including every required input copy |
| A production phase \(b\) | A specified nonnegative sum of raw production outputs |
| A rail labelled \(+p\) | Repeat the cited production, or the cited closed source path, once per advance |
| A carry arrow | An equality between two nonnegative sums of raw outputs |
| A marker vertex \(i\) | The state has its unique marker of kind \(c_i\) |
| A zero-yield path | An explicitly liftable sequence of exchanges changing only the marker kind |
| A component heading \(C\) | The set of marker vertices mutually accessible by zero-yield paths |
| A threshold \(W_r\) | The least attainable normalized resource count in residue \(r\) |
| The ray beginning at \(W_r\) | Its witnessed root followed by repetitions of the least normalized yield |
| A hypothetical unit advance | Append one resource copy to a proposed target count; this need not be a legal source rule |

Overlapping phase grids denote the same inventory when their raw vector sums are equal. Different phase records are not automatically different inventories.

## 2. The structural construction: bundle, carry, and identify

The same construction yields the planar grids and the one-dimensional threshold rays.

### Theorem 1: bounded remainders generate a finite grid cover

Let \(p_1,\ldots,p_d\) be linearly independent, freely repeatable source increments. Let the other increments be \(g_1,\ldots,g_j\). Suppose the source-derived arithmetic gives

\[
h_i g_i=\sum_{\ell=1}^d a_{i\ell}p_\ell,
\qquad h_i\ge1,\quad a_{i\ell}\in\mathbb N.
\tag{3}
\]

Define the finite list of bases

\[
B=\left\{\sum_i r_i g_i:0\le r_i<h_i\right\}.
\]

Then the attainable increment monoid is exactly

\[
\langle p_1,\ldots,p_d,g_1,\ldots,g_j\rangle
=\bigcup_{b\in B}\left(b+\sum_{\ell=1}^d\mathbb Np_\ell\right).
\tag{4}
\]

**Proof.** In any nonnegative production sum, divide the multiplicity of \(g_i\) as \(n_i=h_it_i+r_i\), with \(0\le r_i<h_i\). Replace each bundle \(h_i g_i\) by the right side of (3). All resulting coefficients are nonnegative. This proves inclusion in the right side. Conversely each listed base and every period increment is a nonnegative sum of raw production outputs, so every point on a listed grid has a legal production history. ∎

This is a finite **cover**, not a claim of disjoint grids or a unique factorization. The implemented reader scans the bases and uses the first valid one; a positive answer records its actual source production counts.

### The derived carry operation

A phase record stores the digits \(r_i\) and unbounded period coefficients \(n_\ell\). Adding \(g_i\) increments \(r_i\). At \(r_i=h_i\), reset it to zero and add \(a_{i\ell}\) to each period coefficient. Thus a finite carry operation is derived from the equality (3). Adding \(p_\ell\) increases its period coefficient by one. Every such action preserves the raw-vector denotation.

The diagram's higher-level operation therefore follows from addition, repetition, and checked equality of marks. It is not supplied as the answer to a named-certificate recognizer.

### Finding the directions before any query

For two-dimensional pure production, find the two extreme rays of the cone generated by the nonzero outputs. Choose a raw output on each ray, say \(p,q\). The implementation chooses the shortest available raw output on each ray; ties between equal vectors affect only rule references. Every generator has unique rational coordinates

\[
g=\alpha p+\beta q,\qquad \alpha,\beta\ge0.
\]

Clear their denominators to obtain (3). This uses only raw outputs. The primitive integral normals to the two boundary rays also give two derived monotone count measurements. For any initial state \(x_0\), a target is reachable exactly when its displacement \(x-x_0\) belongs to (4). Thus changing the initial state only translates the already built grids.

For one-dimensional positive yields \(D\), choose a repeatable \(b\in D\). For each other \(d\),

\[
\frac{b}{\gcd(b,d)}d=\frac{d}{\gcd(b,d)}b.
\tag{5}
\]

Theorem 1 gives finitely many rays \(z+\mathbb Nb\). Rays with the same residue modulo \(b\) are ordered by their roots; their union is the ray with the least root. This derives the threshold identification. The shortest-path algorithm in Section 8 computes these least roots without materializing the possibly much larger Cartesian base list.

## 3. Required production control: the entire reachable set

Write

\[
A=(2,2),\qquad B=(1,2),\qquad C=(2,3).
\]

The extreme production rays are generated by \(A,B\). Direct calculation gives

\[
2C=A+2B.
\tag{6}
\]

Consequently Theorem 1 produces exactly two translated grids:

\[
M=(\mathbb NA+\mathbb NB)\ \cup\ (C+\mathbb NA+\mathbb NB).
\tag{7}
\]

The two primitive boundary measurements are

\[
d=y-x,\qquad n=2x-y,
\qquad x=d+n,\quad y=2d+n.
\tag{8}
\]

They are derived from the production cone. Their action table is

| Raw production | Change in \(d\) | Change in \(n\) |
|---|---:|---:|
| \(A\) | 0 | 2 |
| \(B\) | 1 | 0 |
| \(C\) | 1 | 1 |

Equation (7) now says

\[
\boxed{(x,y)\text{ is reachable from }0
\iff d,n\ge0\ \text{and}\ (d>0\ \text{or}\ n\equiv0\pmod2).}
\tag{9}
\]

![Two repeated grids and the carry derived from the productions.](figures/production.svg)

### Reader transcript: an infinite negative claim

1. “The initial mark is \((d,n)=(0,0)\), on the even rail of the face \(d=0\).”
2. “Rule \(A\) stays on that face and advances \(n\) by two. Rules \(B,C\) increase \(d\); no rule decreases it. A history ending at \(d=0\) therefore used only \(A\).”
3. “The target \((k,k)\) has \(d=0,n=k\). An odd \(k\) lies between the face's attainable ticks. It is impossible for every odd \(k\), regardless of history length.”
4. “For \(k=2h\), the face rail prescribes \(A^h\), which is a raw source history. For \(k=0\), this history is empty.”

Thus

\[
\boxed{0\longrightarrow^*(k,k)\iff k\text{ is even}.}
\tag{10}
\]

The proof figure also describes every off-diagonal intermediate state. Those states satisfy \(d>0\), and their legal arrows remain in that region. They have not been omitted merely because the first queried family was diagonal.

### Second reading using the same figure

For \((k,k+1)\), equation (8) gives \(d=1,n=k-1\). If \(k=0\), then \(n=-1\), below the monotone cone. If \(k\ge1\), write \(k-1=2h+\epsilon\), with \(\epsilon\in\{0,1\}\). The indicated history is

\[
A^h B^{1-\epsilon}C^\epsilon.
\]

Hence

\[
\boxed{0\longrightarrow^*(k,k+1)\iff k\ge1.}
\tag{11}
\]

The diagonal yes/no answer alone would not provide (11). The second reading uses the retained positive-\(d\) grid and its carry, with no source-solver call or new proof annotation.

More generally, for any mark satisfying (9), write \(n=2h+\epsilon\). When \(d>0\), the history

\[
A^hB^{d-\epsilon}C^\epsilon
\tag{12}
\]

is defined and produces \((d+n,2d+n)\). This proves the positive half of (9).

### The two relaxations really fail

The exact identities

\[
(1,1)=\tfrac12 A=A+B-C
\]

show that the target is both a nonnegative real combination and a signed integer combination. Its failure is the nonnegative integer restriction on the face: only multiples of \(A\) can end there. Neither global relaxation recovers that restriction.

## 4. Added production and the finite-summary obstruction

Add \(D=(1,1)\). In the derived coordinates, its increment is \((0,1)\). It fills the missing odd ticks on the face. The compiler now selects \(D,B\) as periods; they form an integral basis, and \(A=2D\), \(C=D+B\). The exact condition becomes simply

\[
d,n\ge0.
\tag{13}
\]

![The added source production fills the face and reduces the grid cover to one grid.](figures/production_added.svg)

The old face-parity exclusion no longer holds because the new arrow crosses its excluded parity. Conversely, importing the filled-face reading (13) into the original rules would incorrectly accept \((1,1)\).

### Theorem 2: a finite per-piece inventory summary cannot prove the original exclusion

Suppose a finite set \(Q\) has deterministic updates \(T_x,T_y:Q\to Q\) for adding the respective raw pieces. In the canonical construction order, the final mark is

\[
R(x,y)=T_y^yT_x^x(q_0).
\]

Suppose a final-mark reader accepts every reachable inventory and rejects every odd diagonal inventory.

Because \(Q\) is finite, there exist \(N\ge0\) and \(p>0\) such that

\[
T_y^{j+p}=T_y^j\quad\text{as functions on }Q\quad(j\ge N).
\]

To see this directly, follow each vertex of the finite functional graph of \(T_y\) to its eventual cycle; take the maximum entry length and a common multiple of the cycle lengths. Choose an odd \(j\ge\max(N,p)\). Then

\[
R(j,j)=R(j,j+p).
\]

But \((j,j+p)\) has \(d=p>0,n=j-p\ge0\), so it is reachable by (9); \((j,j)\) is not. The final-mark reader cannot give both required answers. ∎

Our construction retains the exact raw counts, or the unbounded signed measurements (8), before applying the face restriction. A finite parity chart on the rule-derived face is legitimate because all histories ending there stay there. Its domain does not include the individual raw pieces \((1,0)\) and \((0,1)\); it is not a global finite per-piece summary. Thus it does not violate Theorem 2.

## 5. An unfamiliar production input and a further claim

Use opaque names \(u7,p2\) and the shuffled production list

\[
(2,3),\quad (3,3),\quad (1,2).
\]

Let \(P=(3,3),Q=(1,2),R=(2,3)\). The same construction, without a target, finds

\[
3R=P+3Q,
\qquad
M=\bigcup_{e=0}^2(eR+\mathbb NP+\mathbb NQ).
\]

In the same derived measurements \(d=y-x,n=2x-y\), the increments are \((0,3),(1,0),(1,1)\). Therefore

\[
\boxed{(x,y)\in M\iff d,n\ge0\text{ and }d\ge n\bmod3.}
\tag{14}
\]

![Three phases and a carry derived from an unfamiliar production list.](figures/production_unfamiliar.svg)

**Reader transcript.** “The source now bundles three \(R\) moves, not two. A diagonal mark needs \(n\equiv0\pmod3\), so exactly the multiples of three occur. For the later family \((k,k+1)\), the mark is \((d,n)=(1,k-1)\). It is reachable precisely when \(k\ge1\) and \(k\equiv1\) or \(2\pmod3\). Thus \((3,4)\) is impossible. The mark \((4,6)\) has \(d=2,n=2\), lies on the phase \(2R\), and has the source history \(R,R\).”

To verify every positive instance of (14), write \(n=3h+e\), \(0\le e<3\). Use \(P^hQ^{d-e}R^e\). Adopting the original input's rule “all positive-\(d\) rows are filled” would wrongly accept \((3,4)\). Adopting its face parity would wrongly accept \((2,2)\) and wrongly reject \((3,3)\). The changed reading is forced by the new bundling relation.

## 6. Enabling information: the catalyst control

Compare

\[
G:\quad0\to2a,\quad c\to c+a
\]

with

\[
F:\quad0\to2a,\quad0\to a.
\]

Both have net increments \(2a,a\). In both, the exact count \(h=\#c\) is invariant. Their restricted actions differ:

| Rule list | Sector \(h=0\) | Sector \(h\ge1\) |
|---|---|---|
| \(G\) | \(+2\) | \(+2,+1\) |
| \(F\) | \(+2,+1\) | \(+2,+1\) |

The retained value of \(h\) checks equality of initial and final catalyst counts; its zero/positive test selects the relevant arrows. Different positive catalyst multiplicities are not identified as raw states.

![Identical net changes with different exact enabling conditions.](figures/guards.svg)

It follows that, for every \(k\ge0\),

\[
0\longrightarrow_G^*ka\iff k\text{ even},
\qquad
0\longrightarrow_F^*ka\quad\text{always},
\tag{15}
\]

and

\[
c\longrightarrow_G^*c+ka,
\qquad
c\longrightarrow_F^*c+ka
\quad\text{for every }k.
\tag{16}
\]

**Reader transcript.** “At the zero-marker heading in \(G\), the \(+1\) arrow has an unsatisfied \(c\)-gate. The remaining arrow changes the count by two, so odd targets violate parity. Now move the initial-condition mark to \(c\). The gate is satisfied and remains satisfied after each \(+1\) move. Repeating that already displayed arrow gives \(c+ka\). The first parity verdict did not determine this second claim.”

The same reasoning covers an initial \(hc+na\): the final catalyst count must be exactly \(h\); the resource increment is in \(2\mathbb N\) when \(G\) has \(h=0\), and in \(\mathbb N\) otherwise. Resource decrements are impossible. This extension uses the same invariant and gate, without compiling another certificate.

### Which guard information is necessary?

If a quotient is to depict a labelled raw rule as a well-defined partial function, it must satisfy

\[
x\sim y\Longrightarrow
\bigl(x\ge u_r\iff y\ge u_r\bigr)
\tag{17}
\]

and, whenever enabled, \(f_r(x)\sim f_r(y)\). Otherwise the alleged arrow is defined at only some states identified by one mark, or its endpoint depends on the chosen state.

For this control, (17) forces the \(c=0\) versus \(c>0\) distinction for the guarded \(+1\) arrow. A compiler receiving only the two net changes receives identical data for \(G,F\), so cannot derive both exact answers in (15). Erasing the guard can be used as an overapproximation, but then the odd-target exclusion in \(G\) is inconclusive and the purported unguarded positive history is not justified.

Later component identifications do not assert that every local yield is immediately enabled at every marker vertex. They introduce an explicitly different operation: a legal zero-yield walk, a production, and a return walk.

## 7. Discovering marker connectivity from expanded rules

For each candidate accumulating kind \(a\), compute the total multiplicity of all other kinds on each side of every rule. A valid candidate preserves that total. Examine the zero-marker and one-marker sectors, retaining all other guards as disabled there.

In the one-marker sector, each enabled rule has the form

\[
c_i\to c_j+d a,\qquad d\ge0,
\]

or is a global rule \(0\to d a\). A zero-yield rule supplies a directed edge \(i\to j\). Compute the mutually accessible vertex sets. For the exact fragment, every zero edge and every positive local edge stays within one such set. A forward and a reverse routing tree certify each set. All marker kinds, including isolated kinds, must be assigned.

This recognition inspects only multiplicities and rule incidence. It does not inspect species names, rule names, input ordering, a supplied graph, a starting marker, or a target. If several accumulating-kind choices work, they give several justified charts. Renaming kinds or permuting rules transports the resulting arithmetic and path proofs; page ordering need not remain identical.

For a mutually accessible set \(C\), let \(D_C\) be the positive yields of its local rules together with any global positive yields, and define

\[
H_C=\left\{\sum_{d\in D_C}\lambda_d d:\lambda_d\in\mathbb N\right\}.
\tag{18}
\]

The empty-yield convention is \(H_C=\{0\}\).

### Theorem 3: exact factorization by accessible marker set

For \(s\in C\),

\[
\operatorname{Reach}(c_s)
=\{c_v+ka:v\in C,\ k\in H_C\}.
\tag{19}
\]

**Forward proof.** Marker total remains one. Every enabled exchange keeps the marker in \(C\), every positive production adds a member of \(D_C\), and a global zero-yield rule changes nothing. A rule requiring two markers is disabled. Induction on the history gives (19)'s forward inclusion.

**Reverse proof.** A global yield can be applied directly. For each local yield \(c_i\to c_j+da\), route the marker from \(s\) to \(i\) along a certified zero path, apply the raw rule, and route from \(j\) back to \(s\). This closed path adds exactly \(d\). Concatenate such paths according to any sum in (18), then route from \(s\) to \(v\). This constructs the source history. Empty concatenations and empty paths handle zero steps. ∎

The off-family states \(c_v+ka\) for \(v\ne s\) are explicit in (19) and in the routing graph. A component loop labelled \(+d\) abbreviates a witnessed path, not an unguarded raw production.

The same built chart also proves

\[
c_s+na\longrightarrow^*c_v+ma
\iff v\in C_s,\quad m\ge n,\quad m-n\in H_{C_s}.
\tag{20}
\]

Thus a new starting marker, a different final marker, or a nonzero initial resource count reuses the original graph, yields, and threshold certificate.

## 8. Threshold rays and their local inductive warrant

If \(D_C\) is empty, draw the single attainable count zero. Otherwise let

\[
g=\gcd D_C,\qquad B=\{d/g:d\in D_C\},\qquad b=\min B.
\]

For each residue \(r\in\{0,\ldots,b-1\}\), define

\[
W_r=\min\{z\in\langle B\rangle:z\equiv r\pmod b\}.
\tag{21}
\]

All residues occur: the residues generated by \(B\) form a subgroup of the finite group \(\mathbb Z/b\mathbb Z\); inverses can be expressed by nonnegative multiples in a finite group; and \(\gcd B=1\). The minima therefore exist.

The rank-one instance of Theorem 1 explains why the picture is a union of rays. Identifying rays with equal residue and keeping the least root gives exactly

\[
\boxed{k\in H_C
\iff g\mid k\text{ and }k/g\ge W_{(k/g)\bmod b}.}
\tag{22}
\]

### Producer and independent finite certificate

The producer constructs the residue graph with vertices \(0,\ldots,b-1\) and, for every \(e\in B\), an edge

\[
r\longrightarrow(r+e)\bmod b
\quad\text{of weight }e.
\]

Shortest paths from zero compute \(W\). The checker does not rerun that search. It checks:

1. The actual raw yields give the stated \(g,b\).
2. \(W_0=0\), \(W_r\ge0\), and \(W_r\equiv r\pmod b\).
3. Each \(r\ne0\) has a predecessor and a cited normalized yield \(e\) satisfying \(W_r=W_p+e\) and \(r\equiv p+e\pmod b\).
4. For every \(r\) and every normalized raw yield \(e\),

\[
W_{(r+e)\bmod b}\le W_r+e.
\tag{23}
\]

Positive predecessor increments strictly decrease weights when followed backwards, so every predecessor chain reaches zero. This proves each \(W_r\) attainable. Starting at zero, (23) proves inductively that every attainable normalized sum \(z\) satisfies \(z\ge W_{z\bmod b}\). Conversely any integer in that residue at least \(W_r\) equals \(W_r+qb\) for \(q\ge0\), and \(b\) is an actual normalized yield. These arguments prove (22) in both directions.

### What the reader checks for an arbitrary source history

The displayed invariant is

\[
I_C=\{c_i+ka:i\in C,\ g\mid k,\ k/g\ge W_{(k/g)\bmod b}\}.
\]

The initial mark \(c_s\) satisfies it because \(W_0=0\). An exchange leaves \(k\) unchanged, and a global zero-yield rule is an identity move. A positive local or global yield changes normalized count \(z\) to \(z+e\). If \(z\ge W_r\), then (23) gives \(z+e\ge W_{r+e}\), with the subscript reduced modulo \(b\). The marker remains in \(C\). Every other raw rule is disabled by its retained gate. Induction therefore proves preservation under every legal succession.

A target fails visibly by having the wrong marker set, the wrong residue modulo \(g\), or a position before its threshold. A positive reading follows the predecessor marks to construct a sum for \(W_r\), then repeats the least yield. The routing trees lift each yield to a source history as in Theorem 3.

## 9. The growing graph control, with unfamiliar names

The delivered source has species in the order

\[
[v9,z,q2,r7,t8,b3,h4].
\]

Its rules are shuffled. The compiler finds \(z\) as the accumulating kind and derives:

- \(C_A=\{r7,q2,v9\}\), with exchanges along \(r7-q2-v9\), yield 4 at \(r7\), and yield 5 at \(v9\).
- \(C_B=\{t8,b3\}\), with exchanges between its two vertices, yield 6 at \(t8\), and yield 10 at \(b3\).
- \(C_0=\{h4\}\), with no yield.

![Source-derived marker connectivity and residue thresholds.](figures/markers.svg)

| Derived set | \(g\) | \(b\) after division by \(g\) | \(W\), in normalized units | Exact attainable increments |
|---|---:|---:|---|---|
| \(C_A\) | 1 | 4 | \((0,5,10,15)\) | \(\langle4,5\rangle\) |
| \(C_B\) | 2 | 3 | \((0,10,5)\) | \(\langle6,10\rangle\) |
| \(C_0\) | — | — | only zero | \(\{0\}\) |

For \(C_B\), the actual roots are \(gW=(0,20,10)\), with step \(gb=6\). Normalized residue 1 has threshold 10, meaning 20 raw pieces; normalized residue 2 has threshold 5, meaning 10 raw pieces.

### Reader transcript A: negative proof and a second infinite claim

“I choose the initial marker \(q2\) after compilation. Its heading points to \(C_A\). The root mark is zero. Every exchange stays within that heading; the two productions satisfy the displayed threshold comparisons. For target count 11, residue 3 has threshold 15, and \(11<15\). Therefore \(q2+11z\) is impossible.

“Using the same four rays, every count at least 12 is attainable: the four successive counts 12,13,14,15 lie on their respective rays, and adding 4 repeats each ray. This proves all later counts, rather than only the four shown. Conversely the positive gaps are exactly \(1,2,3,6,7,11\), by inspecting the finite prefixes before the roots.”

For a concrete positive reading, \(13=4+4+5\). A source history is

\[
q2\to r7\to r7+4z\to r7+8z
\to q2+8z\to v9+8z\to v9+13z\to q2+13z.
\]

Each arrow is one raw exchange or production. Stopping one step earlier proves the further claim \(q2\to^*v9+13z\). Translating the count origin proves \(q2+7z\to^*r7+20z\), followed by the appropriate final zero path. Neither claim follows from the first negative verdict alone.

### Reader transcript B: common divisor and small gaps

“Now I choose \(b3\). The divisor gate rejects every odd target. For count 14, the normalized count is 7, with residue 1 modulo 3. That row starts at 10, so 14 is also impossible. For count 16, the normalized count is 8, residue 2, and the root is 5; it is attainable. The predecessors give \(16=6+10\). All even counts at least 16 are attainable; the positive even gaps are exactly \(2,4,8,14\).”

For \(h4\), the invariant is simply \(k=0\). Every positive target is impossible, and the zero target has the empty history.

### Arbitrary graphs and yields \(m,m+1\)

Theorem 3 did not use a bound on the number of vertices, edges, or yields. For any component with yield set \(\{m,m+1\}\), \(m\ge3\), the thresholds are

\[
W_r=r(m+1),\qquad 0\le r<m.
\]

Writing \(k=qm+r\),

\[
k\in\langle m,m+1\rangle\iff q\ge r.
\tag{24}
\]

Indeed any number of \((m+1)\)-productions giving residue \(r\) is at least \(r\), so \(r(m+1)\) is least; \(r\) such productions attain it. Thus the largest missing count is \(m(m-1)-1\), and every count at least \(m(m-1)\) is attained. The gcd is one, so congruence alone admits all of these small gaps.

The action is visible in the threshold coordinates: adding \(m\) sends \((q,r)\) to \((q+1,r)\). Adding \(m+1\) sends it to \((q+1,r+1)\) when \(r<m-1\), and to \((q+2,0)\) when \(r=m-1\). Both preserve \(q\ge r\) on attainable marks. These are source-derived carry operations.

### One connecting exchange changes arbitrarily many starts

Add the reversible edge \(v9-t8\), meaning both directed exchange rules. Then

\[
H_{A\cup B}=H_A+H_B
=\langle4,5,6,10\rangle=\langle4,5,6\rangle.
\tag{25}
\]

The new thresholds modulo 4 are \((0,5,6,11)\). The gaps are \(1,2,3,7\); every count at least 8 is attained. In particular 11 becomes possible from every start in either former set, by \(11=5+6\), while 7 remains impossible.

![The connecting exchange changes the derived sum of attainable increments.](figures/markers_bridge.svg)

To obtain arbitrarily many changed starts, attach arbitrarily many yield-free marker vertices by exchange paths to the original two sets. Every one inherits the same change in its accessible yields. A shared reference to the newly merged set can redirect all of these readings; the argument does not demand a separate summary rewrite for each starting vertex.

## 10. The representation criterion for all later readings

### Theorem 4: exactly which count identifications are sound

Fix one set \(C\), and let \(H=H_C\). Consider deterministic compositional drawings with a mark \(R(n)\), a total unit-append operation \(T\) satisfying \(R(n+1)=T(R(n))\), and an exact Boolean reading \(B(R(n))=1_H(n)\).

If \(R(n)=R(n')\), applying \(T\) a further \(t\) times and reading the result proves

\[
1_H(n+t)=1_H(n'+t)\quad\text{for every }t\ge0.
\]

Thus mark equality implies (1). Conversely, (1) is an equivalence relation compatible with addition. Its classes support

\[
[n]+[n']=[n+n'],\qquad T([n])=[n+1],\qquad B([n])=1_H(n).
\]

These operations are well-defined. They realize every identification permitted by the whole reading family. The reachable marks of an arbitrary adequate system also have an induced addition \(R(n)\mathbin\oplus R(m)=R(n+m)\): equality of either input is preserved by the required number of deterministic appends, so the result is independent of both chosen representatives. Every such system maps onto the quotient by \(R(n)\mapsto[n]\), preserving this addition, unit append, and the reading. ∎

This is the unary continuation-equivalence principle underlying the Myhill–Nerode construction; the proof above specializes it to the present drawing operations. [R1]

The contexts \(n\mapsto n+t\) build **proposed targets**. They are not restricted to legally producible increments. A raw yield \(d\) acts as \(T^d\) only under its source guard. The threshold proof shows that the accepted marks are preserved by those raw actions. It does not assert preservation by a hypothetical single-unit append.

### Theorem 5: exact number of distinguishable count marks

For nonempty \(D\), write \(H=gS\), where \(g=\gcd D\) and \(S=\langle D/g\rangle\). Define its normalized conductor

\[
c=\max_r W_r-b+1.
\tag{26}
\]

This is the least nonnegative integer after which every normalized count is attainable: the last absent count on residue ray \(r\) is \(W_r-b\), whenever that value is nonnegative. If there are no gaps, \(c=0\).

The quotient has a finite initial chain and an eventual cycle. Their lengths are

\[
\mu=\begin{cases}0&c=0,\\g(c-1)+1&c>0,\end{cases}
\qquad p=g.
\]

Its exact number of states is

\[
\boxed{|Q_H|=\begin{cases}g&c=0,\\gc+1&c>0.\end{cases}}
\tag{27}
\]

For \(D=\varnothing\), there are two states: zero and positive.

**Proof of minimality.** When \(c>0\), let \(F=c-1\). Above \(gF\), membership is exactly divisibility by \(g\). Counts of different residues modulo \(g\) are distinguished by adding enough units to make one a sufficiently large multiple of \(g\). For \(n<n'\) of the same residue with \(n\le gF\), append \(t=gF-n\). Then \(n+t=gF\) is impossible, while \(n'+t>gF\) is a multiple of \(g\) and is attainable. Consequently every count below \(\mu\) has its own class, and the tail has exactly \(g\) classes. The case \(c=0\) is pure divisibility. ∎

The quotient is realized with the common primitives by drawing the finite chain of states \(0,\ldots,\mu-1\), then a \(g\)-cycle, and marking acceptance using (22). A count advances along the chain and then cycles. Equivalently, an arithmetic label stores

\[
\rho(n)=\begin{cases}n&n<\mu,\\
\mu+((n-\mu)\bmod g)&n\ge\mu.
\end{cases}
\tag{28}
\]

For \(H=\{0\}\), use \(\rho(0)=0\) and \(\rho(n)=1\) for \(n>0\). The original integer count can remain a separate label when a source witness must be reconstructed; a membership class alone need not specify the number of repeated productions.

### Unbounded distinguishability on the required coupled family

For \(D=\{m,m+1\}\), equations (24)–(27) give

\[
|Q_H|=m(m-1)+1.
\tag{29}
\]

Let \(c=m(m-1)\). Any two counts \(n<n'\le c\) are distinguished by \(t=c-1-n\), since the first extension is the largest gap and the second lies beyond it. Thus the necessity argument concerns an unbounded number of later-distinguishable cases, including pairs with the same present yes/no answer.

For the concrete components, the exact counts are 13 states for \(\langle4,5\rangle\), 17 for \(\langle6,10\rangle\), and 2 for \(\{0\}\). After the bridge, the merged component needs 9 states.

These are bounds on distinguishable semantic states in the stated compositional class. They are not lower bounds of that many stored bytes or drawn circles. For example, (24) stores \(m\) in \(O(\log m)\) bits and performs division and comparison. The symbolic reader is allowed exactly the same compression.

### A structural factorization forced by later choice of start

Suppose a **single** finite count mark is built before selecting a component and must later answer membership in every \(H_C\). Let \(\mu_C,p_C\) be its individual chain and cycle lengths, using \((1,1)\) for an empty-yield component. The smallest simultaneous unary system has

\[
M+P\text{ states},\qquad M=\max_C\mu_C,
\quad P=\operatorname{lcm}_C p_C.
\tag{30}
\]

The eventual answer vector repeats with period \(P\). If two counts differ modulo \(P\), some component's eventual divisibility reading distinguishes them. If they differ by a multiple of \(P\) and the smaller is below \(M\), extend it to the last exceptional position \(M-1\) of a component attaining \(M\); the larger extension has that component's eventual answer instead. This proves necessity; a chain followed by a \(P\)-cycle proves sufficiency.

In particular, take isolated components with yields \(p_1,\ldots,p_j\), where these are distinct primes. A universal count mark needs \(\prod_i p_i\) states. Selecting the component first permits separate cycles with total \(\sum_i p_i\) states. The displayed component-to-summary relation implements that factorization. The symbolic connected-component baseline can and should use the same relation. Arithmetic-labelled encodings can compress either design.

### A cheaper identification that fails after a rule change

For \(H=2\mathbb N\), every odd count has the same future membership pattern. Add yield 3, giving \(H'=\langle2,3\rangle\). Counts 1 and 3, previously identified, now have different present answers. Thus enlarging the rule list need not merely merge old classes: an old identification may need to be split.

Changing the reading also matters. A component heading can support return reachability because walks lift its yield operations. It cannot, by itself, answer which local rule is immediately enabled. Likewise a membership quotient need not determine the exact count or shortest history length. Those stronger reading families require different equivalence relations.

## 11. Conservative composites and transport

For successive raw rules \(u\to v\) and \(u'\to v'\), put

\[
U=u+(u'-v)^+,
\qquad V=v'+(v-u')^+,
\tag{31}
\]

where positive part is coordinatewise. A state \(x\) enables the two rules in that order exactly when

\[
x\ge u\quad\text{and}\quad x-u+v\ge u',
\]

equivalently \(x\ge U\). The two-step result is \(V+(x-U)\). Thus \(U\to V\) has exactly the enabling condition and result of that composite.

Adding this rule preserves reachability: replace any new-rule use by its two old-rule uses. Every old inductive invariant remains valid, since the new action is a composition of preserving actions. Every previously constructed positive path remains available. The exact attainable monoids, thresholds, continuation quotients, and later verdicts therefore transport.

Examples clarify the retained information:

- Composing \(0\to2a\) with \(c\to c+a\) gives \(c\to c+3a\), not \(0\to3a\). The zero-marker parity proof remains valid.
- Composing exchanges \(c_i\to c_j\) and \(c_j\to c_k\) gives a zero-yield shortcut \(c_i\to c_k\). Its old path witnesses it.
- Composing an exchange and a local yield gives a positive-yield move between two marker vertices already joined by zero paths.
- Composing productions requiring two different marker kinds can require two markers. That composite remains disabled in the one-marker sector and must not be added to its yield list.

The source-only compiler accepts all such two-rule composites of the requested marker graph rules. The tests compare every two-rule composite of a sample graph with the original answers. A more general extension can retain an acyclic macro derivation and expand it before fragment recognition.

Transport of the proof is not byte-for-byte identity of the serialized certificate. The checker requires every new raw rule to be accounted for. New yield references and sorted-yield indices need bookkeeping; a fresh planar compilation can add redundant phase records. The old threshold numbers and semantic quotient remain correct. A renderer may keep the original diagram and add an arrow labelled by the certified two-step path.

### Transport under other changes

| Change | What remains valid |
|---|---|
| Rename piece kinds or permute rules | All equations, guards, paths, and readings after the corresponding index permutation |
| Move vertices, bend arrows, change colors | All readings if incidence, direction, exact labels, and gates are preserved |
| Overlay two phase records with equal raw vector sums | Raw-state equality; no additional history equality is claimed |
| Add a guarded exact composite | All semantic summaries and invariants, with the new rule's expansion recorded |
| Add an exchange bridge | Unaffected components keep their proofs; the merged accessible monoid is the sum in (25) |
| Remove source rules | Every old negative inductive invariant remains sound; exactness and old positive witnesses may fail |
| Ask for immediate enabledness or exact history length | The membership quotient alone is insufficient; retain the information those readings require |

For an added bridge from \(A\) to \(B\), the old count summary for starts in \(A\) remains exact iff \(H_B\subseteq H_A\), equivalently iff every yield from \(B\) passes the old membership test. Otherwise one of those new yields witnesses failure of the old exclusion.

## 12. Independent checker and executable evidence

The checker imports only Python's standard library and does not import the producer. It verifies:

- The exact supplied source, including empty versus nonempty guards.
- Every planar bundling identity, its least clearing multiplier, and the complete Cartesian list of bases.
- Every marker invariant, the full marker partition, all raw-rule classifications, and both routing trees.
- Every raw yield reference, the exact gcd and modulus, every threshold predecessor, and all inequalities (23).
- Expanded positive source histories by applying (2) step by step.
- Expanded histories of the displayed composites. The independent `compose` helper computes the required input and output in (31), and the renderer compares the displayed macro rules with those values. `check_certificate` verifies a chart for an enlarged raw source; by itself it does not assert that an arbitrary added rule is a conservative extension.

Its source-binding option compares the separately supplied raw source with the source embedded in the certificate. A certificate for an entirely substituted rule list is rejected even if internally consistent.

Run from the delivered `Q136` directory with Python 3.10 or newer:

```sh
python3 -m unittest discover -p '*tests.py' -v
python3 generate_examples.py
python3 checker.py examples/production.certificate.json --source examples/production.source.json
python3 reader.py examples/production.certificate.json '[0,0]' '[17,17]'
python3 reader.py examples/production.certificate.json '[0,0]' '[17,18]' --expand
python3 checker.py examples/markers.certificate.json --source examples/markers.source.json
python3 reader.py examples/markers.certificate.json '[0,0,1,0,0,0,0]' '[0,11,1,0,0,0,0]'
python3 reader.py examples/markers.certificate.json '[0,0,1,0,0,0,0]' '[0,13,1,0,0,0,0]' --expand
```

The tests include false thresholds with valid attainment witnesses, missing generators and grid bases, missing return paths, wrong guards, false component splits, dormant composite rules, species renaming, rule permutation, both controls, the bridge change, and exact raw-state comparisons for generated production systems and graphs. Every positive end-to-end answer is expanded and checked against the raw source rules. Bounded enumeration is used only as an implementation oracle on nondecreasing examples; it is not used as the proof of any infinite claim.

The delivered verification receipt records **39 passing tests, nine source-bound certificates, 67 reproduced readings, 45 expanded positive histories, and six SVG/PNG figure pairs**. Run `python3 verify.py` to reproduce `verification.json` and `test-results.txt`.

The mathematical certificate kernel is specified and proved in this document. It is not a claim of a separate proof-assistant formalization of Python or of these theorems.

## 13. Charged comparison on the same rules and later tasks

Let \(L\) denote the explicit source size, including multiplicity bit lengths. For a selected marker chart let \(V,E,K\) denote its marker vertices, directed zero-yield edges, and positive-yield rules. Index the count summaries by \(J\): one index for **every marker component and one additional index for the zero-marker sector**. The latter uses only global yields and can be much larger than any marker-component summary. For each nonempty yield list use \(b_J=\min(D_J/g_J)\), \(k_J=|D_J|\), and \(D'_J=\max(D_J/g_J)\). Empty-yield summaries need constant data.

The counts below are integer-operation counts; bit costs for the actual operands are additional. A shortest threshold path has no repeated residue, since a repeated residue would enclose a positive-weight cycle. Therefore

\[
W_r\le(b_J-1)D'_J.
\]

Threshold labels need \(O(\log(2+b_J)+\log(2+D'_J))\) bits. None of the pseudopolynomial quantities below is described as polynomial in binary input length. The following table charges one selected chart. The delivered producer retains every valid candidate chart, so construction, retention, and checking all sum over the emitted charts. For example, an \(N\)-species source with no rules gives \(N\) counter charts, each with \(N-1\) isolated marker records: \(\Theta(N^2)\) retained vertex records in this implementation.

| Stage | Marker construction and ideal indexed reader | Planar production construction |
|---|---|---|
| Recognize from unnamed raw rules | Try all candidate accumulating kinds; the supplied implementation scans the source for each. After reading and classifying the explicit vectors for a selected role, graph analysis is \(O(V+E+K)\). | Find two extreme rays and compute clearing identities; linear scans and exact two-by-two arithmetic suffice. |
| Build arithmetic evidence | After collecting and deduplicating the raw yield references, a conservative bound is \(O(\sum_J[k_J\log(2+k_J)+b_Jk_J\log(2+b_Jk_J)])\) for sorting and the supplied heap search. Global yields are included in every applicable summary, including the zero-marker sector. | If \(B_*=\prod_i h_i\), materializing all bases costs \(O(B_*j)\) vector operations for \(j\) nonperiod generators. |
| Retain structure | Raw graph/rules, marker-to-summary references, two routing trees per component, yield lists, and \(O(\sum_J b_J)\) threshold/predecessor records, plus constant records for empty lists. | Raw generators, clearing identities, and \(B_*\) base records with their digits. Factorized alternatives are possible but must be charged differently. |
| Independently inspect evidence | Check all raw rules and trees, then \(O(\sum_J b_Jk_J)\) local inequalities and predecessors, with empty lists checked directly. | Check all identities and all \(B_*\) bases. |
| Find the appropriate evidence after choosing a start | One marker-to-component lookup in an indexed drawing; then its already shared threshold list. | The already built period and base list; translate by the chosen initial state. |
| Read a numerical negative target | Divisibility, division/remainder, and one threshold comparison after loading the correct indexed summary. | Inspect up to \(B_*\) bases for nonnegative integral period coordinates. |
| Produce a positive witness | At most \(b_J-1\) predecessor edges plus a repeated least yield. If \(s\le\min(k_J,b_J)\) distinct yields are used, the two-tree construction writes \(O(s(V_C+1)+V_C)\) raw-rule references in compressed path blocks, plus \(s\) binary repeat counts. Use \(V_C=0\) for the zero-marker sector. | Return one base's raw production counts and its period counts. |
| Output | Compressed repetitions retain binary multiplicities. Expanding a source history costs at least its emitted length. Drawing individual ticks costs their number. | The same distinction between compressed repetition and explicit output applies. |

A family proof such as (10), (11), or (24) has a finite algebraic transcript applying to all parameter values. It is not charged as infinitely many numeric queries. Other parameterized families can be placed by substituting their expressions into the exact predicates; a family claim still needs the stated algebraic or logical verification of those predicates over its parameter domain.

### Delivered implementation versus the ideal indexed reader

The supplied programs favor a short auditable implementation. Each CLI reader invocation rechecks the certificate. `checker.member` validates the threshold-list shape on each call, costing \(O(b_J)\), and the reader scans component lists and rebuilds routing dictionaries. Positive reconstruction also collects the applicable raw yield references and sorts the distinct yields before following predecessors. The producer tries every species as a candidate counter. These costs belong to the delivered command, even though an already checked indexed drawing can use the smaller per-reading cost in the table. The code does not claim a measured constant-time query bound. Loading a full dense state vector also costs its length. The symbolic baseline may make exactly the same indexing and validation choices.

### Place/transition token drawing

On the same raw rules, a place/transition drawing displays a place for each kind, a transition for each rule, and input/output arcs with the raw multiplicities. It retains the catalyst guard: \(c\to c+a\) has both an input and an output arc at \(c\). The graph model here is therefore compatible with its exact source-step semantics.

Following finitely many token firings provides positive histories. It does not itself give the infinite negative assertions. With the allowed preprocessing, the token-drawing reader may attach the very same face measurements, carry relations, guard strata, routing trees, and threshold invariants. Once those are attached, its proof and later readings have the same mathematical content and can have the same costs. There is no claimed lower bound separating this enriched token drawing from the proposed figure.

### Symbolic reader with the same preprocessing

The direct baseline computes connected components, collects their yield lists, computes (22), and stores one summary referenced by every start in the component. It exactly matches Theorem 3 and the cost table. For the first control, the symbolic condition

\[
d,n\ge0\ \wedge\ (d>0\vee n\equiv0\pmod2)
\]

matches the two-grid figure. It may equally use a face certificate, lattice calculation, place invariant, siphon, trap, or a combination of inductive invariants to obtain that condition. For each fixed component it may use the quotient (1), including the compressed arithmetic encoding (28).

Thus all claimed savings from shared component summaries, all thresholds, and every permitted quotient are also credited to the symbolic reader. The result established here is the exact criterion on sound identifications and the source-derived graphical operations, not a speed or cognition advantage.

### Exact reachability solvers and target-specific separators

For a solver-based alternative, charge its preprocessing \(P\), retained summary \(S\), target-dependent search or proof generation \(T\), certificate checking \(C\), later readings \(R\), and output \(O\) separately. If one solver-produced invariant proves an entire family or can be reused for another start, charge it once and credit those later readings. If it only proves a particular target outside a particular invariant, it does not automatically supply another target's separator.

On the present fragments, a solver can produce the same semilinear conditions and share them exactly as above. A target-specific Presburger separator can be the invariant \(I_C\), or the condition (9), and is then reusable for every target it excludes. No unproved complexity bound for such solvers is used. No lower bound for an unrelated reachability problem, and no assumption that a symbolic reader must rescan unprocessed source rules, enters the representation criterion.

## 14. Requirement closure

| Requirement in Q136 | Resolution |
|---|---|
| Build before initial state or target | `producer.build(source)` accepts only the raw rule list; examples store later queries separately. |
| One common device and derived higher operation | Integer incidence marks; Theorem 1 derives carries and repeated grids; its rank-one specialization derives threshold-ray identification. |
| Infinite negative proof with source-step preservation | Equations (9), (17), and (23), with induction over arbitrary histories. |
| Include states outside a queried family | Full planar cover (7) and full marker reachable set (19), with routing paths. |
| Positive controls reconstruct histories | Equations (12), (14), (19), and the executable history checker. |
| Reuse for a second source claim | Shifted diagonal family, changed initial catalyst state, every-large-count claim, changed final marker, and nonzero initial resource count. |
| Both mandatory controls and adding \((1,1)\) | Sections 3, 4, and 6. |
| Finite per-piece summary obstruction | Theorem 2. |
| Arbitrary graph and renamed expanded rules | Recognition in Section 7, Theorem 3, and permutation tests. |
| \(m,m+1\), gcd greater than one, and no yields | Sections 8–10 and the actual three-component figure. |
| One edge changes arbitrarily many starts | Equation (25), with arbitrarily many attached yield-free marker vertices. |
| Exact conservative composite and transport | Equation (31), per-rule guard proof, and exhaustive pair-composite tests on a sample source. |
| Actual unfamiliar figures and reader transcripts | Sections 5 and 9; six generated SVGs with PNG previews. |
| Independent checker | Section 12, including separate-source binding and malicious-certificate tests. |
| Fair token and symbolic comparisons | Section 13, including the direct component/sum baseline and reusable solver evidence. |
| Whole-family design criterion with unbounded necessity | Theorems 4–5, equation (29), and the component-selection factorization (30). |
| Explicit limits and all costs | Exact fragment definitions and Section 13; no claim of graphical superiority or bit-space lower bounds. |

## References and reproducibility

All new claims used to resolve the controls are proved above and exercised by the delivered code. The following references identify standard background or the supplied project's design context; the certificate does not require trusting a remote solver.

- **[R1]** Jean Gallier, *Introduction to the Theory of Computation*, section 5.9, “Finding minimal DFA's.” [Author-hosted text](https://www.cis.upenn.edu/~jean/tcbook.pdf). The continuation quotient in Theorem 4 is its unary specialization.
- **[R2]** The project's [visual-proof design discussion](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8c1c79650f6570d71d304a1dcca1d9e17b668236/docs/domain-problems/visual-proofs.md), at the exact revision supplied by the request.
- **[R3]** The project's [quadratic spatial warrants](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8c1c79650f6570d71d304a1dcca1d9e17b668236/tools/engines/quadratic_spatial_warrants/README.md) and [conservation workspace](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8c1c79650f6570d71d304a1dcca1d9e17b668236/tools/engines/conservation_workspace/README.md). Those sources distinguish designer-supplied primitives from source-derived placements and operations; the present construction records that distinction explicitly.

The source files, certificates, transcripts, and figures are regenerated by `generate_examples.py` and `render.py`. The renderer lays out these six examples; its fixed page positions and production-layout specialization are not a general graph auto-layout claim. The compiler and checker implement the full stated exact fragments, and the drawing construction is defined independently of page layout. `checker.py` accepts the certificate independently of `producer.py`. `tests.py` compares readers with raw rule execution; `checker_tests.py` constructs and corrupts certificates independently of the producer.
