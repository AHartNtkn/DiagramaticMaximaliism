# Q43-request-01 — the optimal uniform boxicity is uncomputable

## Status

**The requested algorithm is impossible even on specifications with a supplied finite upper bound.** The proof constructs a finite forbidden-induced list and a threshold from a Wang tile set. Every resulting class has bounded boxicity. Its optimum exceeds the threshold exactly when the tiles admit a periodic tiling. This establishes the optimization obstruction. The stand-alone decision about existence of some finite bound on arbitrary inputs is a separate question.

On the constructed inputs, a designer can draw every permitted graph using a computable budget of axes. An algorithm that also certified the smallest sufficient budget would decide periodic tiling. [General proof, Theorem 7](#theorem-7-q43-request-01) · [Instance construction](#1-rational-layouts-and-the-group-interpretation) · [Original request](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8e5f0ea2110f717775bc90bccc4be8fe3730cfd6/docs/research/open/Q43-request-01.md).

All graphs below are finite, simple, and undirected. Write $H\le_{\mathrm{ind}}G$ when $H$ is isomorphic to an induced subgraph of $G$, and put

$$
\mathcal C_{\mathcal F}
=\{G:\text{there is no }H\in\mathcal F
                 \text{ with }H\le_{\mathrm{ind}}G\}.
$$

Let $b(G)$ denote boxicity with the question's convention $b(G)\ge1$, including $b(K_0)=1$. Define the requested uniform value by

$$
D(\mathcal F)=\sup\bigl(\{1\}\cup\{b(G):G\in\mathcal C_{\mathcal F}\}\bigr).
$$

Thus $D(\mathcal F)=1$ when the class is empty, and $D(\mathcal F)=\infty$ when its boxicity is unbounded.

## 1. Rational layouts and the group interpretation

### Proposition 1: finite endpoint search is exact

For an $n$-vertex graph with $n\ge1$, if a $d$-axis interval assignment exists over the reals, one exists with all endpoints in $\{1,\ldots,2n\}$.

**Proof.** On each axis separately, list the distinct endpoint values in increasing order and replace them by their ranks. Equal values receive equal ranks. This preserves every weak and strict comparison between endpoints, including

$$
[a,b]\cap[c,e]\ne\varnothing
\quad\Longleftrightarrow\quad
a\le e\ \text{and}\ c\le b.
$$

It also preserves nonemptiness $a\le b$. There are at most $2n$ distinct endpoints on an axis. ∎

Consequently, for fixed $G,d$, enumerate every assignment

$$
(\ell_{v,i},r_{v,i})\in\{1,\ldots,2n\}^2,
\qquad \ell_{v,i}\le r_{v,i},
$$

and accept exactly those satisfying, for every distinct $u,v$,

$$
uv\in E(G)
\quad\Longleftrightarrow\quad
\forall i\in\{1,\ldots,d\}\;
\max(\ell_{u,i},\ell_{v,i})
\le\min(r_{u,i},r_{v,i}).
$$

This is a finite decision procedure and returns integer endpoints on acceptance. For $G=K_0$, the empty assignment works.

Every finite graph has a layout. If it is complete, use one identical interval for all vertices. Otherwise, for each nonedge $uv$, introduce an axis assigning $[0,0]$ to $u$, $[2,2]$ to $v$, and $[0,2]$ to every other vertex. That axis separates exactly the designated pair. This also gives a finite upper limit when computing $b(G)$ exactly.

Once any valid uniform $d$ has been supplied, the finite search above constructs the requested layout for every permitted graph. Theorem 7 concerns inferring the least such guarantee from the finite specification.

For the group interpretation, consider a finite nonempty family of intervals on one axis. Pairwise intersection implies

$$
\max_v\ell_v\le\min_v r_v:
$$

an interval attaining the greatest left endpoint intersects each other interval, so that left endpoint is no greater than every right endpoint. Apply this argument on each axis and choose one point in each resulting common interval. Therefore pairwise intersection of the axis-parallel boxes is equivalent to a common point for the whole family. A pairwise-compatible but jointly-forbidden triple cannot be expressed by these primitives.

## 2. What exhaustive search does and does not decide

Define

$$
U(\mathcal F,d)
\quad\Longleftrightarrow\quad
\forall G\in\mathcal C_{\mathcal F},\ b(G)\le d.
$$

Membership in $\mathcal C_{\mathcal F}$ and the inequality $b(G)\le d$ are decidable for a given finite graph. Enumerating finite graphs therefore gives a terminating search for a counterexample whenever $U(\mathcal F,d)$ is false.

It does not supply a stopping rule when $U(\mathcal F,d)$ is true.

More precisely, the directly established computability bounds are:

| Question | Established upper bound |
| --- | --- |
| Is there a permitted graph with $b(G)>d$? | Recursively enumerable |
| Does $U(\mathcal F,d)$ hold? | $\Pi^0_1$ |
| Is $D(\mathcal F)<\infty$? | $\Sigma^0_2$ |
| Is $D(\mathcal F)=\infty$? | $\Pi^0_2$ |

The last two statements follow from

$$
D(\mathcal F)<\infty
\iff\exists d\ge1\ \forall G\;
\bigl(G\notin\mathcal C_{\mathcal F}\ \lor\ b(G)\le d\bigr)
$$

and its negation. These are upper bounds, not hardness or undecidability results.

Under the promise of boundedness, the computable sequence

$$
d_n=\max\bigl(\{1\}\cup
\{b(G):G\in\mathcal C_{\mathcal F},\ |V(G)|\le n\}\bigr)
$$

eventually equals $D(\mathcal F)$. A finite supremum of integer values is attained unless the class is empty, which the added value $1$ handles. But observing that $d_n$ has stopped increasing for some number of steps does not certify that it will never increase again.

Conversely, if unboundedness has been proved independently, witnesses are computable: on input $k$, enumerate permitted finite graphs until finding one with $b(G)>k$. The unboundedness theorem supplies termination.

Thus both output constructions are available after the relevant guarantee. The general boundedness decision is separate from the impossibility result in §9.

## 3. Two tests that prove unboundedness

Write

$$
R_n=\overline{nK_2}\quad(n\ge1),\qquad R_0=K_0.
$$

### Proposition 2: the Roberts test

If no $H\in\mathcal F$ satisfies $\Delta(\overline H)\le1$, then $D(\mathcal F)=\infty$.

**Proof.** The induced subgraphs of the graphs $R_n$ are precisely the graphs whose complements have maximum degree at most one. Therefore every $R_n$ is permitted.

Also $b(R_n)=n$. The nonedge construction proves the upper bound. For the lower bound, suppose one axis separates a missing pair $u,v$. Every other interval on that axis meets both intervals, because all cross pairs are edges. It therefore spans the gap between them. Any two such intervals intersect, so this axis cannot separate another missing pair. The $n$ missing pairs require $n$ axes. ∎

The equality for $R_n$ is also recorded in Trotter's work and in Lemma 4 of Alecu–Lozin–de Werra.[1,2]

An explicit witness for a requested threshold $k$ is $R_{k+1}$.

### Proposition 3: the forest test

If $\mathcal F$ has no forest as a member, then $D(\mathcal F)=\infty$.

**Proof.** If $\mathcal F$ is empty, Proposition 2 applies. Otherwise put

$$
g=\max\bigl(\{3\}\cup\{|V(H)|:H\in\mathcal F\}\bigr).
$$

Every forbidden graph has an ordinary cycle of length at most $g$. Every graph of girth greater than $g$ consequently avoids every forbidden graph, even as a non-induced subgraph.

Graphs with simultaneously arbitrarily large girth and boxicity exist; Esperet explicitly states this in §5.[3] Appendix A supplies an independent counting proof and a finite exhaustive witness construction. ∎

These tests are decidable from the finite list. Their converses, even taken together, are false; see §6.

## 4. Complete answer for a single forbidden graph

### Theorem 4

For a single forbidden graph $H$,

$$
\boxed{D(\{H\})<\infty
\quad\Longleftrightarrow\quad
H\le_{\mathrm{ind}}P_3.}
$$

In every bounded case the least positive uniform dimension is $1$.

**Proof.** Handle $H=K_0$ separately: the permitted class is empty.

For nonempty $H$, boundedness requires both that $H$ is a forest and that $\Delta(\overline H)\le1$, by Propositions 2 and 3. If $h=|V(H)|\ge4$, the latter inequality gives

$$
\deg_H(v)=h-1-\deg_{\overline H}(v)\ge h-2\ge2
$$

for every vertex. This is impossible in a nonempty forest. For $h\le3$, the possibilities satisfying both conditions are exactly

$$
K_1,\quad K_2,\quad 2K_1,\quad P_3.
$$

These are exactly the nonempty induced subgraphs of $P_3$.

Conversely, if $H\le_{\mathrm{ind}}P_3$, every $H$-free graph is $P_3$-free. In a $P_3$-free graph, any two vertices joined by a path are adjacent: otherwise a shortest path between a nonadjacent pair has an induced $P_3$ among its first three vertices. Hence every connected component is a clique.

Assign the same interval $[3j,3j+1]$ to all vertices in the $j$-th connected component. This realizes every permitted graph on one axis. ∎

This theorem is a deduction from the proved tests, rather than a claim that a located publication states this exact dichotomy.

For an unbounded single-forbidden case, Proposition 2 applies if $\Delta(\overline H)>1$. In the remaining unbounded cases $H$ has a cycle, and Proposition 3 applies. Thus this special case includes an effective witness procedure for every $k$.

## 5. Complete answer for specifications forcing cographs

A cograph is a graph generated from $K_1$ by disjoint union and complete join, together with the empty graph. Equivalently, it has no induced $P_4$.[2]

It is decidable whether the input forces this restriction:

$$
\mathcal C_{\mathcal F}\subseteq\operatorname{Forb}_{\mathrm{ind}}(P_4)
\quad\Longleftrightarrow\quad
\exists H\in\mathcal F\;(H\le_{\mathrm{ind}}P_4).
$$

For the forward direction, $P_4$ itself must be excluded by some member of $\mathcal F$. The reverse direction follows by transitivity of induced-subgraph embeddings.

### Lemma 5: exact boxicity of a cograph

For this lemma only, let $b_0(G)=0$ for complete graphs, including $K_0$, and let $b_0(G)=b(G)$ otherwise. Define

$$
q(G)=\max\{r:R_r\le_{\mathrm{ind}}G\}.
$$

Then every cograph satisfies

$$
\boxed{b_0(G)=q(G).}
$$

**Proof.** Both quantities vanish on a single vertex. They satisfy the same recurrences.

For complete join,

$$
b_0(G\vee H)=b_0(G)+b_0(H).
$$

To prove the upper bound, concatenate layouts for the two graphs, assigning to every vertex of the other graph an interval enclosing all intervals on each coordinate. This preserves all required cross edges.

For the lower bound, say an axis is used by $G$ if it separates some nonedge with both endpoints in $V(G)$. It cannot also be used by $H$: after separating two intervals of $G$, every interval of $H$ must meet both and therefore span their gap. All intervals of $H$ then intersect each other. The axes used by $G$ alone realize $G$, because every nonedge of $G$ is separated on one of them; the same applies to $H$. Their required counts add. Join additivity is also Lemma 3 of Trotter.[1]

Likewise

$$
q(G\vee H)=q(G)+q(H),
$$

because complementation turns the join into a disjoint union, and an induced matching in that disjoint union splits into an induced matching in each of its two vertex sets.

For disjoint union of two nonempty graphs,

$$
b_0(G\sqcup H)
=\max\{1,b_0(G),b_0(H)\}.
$$

Induced-subgraph monotonicity and a cross nonedge prove the lower bound. For the upper bound, pad the two layouts to that dimension, rescale their intervals into bounded ranges, and translate the first-coordinate ranges so that they are disjoint.

The same formula holds for $q$. A copy of $R_r$ with $r\ge2$ is connected and must use vertices from only one side of a disjoint union. A copy of $R_1=2K_1$ may select one vertex from each side.

Induction over the disjoint-union and join construction proves the lemma. ∎

### Theorem 6: the exact uniform value

Suppose the input forces cographs. If $K_0\in\mathcal F$, return $D(\mathcal F)=1$.

Otherwise call $H\in\mathcal F$ eligible when $\Delta(\overline H)\le1$. For an eligible graph write

$$
\overline H=mK_2\sqcup sK_1,\qquad
t(H)=m+s=|V(H)|-|E(\overline H)|.
$$

Then:

* If there is no eligible forbidden graph, $D(\mathcal F)=\infty$.
* Otherwise, with $t=\min_{H\text{ eligible}}t(H)$,

$$
\boxed{D(\mathcal F)=\max\{1,t-1\}.}
$$

**Proof.** An eligible graph $H$ embeds inducedly into $R_r$ exactly when

$$
r\ge t(H).
$$

In the complements, every matching edge of $\overline H$ needs both endpoints of one of the $r$ matching edges. Each isolated vertex needs a separate remaining matching edge from which only one endpoint is selected. These requirements are necessary and sufficient.

It follows that $R_t$ is forbidden by the specification, whereas $R_{t-1}$ is permitted. The absence of $R_t$, combined with Lemma 5, bounds $b_0$ by $t-1$ on every permitted cograph. The permitted graph $R_{t-1}$ attains that bound. Conversion to the required positive-dimension convention gives the formula.

If there is no eligible member, Proposition 2 supplies all Roberts witnesses. ∎

For example, forbidding $P_4$ and $R_t$, with $t\ge2$, gives the exact budget $t-1$. Alecu–Lozin–de Werra prove the boundedness characterization for hereditary subclasses of cographs in their Theorem 6; the exact value above follows from the recurrences proved here.[2]

### Layout procedure

Either use the endpoint search of §1 with the computed $D(\mathcal F)$, or construct a cograph layout recursively:

1. A complete graph needs no axes under $b_0$.
2. At a join, concatenate the coordinates and use enclosing intervals for vertices from the other side.
3. At a disjoint union, pad to the maximum of the child dimensions and $1$, and separate the first-coordinate ranges.
4. At the end, use one identical interval for all vertices if the dimension is zero; otherwise pad with identical intervals until the uniform budget is reached.

All choices can use rational rescaling and translation. The graph or its complement is disconnected at each nontrivial recursive step; connected components in the complement specify the join factors. This follows from the cograph decomposition and gives an effective recursion.[2]

## 6. Why the two general tests are insufficient

Take the finite forbidden list

$$
\mathcal F=\{2K_2,C_4,C_5\}.
$$

It includes a forest, and $C_4=R_2$ has complement of maximum degree one. Nevertheless its permitted graphs have unbounded boxicity.

Define $S_n$ on two disjoint vertex sets

$$
A=\{a_1,\ldots,a_n\},\qquad B=\{b_1,\ldots,b_n\}
$$

by making $A$ a clique, $B$ independent, and setting

$$
a_i b_j\in E(S_n)\quad\Longleftrightarrow\quad i\ne j.
$$

Every induced subgraph inherits a partition into a clique and an independent set. None of $2K_2,C_4,C_5$ admits such a partition. Hence $S_n$ is permitted.

In fact

$$
\boxed{b(S_n)=\lceil n/2\rceil.}
$$

This equality is also Theorem 2 of Trotter, with the two vertex sets interchanged.[1] Here is a direct proof and integer construction.

On a single axis, the intervals for $A$ have a common point. If the axis separates $a_i$ from $b_i$, the interval for $b_i$ lies entirely to one side of that point.

There cannot be two separations on the left. Such separations for $i\ne j$, together with the required intersections $b_i a_j$ and $b_j a_i$, would give

$$
\ell(a_j)\le r(b_i)<\ell(a_i)
\quad\text{and}\quad
\ell(a_i)\le r(b_j)<\ell(a_j),
$$

a contradiction. The right-side case is symmetric. Thus each axis separates at most two of the $n$ diagonal nonedges, proving the lower bound.

For the upper bound, partition the indices into pairs and possibly one singleton. For a pair $i,j$, use one axis with

$$
\begin{array}{lll}
I(a_i)=[1,2],&
I(a_j)=[0,1],&
I(a_k)=[0,2]\quad(k\notin\{i,j\}),\\
I(b_i)=[0,0],&
I(b_j)=[2,2],&
I(b_k)=[1,1]\quad(k\notin\{i,j\}).
\end{array}
$$

For a singleton $i$, use the same assignments with the $j$-case omitted. Every required edge intersects on every axis. Each diagonal nonedge is separated on its designated axis. Each pair of distinct $B$-vertices is separated on an axis designated for at least one of its indices.

Thus $S_{2k+1}$ is a permitted graph needing more than $k$ axes. The necessary forest and Roberts-pattern conditions do not characterize the general bounded cases.

## 7. A concrete extremal problem included in the requested optimum

The finite forbidden-induced input format already describes maximum degree at most four:

$$
\mathcal F_4
=\{K_1\vee H:H\text{ is a graph on five vertices}\}.
$$

This is an effective finite list: enumerate all $2^{\binom52}=1024$ labelled edge sets on five vertices, add a sixth vertex adjacent to all five, and discard isomorphic duplicates if desired.

Then

$$
\mathcal C_{\mathcal F_4}
=\{G:\Delta(G)\le4\}.
$$

If a vertex has five distinct neighbors, their six-vertex induced graph belongs to the list. Conversely, each forbidden graph has a vertex adjacent to five other vertices, so it cannot embed inducedly in a graph of maximum degree four.

Esperet proves $b(G)\le\Delta(G)^2+2$.[4] Hence this input is a known bounded case, and

$$
3\le D(\mathcal F_4)\le18.
$$

The lower bound uses $R_3$, which has maximum degree four and boxicity three.

Scott and Wood explicitly list the exact maximum for degree four as an open problem in §6 of their 2020 paper.[5] I did not verify a subsequent resolution. This document does not determine the exact value.

The implication for Q43 is precise: its requested optimizer would return that exact extremal value on this explicit finite input. This observation is neither an undecidability reduction nor proof that a metaalgorithm cannot exist.

## 8. The finite-list requirement cannot be bypassed

An impossibility proof must computably produce the actual finite list $\mathcal F_e$ from its source instance $e$. A proof that some finite forbidden basis exists is insufficient.

For example, given a machine $M$ whose earliest possible halting time is positive, define

$$
\mathcal C_M
=\{G:M\text{ does not halt within }|V(G)|\text{ steps}\}.
$$

Membership is decidable uniformly in $M,G$, and the class is hereditary. If $M$ first halts at step $t$, the class consists of graphs with fewer than $t$ vertices and has the finite forbidden basis consisting of all $t$-vertex graphs. If $M$ never halts, the class consists of all graphs and has the empty forbidden basis.

Its boxicity is bounded exactly when $M$ halts. This gives an undecidability argument when the input is a membership program with a semantic finite-basis promise. It does not give one for Q43: producing the finite list in this construction requires the halting information that the reduction is meant to decide.

There is a second obstruction to a proposed reduction that merely attaches a fixed high-boxicity graph $H$ to a valid computation:

$$
\exists G\in\mathcal C_{\mathcal F}\;
(H\le_{\mathrm{ind}}G)
\quad\Longleftrightarrow\quad
H\in\mathcal C_{\mathcal F}.
$$

The forward implication is hereditary closure; the reverse uses $G=H$. The right side is a finite decidable check. Deleting the computation vertices leaves the fixed graph $H$ permitted, so such a construction does not make its presence depend on a complete computation.

A valid reduction needs a different argument controlling all permitted graphs, including all their induced subgraphs.

## 9. Impossibility of computing the optimum under a boundedness promise

### Theorem 7 (Q43-request-01)

There is an effective map from a finite Wang tile set $W$ to a **finite list of ordinary uncoloured forbidden induced graphs** $\mathcal F_W$ and integers $d\le H$ such that

$$
 d\le D(\mathcal F_W)\le H,\qquad
 D(\mathcal F_W)>d
 \quad\Longleftrightarrow\quad
 W\text{ tiles a finite rectangular torus}.
$$

Consequently the requested optimizer is impossible even when given a valid upper bound. The periodic domino problem used here is undecidable by Theorem 4 of Jeandel. His formulation asks for a positive common horizontal and vertical period, equivalently a tiling of a finite rectangular torus: take a common multiple of its two side lengths. [Emmanuel Jeandel, *The periodic domino problem revisited*, Theoretical Computer Science 411 (2010)](https://members.loria.fr/EJeandel/publis/undec.pdf).

The proof has three ingredients. Ports on a closed component impose an inconsistent parity sum, while a free port lets the component absorb any charge. Missing pairs in a box representation transmit Boolean values around these ports. Finally a finite set of marker vertices makes the local tiling data readable in an ordinary graph. All sizes in the construction can be computed before asking whether any torus tiles.

### 9.1 A geometric encoding of colours

Write $J[R_t]$ for the graph obtained by placing a copy of the Roberts graph at each vertex of $J$, joining two copies completely for an edge and leaving them mutually nonadjacent otherwise. In a representation on $3t$ axes, each copy requires at least $t$ axes separating internal nonedges. Neighbouring copies use disjoint sets of axes by the gap argument of Proposition 2. Choosing $t$ of the separating axes for each vertex gives a **set colouring** by $t$-subsets of a common $3t$-element set, disjoint on edges. On a triangle these sets partition the palette. The same deduction holds if there are additional axes on which the two intervals of each designated internal missing pair intersect.

We will also need an upper bound with *exactly* $3t$ available axes. Suppose $J$ is properly 3-colourable, with at most three distinguished vertices, and the graph on the remaining vertices has maximum degree at most $\delta$. Put
$$
 h=\delta^2+4,\qquad t=2h+3,\qquad K=3t .
$$
Then $b(J[R_t])\le K$.

To see this, assign auxiliary labels to the ordinary vertices by greedily colouring the square of their induced graph with $\delta^2+1$ labels. Give each distinguished vertex its own further label. The neighbours of every ordinary vertex have distinct labels. For each proper colour class $C$, take $t$ orders of its vertices as follows. For each auxiliary label, put it first in two orders, with its elements in opposite orders. For each distinguished vertex $v$, also take an order with its nonneighbours before its neighbours. Pad by arbitrary orders. For every $u\in C$ and $v\notin C$ nonadjacent to $u$, one order puts $u$ before **all** neighbours of $v$ in $C$. For ordinary $v$, at most one such neighbour has the label of $u$, and one of the two orders puts $u$ before it.

Use one axis per order. Place disjoint small closed segments for the members of $C$ in that order. On its $j$-th axis, within each segment separate missing pair $j$ of its copy of $R_t$ by putting its endpoints at the two ends, and give the other vertices the whole segment. For $v\notin C$ give its entire copy an interval from the beginning of its first neighbour's segment to a common point after all segments, using just the common point if it has no such neighbour. This realizes every edge on every axis. Vertices in distinct copies of the same colour are separated on that colour's axes. For nonadjacent copies of different colours use the order established above. Internal missing pairs are separated on their assigned axes. Integer positions suffice, including when a colour class is empty.

### 9.2 A cell with four Boolean ports

Use three distinguished vertices $B,F,T$ forming a triangle. A Boolean variable and its negation are adjacent vertices, both adjacent to $B$. The constants false and true use $F,T$ themselves. For each charge $q\in\{0,1\}$ construct a fixed finite ordinary graph gadget with four distinct Boolean ports, labelled east, west, north and south. Its condition is
$$
 x_E+x_W+x_N+x_S=q\pmod 2.
$$

Here are all details needed to produce the two gadgets. Exclude each wrong four-bit tuple by its four-literal disjunction (use the literal false at the corresponding bit). Replace $a\lor b\lor c\lor e$ by $(a\lor b\lor y)\land(\neg y\lor c\lor e)$ with fresh $y$. Replace each three-literal disjunction $a\lor b\lor c$ by the two not-all-equal constraints
$$
 \operatorname{NAE}(a,b,z),\qquad \operatorname{NAE}(\neg z,c,F)
$$
with fresh $z$. These replacements preserve satisfiability at fixed original bits. For the second, if $a=b=0$ then $z=1$ forces $c=1$. If $a=b=1$ use $z=0$, and if $a\ne b$ use $z=0$. The four-literal replacement follows by choosing $y$ true when the first two literals are both false and false otherwise.

For each NAE triple, put in two fresh triangles. Join vertex $i$ of the first triangle to literal $i$, and vertex $i$ of the second to its negation. Include the Boolean-pair edges described above. These and the palette edges are all the edges. A Boolean satisfying assignment extends to a proper 3-colouring: colour Boolean vertices by $F,T$, and in either triangle put colour $F$ opposite a $T$, colour $T$ opposite an $F$, and $B$ on the remaining vertex.

Conversely, in any set colouring of §9.1 choose a single axis $\alpha$ in the set of $T$. Read a Boolean vertex as true if its set contains $\alpha$. The sets of a Boolean pair partition the complement of the set of $B$, so negation is exact. Each clause triangle partitions the whole palette. Its vertex carrying $\alpha$ is adjacent to a literal that lacks $\alpha$. The second triangle enforces a false negated literal as well. Hence the extracted Boolean assignment satisfies each NAE constraint and each charge. This argument uses the same $\alpha$ at every cell.

Make one copy of a cell gadget per site, sharing only the three palette vertices. A wire from a site to its eastern neighbour is a single edge from its east Boolean port to the neighbour's west Boolean port. Use north-to-south wires likewise. A wire requires opposite bits. All cell vertices other than the three global vertices have named local roles (one per gadget vertex). Let $s$ bound the number of roles in either cell. After excluding the palette the maximum degree is at most $\delta=s+1$ in any assembly with at most one wire at each port. Fix $t,K$ using §9.1 for this $\delta$.

For any connected finite assembly with at least one unwired port, its charge equations have a solution for **every** choice of charges. Associate a bit to each wire, with its complement at the other end, and a free bit to each unwired port. Move the constant offsets to the right sides of the equations. Root a spanning tree at a cell with a free port, set all nontree and spare free bits arbitrarily, and eliminate the nonroot equations from leaves upwards using the parent wire. Solve the root equation with the reserved free bit. This proves 3-colourability on all such components simultaneously with the common palette. On a fully wired rectangular torus with one odd charge the equations are inconsistent: the sum on the left counts one per wire modulo two, and the number of wires is twice the number of cells.

### 9.3 Finite local tests for pieces of cells

We first describe tests with readable labels. A patch is any finite subset of the square lattice with a tile of $W$ and a charge at each site. Require matching tile edges at neighbouring sites. Use the graph of §9.2, wiring all neighbouring sites, and substitute $R_t$ everywhere, including at the three palette vertices. A bulk vertex (one outside the palette copies) records its coordinate residues modulo 3 in both directions, tile, charge and local role. All $2t$ copies at one role have the same label. Palette vertices have individual names, including their position in their copy. Write
$$
 S=2ts,\qquad N=100(S+6t+2)^2.
$$
Test every induced labelled sample of at most $N$ bulk and palette vertices for an induced label-preserving embedding in a patch graph. Only the selected vertices need be in the image. These are effective finite tests. A successful sample touches at most $N$ sites, and all other sites may be discarded. Each connected component of the touched sites has coordinate span at most $N$. Translate these components by multiples of three into separate squares, keeping at least one empty column between squares. This gives a computable finite placement search, for example in a square of side $10(N+1)^2$. The empty patch supports the palette alone.

We prove the property of the tests that controls large graphs. **If all samples pass, the labelled graph embeds inducedly in the substitution graph of an assembly of cells, and every fully wired component of that assembly supplies a periodic tiling by $W$.**

To parse the cells, work only on bulk vertices. Bind two vertices of the same residue if they are adjacent, or if they have a common bulk neighbour of a different residue. Take connected components of this binding relation. In a patch, a binding forces the two vertices to be at the same site. In the second case the residue determines which of the four neighbours of the common site they occupy. The four neighbour residues are distinct modulo 3. A parsed component has size at most $S$: otherwise take $S+1$ vertices connected by binding steps and at most $S$ witnesses for the steps. A sample embedding puts them all at one site, exceeding its capacity.

For any selection of up to ten parsed components we can put their **entire** vertex sets in one sample, with one additional witness for each step of a binding spanning tree in each component. We can include the whole available palette as well. This takes at most $20S+6t\le N$ vertices. In the resulting patch embedding each selected component occupies one site. Distinct components might map to the same site. The following checks explicitly handle that possibility.

* Each component embeds in the substituted gadget of a single tile and charge, with its specified roles. Its edges to the palette agree with that gadget. Fix such an embedding separately for each component, respecting the names of the available palette vertices.
* An edge between components has different residues at its ends and is a wire edge in a chart containing both components. It determines a direction and the opposite port roles. Its cross edges are exactly the complete join of the available copies of those two ports. The tiles match along that wire. There is at most one neighbouring component in each direction: in a chart for a component and two proposed neighbours in the same direction, both target sites coincide. A source pin vertex incident to one wire is adjacent to the target pin vertices on both wires. The target vertices bind through this common neighbour. This proves uniqueness also for west and south, hence injectivity in the inverse directions.
* Put in one cell for each parsed component and exactly the wires just found. The separate within-cell embeddings combine to an induced embedding. Between cells with a wire only the port roles matter, so the choices inside the individual copies of $R_t$ cannot disagree. Between cells with no cross edge there is no wire. Palette edges are checked by the named palette embeddings.
* In a component with all four directions wired at every cell, east and north are permutations. They commute. From any cell follow east then north to $U$, and north then east to $V$. Use a chart for these five cells and the eastern neighbour of $U$. Both endpoints map to the same lattice site in the chart. Each has a vertex in its east port since both have an eastern wire in the assembly. A west port vertex across the eastern wire of $U$ sees both east port vertices in the chart, so they bind and $U=V$. Iterating the two commuting permutations from any cell now pulls the tile assignment back to $\mathbb Z^2$. Edges match, and the two finite permutation orders give horizontal and vertical periods.

This proves the property even for incomplete or disconnected cell gadgets. In particular, when $W$ has no periodic tiling the tested graph embeds in $J[R_t]$ for a 3-colourable $J$ satisfying the degree hypothesis of §9.1. Its boxicity is at most $K$.

Conversely, if $W$ tiles a torus, repeat that tiling to make both periods multiples of three and greater than $4N+4$. Put exactly one odd charge on the enlarged torus. **Every sample** of at most $N$ selected vertices of this torus graph passes the patch test. Indeed, take the sites touched by that sample, including every grid adjacency between them. Each connected component lifts isomorphically, with its induced grid adjacencies, to the plane: lift along a spanning tree, where each path has length at most $N-1$. An inconsistent edge would give a walk of length at most $2N+1$ with nonzero period displacement. An extra grid adjacency after lifting would project to an adjacency already included. Translate the lifted components apart by multiples of three. Copy their tiles and charges. This patch embeds the sample, although the equations on the whole torus are inconsistent.

### 9.4 Encoding the tests with finitely many ordinary forbidden induced graphs

Choose a binary code of length $m\ge1$ for the finite set of bulk labels, injectively (unused codewords are invalid). Set
$$
 \Delta_0=2t(s+2),\quad B_0=\Delta_0^2+2+6t,\quad
 L=B_0+1,\quad g=mL,\quad d=g+K,\quad H=g+\max(K,B_0).
$$
None of these constants uses a tiling oracle. We first give bounded-size tests with a finite set of *exceptional named slots*, each optionally occupied by one vertex. Every other vertex has just one default colour, called bulk. In particular we do **not** existentially colour unboundedly many vertices by tiles.

The exceptional slots are as follows.

1. There are $g$ groups, $L$ for each code bit. A group consists of four independent marker slots, two for side 0 and two for side 1. Different groups are completely joined.
2. There are $2K$ slots inducing the pinning graph $R_K$. They are completely joined to the marker groups and anticomplete to the bulk and palette.
3. There are $6t$ individually named palette slots for the substituted triangle $B,F,T$. Their mutual edges are prescribed by that substitution, and they are completely joined to all marker groups.

Edges prescribed between slots are checked whenever both slots are occupied. Impose the following additional rules.

* The graph induced by the default-coloured vertices has maximum degree at most $\Delta_0$. This always holds in the full substituted assemblies used for witnesses: the bulk degree of a clone is at most $2t-2+2t\delta$.
* For each bulk vertex and bit there must be a bit value for which the vertex sees exactly the occupied markers on that side among all $L$ groups of this bit. A single occupied slot for this bit determines the value, even by a nonedge. Inconsistency has a witness of at most two slots and the bulk vertex.
* If every bit has at least one occupied marker slot, use the decoded labels. Require all codewords to be valid and impose the sample tests of §9.3 on the bulk and named palette. If some bit has no occupied slot, these conditional tests have no premise.

These rules are a computable finite list of forbidden *coloured* patterns. For example, a failed conditional test needs a sample of size at most $N$ and one marker per bit to certify its premise and read all the sample labels. A degree violation needs $\Delta_0+2$ vertices, and duplicate use of a slot needs two. Thus one can enumerate all coloured graphs up to the maximum of these witness sizes (and 3), testing violations directly. A violation persists when more vertices are present with their colours fixed: inconsistent bit readings already violate the second rule, and consistent ones preserve the original decoded labels.

We give the elimination argument because the specified input to Q43 is the **list itself**. Suppose a finite coloured test has forbidden patterns of size at most $p\ge1$, with one default colour and $a$ exceptional colours each usable at most once. An ordinary graph is admitted when some assignment of these optional slots passes the test. This class has an effectively computable finite forbidden induced list. Start with every vertex default. At a failing partial assignment take a failing coloured induced pattern of size at most $p$. Any successful extension must recolour at least one of its still-default vertices with an unused slot. Branch on every such vertex and slot, retaining previous choices. Depth is at most $a$ and branching at most $pa$. If a graph fails, the union of the failing witnesses in this finite tree has size at most
$$
 M=p\sum_{j=0}^{a}(pa)^j.
$$
The induced graph on the union still fails: any purported assignment to it follows one branch at every failing witness, down to a witness with no possible repair. Every vertex recoloured along a branch occurred in an ancestor witness. Conversely an assignment that passes restricts to every induced subgraph. Enumerate **all uncoloured simple graphs up to $M$** and output those failing the finite slot-assignment search. This is the promised computation of $\mathcal F_W$. Its size only concerns efficiency.

### 9.5 The two budgets and the lower-bound witness

For any admitted graph fix a passing slot assignment. Each occupied marker group can be handled on **one** axis. Put its two 0-side markers at distinct negative singleton points and its two 1-side markers at distinct positive singleton points. A bulk interval goes from the outermost point on its chosen side to 0 (use fixed positions even for empty slots). Thus all bulk intervals meet at 0, while meeting just their selected markers. Give all other vertices the whole range on this axis. On all other axes this group's markers have enclosing intervals. Together these axes realize all required marker adjacencies, including the within-group nonedges. For the remaining graph, the pinning graph and the graph on bulk plus palette are disjoint. Layouts of two disjoint graphs fit in the maximum of their positive budgets by using disjoint first-coordinate ranges. A partial pinning graph always fits in $K$.

In all cases the bulk-plus-palette graph fits in $B_0$. Indeed its bulk graph has degree at most $\Delta_0$ and hence boxicity at most $\Delta_0^2+2$ by Esperet's degree bound [4]. Each of the at most $6t$ palette vertices costs at most one additional axis: on old axes give the new vertex enclosing intervals, and on the new axis put it at 0, its neighbours on $[0,1]$, and all other old vertices at 1. This proves $D(\mathcal F_W)\le H$, irrespective of $W$.

If **some bit is unreadable**, all its $L$ groups are empty. The preceding layout therefore uses at most
$$
 (g-L)+\max(K,B_0)\le g+K=d .
$$
If **all bits are readable and there is no periodic tiling**, §9.3 and §9.1 give a $K$-axis representation on bulk plus palette. With the markers and pins the bound is again $d$. The frame alone, with all markers and pins and no bulk or palette, passes and contains $R_d$ (choose two markers per group and all pins). Thus $D=d$ in this case, and $D\ge d$ for every tile set.

If **there is a periodic tiling**, take the one-odd-charge torus of §9.3 with its full substituted graph, all marker and pin slots, and bulk-to-marker edges given by its labels. This particular graph passes the slot test, hence avoids the computed uncoloured list, independent of any other possible slot assignments. Suppose it had a layout on $d$ axes, padding if necessary. The $g$ marker groups and the pinning graph are pairwise completely joined. The sets of axes separating their internal nonedges are pairwise disjoint. The pins require at least $K$, and each group requires at least one. Since $d=K+g$, each group uses exactly one axis. **On that axis both pairs of same-side markers are separated**, since each such marker pair is a nonedge and the group has no other axis separating a nonedge. The endpoints of any internal missing pair of a bulk copy of $R_t$ have identical labels. Both meet the same two separated markers, so their intervals overlap across the gap. This holds also for the palette copies, which meet both sides. Consequently only the remaining $K=3t$ axes can separate the internal pairs of any of the substituted vertices. The set-colouring deduction of §9.1 and the common-axis Boolean reading of §9.2 now yield a solution to all torus charge equations. Their sum is inconsistent. This proves $D>d$ and finishes Theorem 7. ∎

### What the impossibility decides

On the reduced inputs boundedness has the constant answer **yes**, and the integer $H$ is an effective drawing budget. The endpoint search of §1 constructs rational layouts using it. Computing the *least* finite budget, or even deciding whether the supplied threshold $d$ suffices, would decide the periodic domino problem. This proves the optimization obstruction expressly allowed by Q43-request-01. It leaves the stand-alone boundedness decision on unrestricted finite lists undetermined. The unbounded controls and the positive one-axis control of the request are covered by §§3–4.

## Appendix A. A self-contained high-girth, high-boxicity existence proof

Fix integers $g\ge3$ and $d\ge1$. Set

$$
N=(100gd)^2,\qquad n=N^{2g},\qquad
p=N^{1-2g},\qquad r=n/2.
$$

These parameters are explicit; $n$ is even and $0<p<1/2$. Choose a random labelled graph on $n$ vertices by including each edge independently with probability $p$.

Let $X$ count cycles of lengths $3,\ldots,g$. For each such length $\ell$,

$$
\mathbb E X_\ell
=\frac{(n)_\ell p^\ell}{2\ell}
\le\frac{N^\ell}{2\ell}
\le\frac{\sqrt n}{2\ell}.
$$

Consequently

$$
\Pr(X\ge n/4)
\le\frac{4g}{\sqrt n}
=\frac{4g}{N^g}
\le\frac1{2500gd^2}<\frac12.
$$

By Proposition 1, the number of labelled graphs of boxicity at most $d$ on a fixed set of $r$ vertices is at most

$$
(2r)^{2dr}.
$$

This bound counts all endpoint assignments and may count the same graph repeatedly, which is harmless. Layouts using fewer axes can be padded to $d$.

For any fixed graph $J$ on that vertex set,

$$
\Pr(G[S]=J)
=p^{|E(J)|}(1-p)^{\binom r2-|E(J)|}
\le(1-p)^{\binom r2}
\le\exp\bigl(-p\binom r2\bigr).
$$

The first inequality uses $p\le1-p$. A union bound therefore gives

$$
\Pr\bigl(\exists S,\ |S|=r,\ b(G[S])\le d\bigr)
\le
2^n(2r)^{2dr}\exp\bigl(-p\binom r2\bigr).
$$

Since $\binom r2\ge n^2/24$, the logarithm of this upper bound is at most

$$
n\bigl(\log2+2gd\log N-N/24\bigr)<-n.
$$

For the last inequality, use $\log N\le\sqrt N=100gd$, so that

$$
N/24-2gd\log N-\log2
\ge(10000/24-200)g^2d^2-\log2>1.
$$

Thus the second bad event has probability less than $e^{-n}<1/2$. The two bad-event probabilities sum to less than one, so some graph avoids both.

From that graph delete one selected vertex from each cycle of length at most $g$. Fewer than $n/4$ vertices are deleted. The induced graph $H$ on the remaining vertices has girth greater than $g$ and more than $3n/4$ vertices.

If $b(H)\le d$, then every induced subgraph of $H$ on $r$ vertices also has boxicity at most $d$. Such a subgraph would contradict avoidance of the second bad event. Hence $b(H)>d$.

This proof yields a finite exhaustive construction: enumerate graphs on at most $n$ vertices, testing girth greater than $g$ and boxicity greater than $d$, and return the first passing graph. The proved existence guarantees termination. No random sampling or unbounded unsuccessful search is needed for this lemma.

## References

1. William T. Trotter, Jr., **A characterization of Roberts' inequality for boxicity**, *Discrete Mathematics* 28 (1979), 303–313. Lemma 3 proves join additivity; Theorem 2 gives the split-graph family used in §6. [Author-hosted paper](https://trotter.math.gatech.edu/papers/23.pdf).
2. Bogdan Alecu, Vadim Lozin, Dominique de Werra, **The Micro-world of Cographs**, *Combinatorial Algorithms*, IWOCA 2020, LNCS 12126, 30–42. Theorem 6 concerns bounded boxicity within cographs. [Full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC7254891/). [DOI](https://doi.org/10.1007/978-3-030-48966-3_3).
3. Louis Esperet, **Box representations of embedded graphs**, *Discrete & Computational Geometry* 57 (2017), 590–606. Section 5 states existence of graphs with arbitrarily large girth and boxicity. [Author manuscript](https://arxiv.org/pdf/1512.02381).
4. Louis Esperet, **Boxicity of graphs with bounded degree**, *European Journal of Combinatorics* 30 (2009), 1277–1280. Theorem 1 gives the explicit degree bound. [Author manuscript, dated 2008](https://oc.g-scop.grenoble-inp.fr/esperet/publications/boxicity.pdf).
5. Alex Scott and David R. Wood, **Better bounds for poset dimension and boxicity**, *Transactions of the American Mathematical Society* 373 (2020), 2157–2172. Section 6, p.2170, asks for the exact maximum at degree four. [Author-hosted published paper](https://users.monash.edu.au/~davidwo/papers/SW20.pdf). [DOI](https://doi.org/10.1090/tran/7962).
