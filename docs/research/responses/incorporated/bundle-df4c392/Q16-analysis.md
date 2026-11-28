# Q16-request-01 · Synthesis of regular displays with bounded Hamming sensitivity

**Decidable for every promised relation.** The algorithm constructs a graph automaton and computes a valid sensitivity bound, or reports impossibility. Section 2 shows why regularity limits the effect of changing a context. The decision procedure uses this fact to reduce the number of checking states recursively. The remaining sections give independent proofs for special cases and explain the published comparisons. [General synthesis theorem](#general-synthesis-theorem) · [Calculation of the returned bound](#proposition-4)

## 1. Exact formulation

Throughout, A and B are finite nonempty alphabets, as required in Q16.

For equal-length words, write d_H for Hamming distance. A synchronous regular relation is a language over the paired alphabet A × B, interpreted as pairs of equal-length words.

The input relation R is total:

$$
\forall x\in A^*\ \exists y\in B^{|x|}:\ (x,y)\in R.
$$

The requested decision problem asks whether there are a function f and an integer K ≥ 0 satisfying all of:

$$
\begin{aligned}
&f:A^*\longrightarrow B^*,\qquad |f(x)|=|x|,\\
&\operatorname{graph}(f)\text{ is synchronous regular},\\
&\forall x:\ (x,f(x))\in R,\\
&\forall n\ \forall x,x'\in A^n:
  d_H(x,x')=1\Longrightarrow d_H(f(x),f(x'))\le K.
\end{aligned}
$$

Because every intermediate input is in the domain, the last requirement is equivalent to

$$
d_H(f(x),f(x'))\le K\,d_H(x,x')
\tag{1}
$$

for all equal-length x,x'. Indeed, change the differing input letters one at a time and apply the triangle inequality. This use of totality matters in proposed reductions.

For an output word w, let pre_j(w) and suf_j(w) denote its prefix and suffix of length j. The length-zero prefix and suffix are the empty word.

## 2. Regularity strengthens bounded sensitivity to bounded effects of arbitrary context changes

### Proposition 1

Let f be total, length preserving, and recognized by an epsilon-free finite automaton over A × B with m states. If f satisfies (1) with constant K, then

$$
C=K(m-1)
$$

satisfies both of the following bounds:

$$
\begin{aligned}
|u|=|u'|
&\Longrightarrow
d_H\!\left(
 \operatorname{suf}_{|z|}f(uz),
 \operatorname{suf}_{|z|}f(u'z)
\right)\le C,
\tag{2}\\
|v|=|v'|
&\Longrightarrow
d_H\!\left(
 \operatorname{pre}_{|z|}f(zv),
 \operatorname{pre}_{|z|}f(zv')
\right)\le C.
\tag{3}
\end{aligned}
$$

Thus replacing an arbitrarily long prefix can change only boundedly many output letters aligned with an unchanged suffix. The symmetric assertion holds for replacing a suffix.

Conversely, if a total length-preserving function satisfies (2) with a constant C_L and (3) with a constant C_R, then its single-substitution sensitivity is at most C_L + C_R + 1. The converse does not require regularity.

### Proof

Write Q for the state set, I for the initial states and F for the accepting states. Fix an input suffix z.

For each state q reachable from I, there is at most one output word t for which an accepting path from q reads (z,t). Indeed, choose any path from I to q, with label (u,y). If two distinct words t and t' were accepted from q on input z, concatenation would give two accepted outputs yt and yt' for the same input uz, contrary to functionality.

Every word suf_|z| f(uz) is supplied by the state reached after reading u on an accepting path for (uz,f(uz)). There are therefore at most m distinct output suffixes as u varies.

Now fix a prefix length l. The Hamming graph on A^l is connected. Map each vertex u to the word suf_|z| f(uz), and join two distinct image words whenever some neighboring input prefixes yield them. The resulting finite graph is connected and has at most m vertices. Every edge joins output words at Hamming distance at most K, because the corresponding full inputs differ at exactly one position.

A shortest path between any two image vertices has at most m − 1 edges. Applying the triangle inequality along this path proves (2), uniformly in l and z.

For (3), fix an input prefix z. For each state q from which F is reachable, there is at most one output word t for which a path from I to q reads (z,t). Otherwise append one fixed accepting continuation from q to two such paths, obtaining two different accepted outputs for the same input. Every word pre_|z| f(zv) is supplied by one such state q, so at most m different output prefixes occur as v varies. Apply the same connected-image argument to suffixes of the chosen length.

For the converse, compare inputs pas and pbs, where a and b are distinct letters. Equation (3) bounds output disagreements aligned with p by C_R, since the suffixes as and bs have equal length. Equation (2) bounds disagreements aligned with s by C_L, since pa and pb have equal length. At the edited position there is at most one further disagreement. This proves the converse. ∎

### Corollary 1

If left and right contexts of a fixed input interval are both replaced while preserving their respective lengths, the output aligned with that interval changes in at most C_L + C_R positions.

**Proof.** Replace the left context first and the right context second. Apply (2) and (3), restrict to the interval, and use the triangle inequality. ∎

This characterization is about a given regular function. Its constants depend on that function's automaton; it supplies no bound on the size of a selector for an arbitrary R.

### Padding a stable regular function

Let $f$ be a stable function with an $s$-state graph automaton. Put $P=\operatorname{lcm}(1,\ldots,s^2)$ and $H=s^2-1$. In (2) the two preceding contexts may have different lengths congruent modulo $P$, at a cost of at most $H$ on the common suffix. The same holds in (3) for following contexts.

To prove the first assertion, run the graph automaton twice on a common input suffix, charging one per output disagreement. Allow as starting pairs any two states separately reachable by prefixes with lengths congruent modulo $P$. Retain paths that can finish in two final states. If costs are unbounded, the useful graph has a positive simple cycle of length $d\le s^2$. Reach its starting pair by the two prefixes and a common route to the cycle. Their length difference is a multiple of $d$. Repeat the projected cycle on the shorter path alone to equalize their lengths. Both paths still end at the cycle's starting pair. Now append arbitrarily many copies of the paired positive cycle and a common-input accepting continuation. This contradicts (2) at equal prefix lengths. All useful cycles therefore cost zero, proving the bound $H$ by cycle erasure. Reversing the automaton proves the second assertion. In particular, padding an input on both sides by words of lengths divisible by $P$ changes its aligned output by at most $2H$.

## General synthesis theorem

**The answer to Q16-request-01 is yes.** The following decision procedure has no selector-state or sensitivity parameter. Its recursive parameter bounds the number of states needed to check a display at a given position. A separate finite graph specifies the legal *inputs* to each recursive call. Distinguishing these two sets of states makes the decrease in the parameter possible.

### 1. A problem on paths

Use a finite directed graph with distinguishable edges, designated start and end vertices, and all paths between them as the domain. Multiple endpoints can be handled by boundary edges. Each vertex $v$ carries a finite set $Q_v$ of checking states. For an edge $a:v\to w$, each permitted output label $b$ specifies a partial map $Q_v\to Q_w$. A display succeeds if the composed map takes the specified initial state to an accepting state. Edge labels in the input identify the edges themselves. Number each fiber inside $[m]$, where $m=\max_v|Q_v|$, and regard all maps as partial transformations of $[m]$, undefined outside their source. Write $M$ for this finite monoid, with products in reading order. For a path $z$, write $H(z)\subseteq M$ for the set of products attainable by all its output words. In particular $H(zz')=H(z)H(z')$ for composable paths. For an empty path use the identity, evaluated on the current fiber. All finite type sets below can be generated by finite graph reachability.

Call a selector *consistent on common factors up to a bound* if there is a constant $J$ with the following property. Take **any two occurrences** of the same nonempty input factor in legal paths, possibly in one path and at different offsets. On those occurrences the two aligned output segments differ in at most $J$ places. There is no length or offset congruence in this definition.

We prove by induction on $m$ that existence of such a selector is decidable, and that a positive answer constructs a regular one. Necessity in the induction even allows arbitrary selectors. The stronger consistency condition will be obtained from Q16 regularity in step 7.

Check totality on the legal paths by projection and return failure if a legal path has no successful display. An empty domain is vacuous. Trim the input graph to paths from start to end. For $m\le1$, on a nonempty legal path every edge must admit a map taking its sole available state to the next. Choose the least such label per edge. Totality handles the empty path. This settles the base case.

### 2. Sections of input where a permutation is available

Suppose $m>1$. Add fresh distinct initial and terminal input edges, on which the checking maps start in a singleton and finish in a singleton. The first maps to the original initial state, and the last is defined on precisely the accepting states. Their ranks are at most one. Adding or stripping these fixed edges preserves the existence and regularity in step 1.

For every input edge admitting some permutation of $[m]$, fix one such output as its reference. Call these edges green and all other edges red. On an all-green path $g$, **every** $t\in H(g)$ has a realizing display at distance at most $D=|M|-1$ from the letterwise reference. To see this, write $t_i$ for the reference permutation at site $i$, $s_i$ for a realization of the desired effect, and $P_i=t_1\cdots t_i$, with $P_0=1$. Changing just a subset of sites multiplies $P_n$ on the left by the ordered product over that subset of
$$
d_i=P_{i-1}s_it_i^{-1}P_{i-1}^{-1}.
$$
This follows by multiplying the prefix discrepancy by $d_i$ at each chosen site. In the full product $d_1\cdots d_n$, erase intervals between equal prefix products until a subsequence of at most $|M|-1$ factors remains with the same product. The $s_i$ may be singular. The calculation only inverts reference permutations.

Parse the input from the left into tokens $ga$, where $g$ consists of green edges and $a$ is the next red edge. The terminal edge ensures that this consumes the whole path. A token's input type records its starting vertex, the red edge, and $H(g)$. Its output records an effect in $H(g)$ and a permitted red output. Its map is their composite, of rank strictly less than $m$. Include exactly the occurring types as edges between their actual endpoints. Every source-to-sink path of types expands to a legal path by choosing representatives independently.

A selector from step 1 induces one on the tokens by using a fixed representative per type and reading its selected effects. On a common token factor the expanded paths have a common raw factor. Each unequal token output requires a disagreement in its own raw token. Conversely, expand a token answer on the *actual* $g$ by the first realizing word within $D$ of the reference, and use the specified red output. In a common raw interval the red sites coincide. All whole tokens strictly between its ends have common types and at most $J$ of their token answers can differ. Each such token costs at most $2D+1$ disagreements. At the ends, any shared part of an incompletely matched green stretch costs at most $2D$, since both realizations follow the same letterwise reference there except for $D$ sites apiece. There are at most two boundary tokens on either side. This proves bounded common-factor disagreement, even when the interval contains no red site. The parsing, product checks and fixed-threshold lexicographic choices are regular. It now suffices to solve an instance in which **every** permitted single-edge map has rank less than $m$.

### 3. Locating short factors that can be repeated

For a nonempty path word $u$, keep both its endpoints and $H(u)$. These are the values of a finite semigroup morphism if incompatible products are sent to a zero and incompatible words distinguished from legal paths with no successful checking action. A legal idempotent type has equal endpoints and $H(u)^j=H(u)$ for every $j\ge1$. Call a factor of this type repeatable. There is an effective integer $k\ge2$ such that every legal path of length $k$ contains a nonempty repeatable factor. Color each pair of cut positions by the type of the intervening word. A monochromatic triangle gives an idempotent type. A finite Ramsey bound for triangles suffices, or search increasing $k$ until every composable length-$k$ word in the trimmed graph passes this test.

We need a deterministic local rule marking disjoint repeatable factors, called islands below. We give the rule to specify exactly what happens on finite paths. Take a window length $W=2k^2+2k+1$. In a fixed order process all length-$W$ words with no period at most $k$. At each pass select all occurrences of that word whose start is farther than $k$ from every previously selected start. Two occurrences in the same pass already have this separation, since overlapping at a smaller positive shift would give a period. Use only windows wholly inside the input. Each candidate start lies within $k$ of a selected one. The selection has an effective fixed radius because each of the finitely many passes inspects a fixed neighborhood of the preceding pass, with ends indicated by padding. At each selected start mark a fixed repeatable subfactor of the first $k$ edges of its window. These islands are disjoint and have length at most $k$. This is the repeatable-factor marker construction used here. Its relation to the symbolic dynamics marker lemma is discussed in [Salo and Törmä, Lemmas 9–10](https://arxiv.org/pdf/1309.2456).

The gaps, including initial and terminal gaps, have a finite description. Put $h=2W+4k$. A gap of length at most $2h+W$ is recorded literally. In any longer gap, strip $h$ letters at each end. Its remaining core has period at most $k$. Indeed every length-$W$ window wholly in this core is far enough from a selected start that it has period at most $k$. Otherwise a selected start and its island would be within $2k$ of its beginning. Consecutive windows overlap in $W-1\ge k^2$ positions. Two bi-infinite periodic continuations with periods $p,q\le k$ that agree on $k^2$ consecutive sites agree everywhere, since $\operatorname{lcm}(p,q)\le k^2$. Sliding the window proves the assertion. The trimmed parts have fixed bounded length even at the ends. In particular, a path having no island is itself one gap.

### 4. The output on a long periodic stretch

Suppose a selector satisfying the common-factor bound $J$ exists. For every legal loop $u$ of length at most $k$ there is one output block $G(u)$ such that, on **every** occurrence of $u^n$, the display differs from $G(u)^n$ in at most $J$ places. To prove this, put $u^N$ between fixed legal access and exit paths. Compare the first and last $N-1$ copies in the same input, displaced by one copy. There are at most $J$ changes between consecutive output blocks. As $N$ grows, some block occurs in arbitrarily long constant runs of blocks. Comparison with these runs proves the assertion on every occurrence. Two different choices would differ on arbitrarily many copies. The same argument on shifted subfactors shows that a rotation of $u$ has the rotated output and a power of $u$ has the powered output. A segment of a periodic orbit, including a final incomplete copy, is likewise within $J$ of that orbit output by comparison to a sufficiently long run.

Enumerate the finitely many period tables $G$, choosing a word of output letters for each relevant primitive orbit of period at most $k$, and extending by rotation and powers. Use only letters allowed on their edges. Repeated typed periods in long cores are loops. An island is a loop and its primitive root is also a loop. Trimming ensures that all these powers can be tested in legal paths. In the rest of this branch fix a table.

For each possible island word $u$, take an idempotent positive power $E_u$ of the effect of $(u,G(u))$. It belongs to $H(u)$ by repeatability. Its rank is less than $m$, since its product includes a singular edge map. If the period table comes from a witness, $E_u$ has nonempty image because arbitrarily long exact output runs from the preceding paragraph occur in successful displays. It suffices to include all repeatable loop words of length at most $k$ in the trimmed graph, whether or not a particular parsing uses them.

We require a finite description of which effects can be requested on long gaps. A short gap offers all its effects. For a long gap record its two flanks, the primitive period in the phase at the beginning of its core, and the final incomplete copy. For variable repetition count $j$, measure the cost of realizing a given full gap effect $t$ by the number of disagreements with the table **on the core only**. Impossible realizations have infinite cost.

Here is an effective finite refinement of this description. It records small counts literally and larger counts by residue. On each large-count class an effect either has uniformly bounded cost, with a computable upper bound, or its cost tends to infinity in that class. To prove this, track the effect accumulated so far in $M$. One repetition of the primitive period is one step in a finite graph, with nonnegative integer cost given by the output on that repetition. The fixed ends and partial period give finitely many initial and terminal conditions with fixed costs. For a graph on $s$ states use $d=\operatorname{lcm}(1,\ldots,s)$. For each length residue check whether some successful walk in that residue visits a vertex on a simple zero-cost cycle. This is a reachability test with a residue counter. If such a walk exists, inserting $d/\ell$ copies of the cycle of length $\ell$ at a time realizes every sufficiently large length in the residue at the same cost. Otherwise a successful walk there has fewer than $s$ consecutive zero-cost edges without a repetition of a state, and any zero-cost stretch of length at least $s$ would contain a forbidden simple zero-cost cycle. Its cost must therefore tend to infinity with length. Taking common periods and cutoffs for all effects and all finite gap descriptions gives the claimed refinement.

On the large classes offer exactly the bounded-cost effects. For each offered pair consisting of a class and an effect we have a bound valid on every member of that class. On the finitely many literal classes all attainable effects are offered. Let $D'$ bound the core costs needed for the large classes. Each offered effect has a regular deterministic choice of a realizing display by taking the least one under the applicable cost bound. Include only descriptions representing legal paths between their recorded endpoints. For the construction below one may use **all** the short words and long gap descriptions of these forms. There is no need to enforce that a sequence of them came from the marker rule. Use a deterministic description when actually parsing a gap, for example the least period that works.

### 5. Induction on the checking states

Make a new input graph. It has a vertex for each possible island word $u$, with checking fiber $\operatorname{im}E_u$. It also has a source and a sink, each with a singleton fiber. Discard a period table with an empty island image. Between $u,v$ put an edge for each gap description $g$ whose path connects the two loops. An output label on this edge is a triple
$$
(\beta,t,\alpha')\in H(u)\times\operatorname{Menu}(g)\times H(v).
$$
From a state in $\operatorname{im}E_u$ its checking map applies $\beta\,t\,\alpha' E_v$, ending in $\operatorname{im}E_v$ if defined. The source in place of $u$ uses the original initial state and omits $\beta$. The sink in place of $v$ omits $\alpha'E_v$ and requires the result to be accepting. Include a direct source-to-sink edge for a single gap with the correct endpoints. Empty gaps are allowed. These conventions also cover adjacent islands. Every fiber now has size at most $m-1$, including the singleton endpoints.

**Necessity.** Use the period table of the assumed witness. For each large gap class choose one representative so long that every nonoffered effect costs more than $J$. For each literal class use its word. There are finitely many choices to make. These representatives are used only to prove existence. Expand any path of the new graph by concatenating the representative gaps with $u^N$ at every island vertex it visits. The result is a legal old input because endpoints match. Thus the recursive call can quantify over every path of the new graph. Choose a fixed $N$ sufficiently large for all the island types. On the expanded guard $u^N$ the old answer differs from $G(u)^N$ at at most $J$ sites. It contains a run of enough whole correct copies to realize the chosen power $E_u$, leaving at least one copy on each side. For example, split the interior into $J+1$ disjoint chunks each of the required power length. At least one chunk is untouched. Use the earliest valid chunk. The left and right remaining parts have effects $\alpha_u,\beta_u\in H(u)$, since both have a positive number of copies.

A gap contributes its actual selected effect $t$, which belongs to its menu by the periodic estimate and the representative choice. On each edge emit the right effect of its left guard, the gap effect and the left effect of its right guard, with the boundary conventions above. The original successful run verifies this smaller path. Two occurrences of the same edge factor expand to identical input factors, including both endpoint guards when present. A difference in one of the resulting triples requires a difference in the corresponding old gap or guard output. Each guard enters at most two triples and each gap enters one. Thus the smaller answer has common-factor bound at most $2J$. This extracts a witness on *every* legal smaller path.

**Sufficiency.** Take the regular answer supplied by the induction hypothesis for this branch. Parse an arbitrary old path into islands and gaps by step 3 and run that answer on its edge word. Realize the requested gap effects as in step 4. On an actual island $u$, the preceding edge supplies $\alpha_u$ and the following edge supplies $\beta_u$. The effect $\alpha_u E_u\beta_u$ belongs to $H(u)^3=H(u)$. Put a fixed realizing output on the **single actual** $u$. Multiplying these effects shows that the original path succeeds. In particular, the check at a virtual state of smaller width survives contraction even if that state is never visited in the shortened island.

We verify common-factor consistency of this reconstruction. Restrict attention to two occurrences of the same old input interval. Discard bounded end margins larger than the marker radius plus $2k$. All islands wholly in the interior coincide. Between the first and last such islands the complete intervening gaps have identical descriptions. Their edge words are a common factor of the two macro paths. If its two answers differ on $b$ edges, at most $b$ of these gaps and $2b$ adjacent islands need be compared with different requests. An island costs at most $k$ disagreements. A literal gap costs at most the maximum literal length. On an identical large gap the two realizations differ by at most $2D'+2h$ since they follow the same periodic core. Where requests and the complete inputs agree, the deterministic realizations agree exactly. The two extreme islands themselves cost at most $2k$.

At either end, between the margin and the first common island, there is only a piece of one gap on each side apart from at most $k$ sites of a clipped island. If there is no whole island in the interior, at most one clipped island per end per word consumes another $2k$ sites per word. The remaining comparison is between pieces of a single gap in each word. A literal gap has bounded length. For two large gaps, remove their flanks from the comparison at a cost of at most $4h$. On the overlap of their cores either there are fewer than $k^2$ positions or the two periodic input continuations are the same in their aligned phases. In the latter case the table gives the same output continuation, by rotation consistency, and the cost is at most $2D'$. These bounds, with the recursive common-factor bound for $b$, are uniform over all paths and offsets.

All reconstructions used here have synchronous regular graphs. More explicitly, one can mark the unique parse on the input, guess the finitely many labels and types at token boundaries, and run the recursive graph automaton once per token. Finite automata check the gap types, costs, products and island realizations inside the marked pieces. Lexicographic choice in a fixed repair relation is regular by the usual smaller-word projection. Empty gaps contribute a finite boundary transition. Project away the guesses. The deterministic parse and the functionality of the recursive selector and realizations give a single output.

### 6. Termination of path synthesis

Each period table produces one smaller instance. The enumeration, the marker constants, the menus and the smaller automata are obtained from the current finite instance. The unknown $J$, the very long representatives in the necessity proof and the size of a possible selector enter no algorithmic cutoff. Return a regular selector from the first successful branch. If all branches fail, necessity excludes every bounded-common-factor witness. Step 2 is followed by step 5 in the same induction step. Only step 5 makes a recursive call, and its width strictly decreases. This proves the path theorem of step 1.

### 7. Returning to the Hamming metric of Q16

Determinize the given paired automaton. Its paired words act by transformations on its states; use these as the monoid $M$ and again write $H(w)$ for the set of effects possible on input $w$. Write $\mathcal A_j=\{H(w):w\in A^j\}$. This finite-valued sequence is effectively ultimately periodic since $\mathcal A_{j+1}=\{UV:U\in\mathcal A_j,V\in\mathcal A_1\}$.

For a trial block length $L\ge1$ test each residue $0\le r<L$ **separately**. The macro domain has one distinguished first edge from $\mathcal A_{L+r}$, followed by any number of ordinary edges from $\mathcal A_L$. On an edge with set $S$, choose a transformation $t\in S$. The product must take the initial state of the original automaton to acceptance. This is precisely a finite typed path problem. It tests the words of lengths $L+r,L+r+L,\ldots$. Words shorter than $L$ have finite domain and use any compatible choice.

If all residues pass for some $L$, split the input into these fixed blocks and use the path selector on their effect sets. On each actual block choose a fixed realization of the requested transformation. This gives a regular selector of $R$. One input substitution touches one block. The common prefix and common suffix of the remaining edge words each incur at most the bound from step 1 in changed macro answers. The changed block and those changed answers affect only boundedly many raw positions, since each block has length less than $2L$.

For the converse let $f$ be any regular stable Q16 selector. The padding lemma in section 2 gives a period $P$ such that changing a preceding context to *any* context of congruent length changes the aligned output on the retained suffix by a bounded amount. The symmetric statement holds for a following context. Consequently the same input factor occurring twice with congruent preceding lengths and congruent following lengths has bounded output discrepancy. Change each context in turn, using totality on the intermediate word. Take $L$ divisible by $P$. Within one fixed residue test, expand each typed letter to a fixed input representative of the designated length and record the effect on each block of the selected output of $f$. A common edge factor has identical raw representatives. If it includes a first edge, both occurrences start at the beginning. In the other case both preceding lengths are congruent to $r$ modulo $P$. Following lengths are multiples of $P$. Hence the raw discrepancy is bounded, and each different block effect requires at least one raw disagreement. This provides the witness required by the path theorem.

It is a finite test whether some $L$ passes. If $s,d$ are an onset and positive period of $\mathcal A_j$, then for $L\ge\max(s,d)$ the entire collection of residue tests depends only on $\mathcal A_L$ and the set of values in one period. Indeed $[L,2L-1]$ contains a whole period and lies in the periodic tail. Test the smaller positive lengths and one full period starting at $\max(1,s,d)$. On success the block construction gives the requested automaton. Proposition 4 computes a valid $K$ from it, including $K=0$ on an alphabet admitting no one-site edits. On failure the converse proves that no regular selector has any finite $K$. ∎

The bounds and obstruction can also be checked directly. The controls in the request have respective outcomes $K=1$ for copying binary words, impossibility for repeated parity (each one-bit flip changes all $n$ output sites), and $K=0$ for the relation permitting the constant $2^n$. They test the distinction between a supplied unstable selector and a relation for which every selector is unstable.

## 3. An unrestricted stable selector need not have a regular stable replacement

### Proposition 2

There is a total synchronous regular relation with a 1-Lipschitz selector, but without a synchronous regular selector having any finite Lipschitz constant.

### Construction

Take A = B = {0,1}, and let L = 0*1*. Set

$$
R(x)=
\begin{cases}
\{x\},&x\in L,\\
L\cap\{0,1\}^{|x|},&x\notin L.
\end{cases}
\tag{4}
$$

Equivalently,

$$
(x,y)\in R
\quad\Longleftrightarrow\quad
y\in L\ \land\ (x\notin L\ \lor\ x=y).
$$

This is synchronous regular: a finite automaton checks membership of each projected word in L and equality of the paired letters, and the displayed Boolean combination uses finite-state operations. It is total because 0^n belongs to L at every length n.

The sorting function

$$
s(x)=0^{\#_0(x)}1^{\#_1(x)}
\tag{5}
$$

is a selector. It fixes every word in L. Changing one input bit changes the number of zeros by one, so the two sorted outputs differ at exactly one position. Thus K = 1 works.

### Proof that no regular stable selector exists

Suppose f were a regular stable selector of (4). By Proposition 1, choose a common context bound C. Take n > C and write

$$
y=f(1^n0^n)\in 0^*1^*.
$$

Compare 1^n0^n with 0^{2n}. Their last n input letters agree. Since 0^{2n} is in L and must be fixed, (2) implies that the last n letters of y differ from 0^n in at most C positions. Because n > C, at least one of those last n letters is 0.

Compare 1^n0^n with 1^{2n}. Their first n input letters agree. Since 1^{2n} must be fixed, (3) implies that the first n letters of y differ from 1^n in at most C positions. At least one of those first n letters is therefore 1.

The word y consequently has a 1 preceding a 0. This contradicts y ∈ 0*1*. ∎

### Independent direct pumping proof

Suppose an m-state automaton recognizes the graph of a selector f with sensitivity K. Choose n > 2mK. For some t between 0 and 2n,

$$
f(1^n0^n)=0^t1^{2n-t}.
$$

If t ≤ n, an accepting path begins with the two constant-letter path segments

$$
(1,0)^t(1,1)^{n-t}
$$

and ends with (0,1)^n. Delete cycles separately from the first two segments, preserving their start and end states. Each remaining segment has fewer than m transitions. Keep the final n transitions unchanged.

The resulting accepted pair has input 1^s0^n with s < 2m, and output ending in 1^n. The input 0^{s+n} is fixed by f and differs in only s positions. Their outputs differ in at least n positions, contradicting (1), since n > Ks.

If t ≥ n, keep the initial segment (1,0)^n and delete cycles separately from the two remaining segments

$$
(0,0)^{t-n}(0,1)^{2n-t}.
$$

The resulting accepted pair has input 1^n0^s with s < 2m, and output beginning in 0^n. Compare with 1^{n+s}, which f fixes. Again the input distance is s and the output distance is at least n > Ks. This exhausts the possibilities. ∎

**Consequence.** Even if every finite-length instance admits a 1-Lipschitz choice, and these choices collectively define a total 1-Lipschitz function, regularity cannot be inferred. Any approach through unrestricted metric selection needs an additional regularity argument; (4) disproves the unrestricted implication.

## 4. Pairwise compatible choices do not imply one coherent selector

### Proposition 3

There is a total synchronous regular relation for which every two same-length fibers intersect, yet no selector has finite sensitivity.

### Construction and proof

Let A = B = {0,1,2}. Put

$$
R(\varepsilon)=\{\varepsilon\},\qquad
R(x)=\{c^{|x|}:c\in\{0,1,2\},\ c\ne x_1\}
\quad (|x|>0).
\tag{6}
$$

A finite automaton stores the first input letter and the chosen output letter, checks that they differ, and checks that all subsequent output letters equal the chosen letter. The relation is therefore synchronous regular and total.

Each positive-length fiber excludes exactly one of the three constant words. Every two fibers intersect. In particular, for every neighboring input pair x,x',

$$
\min_{y\in R(x),\,y'\in R(x')}d_H(y,y')=0.
$$

Suppose a selector had sensitivity K. Choose n > K and any word w of length n − 1. The three inputs 0w, 1w and 2w are pairwise at Hamming distance one. Their selected outputs are constant words; two distinct such words have distance n > K. The three selected outputs must therefore be equal.

But

$$
R(0w)\cap R(1w)\cap R(2w)=\varnothing.
$$

This is a contradiction. Regularity of the selector was never used. ∎

The distinction is quantifier order. Independent choices for each pair,

$$
\forall x,x'\ \exists y\in R(x)\ \exists y'\in R(x'),
$$

need not arise from one choice y = f(x) for each input.

## 5. Positive instances are semidecidable

The following strengthens the supplied-selector observation by giving an explicit bound and an unbounded positive search. It does not decide negative instances.

### Proposition 4

For an epsilon-free m-state automaton G recognizing a total synchronous regular function f, whether some finite sensitivity constant exists is decidable. If one exists, then

$$
K\le 2m^2-1.
\tag{7}
$$

The least possible K is also computable, with K = 0 if no input pair differs at one position.

### Proof

Form a weighted directed graph with states

$$
Q_G\times Q_G\times\{0,1\}.
$$

The first two coordinates follow two runs of G. The last coordinate records the number of input disagreements so far. Reject a transition that would create a second disagreement. A paired transition reading (a,b) and (a',b') has weight 1 if b ≠ b', and weight 0 otherwise.

Initial states have mismatch coordinate 0. Accepting states have both G states accepting and mismatch coordinate 1. Accepted path weights are exactly the output Hamming distances for one-substitution input pairs.

Retain only states reachable from an initial state and from which an accepting state is reachable. Accepted path weights are unbounded exactly when this retained graph has a directed cycle of positive weight.

If such a cycle exists, repeat it arbitrarily many times between fixed paths from an initial state and to an accepting state. The mismatch coordinate is constant along every cycle, so repetition still leaves exactly one input disagreement.

If no such cycle exists, all cycles have weight zero. Delete repeated-state path segments from any accepting path. Its weight is unchanged, and the remaining simple path has at most 2m² − 1 edges. This proves (7).

For the exact maximum, contract strongly connected components. Every transition within one of them has weight zero: a positive transition would lie on a positive cycle. The resulting directed acyclic graph has a computable maximum-weight path from an initial component to an accepting component. ∎

### Semidecision procedure

Enumerate all finite automata G over A × B. For each candidate, decide:

1. **Totality:** its projection onto A accepts A*.
2. **Functionality:** a two-run product with equal input letters cannot accept two outputs differing at any position.
3. **Inclusion:** the language of G minus R is empty.
4. **Bounded sensitivity:** apply Proposition 4.

All four tests terminate. On success, return G and the computed bound.

Every positive instance eventually succeeds because some finite automaton recognizes its desired selector. On a negative instance, this enumeration need not halt.

A prescribed state budget makes the enumeration finite. The negative decision without a state budget comes from the general synthesis theorem above.

## 6. The special case K = 0 is decidable

### Proposition 5

It is decidable whether R has a regular selector with sensitivity zero, and such a selector can be constructed whenever one exists.

### Proof

The Hamming graph on A^n is connected. A zero-sensitivity selector is consequently constant on A^n: for each n it chooses a single word y_n accepted with every x ∈ A^n.

Define

$$
C=\{y\in B^*: \forall x\in A^{|y|},\ (x,y)\in R\}.
$$

This is regular. Its complement is the B-projection of the complement of R within (A × B)*. Complement and projection are effective finite-automaton operations.

A zero-sensitivity selector exists exactly when C has a word of every length. Map every letter of B to one fixed unary letter. The resulting unary regular language is the set of lengths realized by C. Equality of this language with the full unary language is decidable.

If all lengths occur, order B and select the lexicographically least member of C at each length. The set of these selected words is regular: remove a candidate y whenever a same-length smaller word y' is in C, using a synchronous comparison automaton and projection. Pair the selected word of length n with every input in A^n. This gives a total synchronous regular selector with K = 0. ∎

## 7. Bounded repair of a supplied reference function is decidable

### Proposition 6

Let g be a supplied total synchronous regular function. It is decidable whether

$$
\exists C\in\mathbb N\ \forall x\in A^*\ \exists y\in R(x):
d_H(g(x),y)\le C.
\tag{8}
$$

If (8) holds, one can construct such a C and a synchronous regular selector f of R satisfying

$$
\forall x:\ d_H(f(x),g(x))\le C.
\tag{9}
$$

If g has sensitivity K_g, then f has sensitivity at most K_g + 2C.

### Proof

Build a nondeterministic distance automaton over A. Its states are pairs consisting of a state of an automaton for R and a state of an automaton for graph(g). On reading a, choose transitions labeled (a,b) in the first automaton and (a,c) in the second. Assign this paired transition cost 0 if b = c and cost 1 otherwise. Initial and accepting states are the corresponding products.

For each input x, the minimum cost of an accepting run is exactly

$$
v(x)=\min_{y\in R(x)}d_H(g(x),y).
$$

Totality of R and g guarantees an accepting run for every x. Functionality of g guarantees that its accepting runs all produce the same comparison word g(x).

Condition (8) is limitedness of this distance automaton. Limitedness is decidable: ordinary distance automata are the subclass identified in Section 2.3 of Daniel Kirsten, *Distance Desert Automata and the Star Height Problem*, and Theorem 2.2 applies to them. [Primary paper, RAIRO 39 (2005), 455–509](https://www.numdam.org/item/10.1051/ita:2005027.pdf).

If limitedness holds, enumerate C = 0,1,2,... and construct

$$
R_C=\{(x,y)\in R:d_H(g(x),y)\le C\}.
$$

This relation is synchronous regular: use the two supplied automata and a disagreement counter bounded by C. Decide totality by projection and universality. The enumeration terminates because (8) holds. Choose the lexicographically least output in each fiber of the first total R_C. Ordinary regular uniformization gives a regular f satisfying (9).

For neighboring inputs x,x',

$$
\begin{aligned}
d_H(f(x),f(x'))
&\le d_H(f(x),g(x))
   +d_H(g(x),g(x'))
   +d_H(g(x'),f(x'))\\
&\le C+K_g+C.
\end{aligned}
$$

This proves the claimed sensitivity bound. ∎

More generally, bounded sensitivity is invariant under uniformly bounded pointwise Hamming distance: the same triangle inequality applies in either direction. Thus an unstable reference cannot be uniformly close to any stable function.

Proposition 6 decides a genuinely unbounded repair question, including its negative instances. It does not select the reference g from R. Enumerating stable references merely gives another positive semidecision procedure.

## 8. Uniformly bounded fiber diameter gives a complete decision

### Proposition 7

It is decidable whether

$$
D=\sup_{x\in A^*}\ \max_{y,z\in R(x)}d_H(y,z)
\tag{10}
$$

is finite. On relations for which it is finite, Q16 is decidable and a regular stable selector can be constructed whenever one exists. In this subclass, allowing nonregular selectors does not change the answer.

### Proof

Run two copies of the supplied relation automaton on identical input letters, charging one for each output disagreement. All accepting path weights are bounded exactly when the useful product graph has no positive-weight cycle, by the argument of Proposition 4. This decides finiteness of D and computes D when finite.

Construct any regular selector h of R. Every other selector f satisfies

$$
d_H(f(x),h(x))\le D
\quad\text{for every }x.
$$

If any selector f has sensitivity K, then h has sensitivity at most K + 2D. Conversely, if h is stable, it is a solution itself. Consequently, Proposition 4 applied to h is a complete decision in this subclass. ∎

## 9. Constant-word outputs admit an exact optimal-bound computation

### Proposition 8

Suppose every permitted output has the form c^|x| for a letter c in B. Define

$$
U_c=\{n:\forall x\in A^n,\ (x,c^n)\in R\},
\qquad
E=\mathbb N\setminus\bigcup_{c\in B}U_c.
\tag{11}
$$

Then R has a stable selector if and only if E is finite. When E is finite, a regular stable selector can be constructed, and its least possible sensitivity is

$$
K_{\min}=\max E,
\qquad \max\varnothing:=0.
\tag{12}
$$

Both finiteness of E and the value in (12) are effectively computable.

### Proof

If n belongs to E, no constant word is permitted for every input of length n. Hence every selector takes at least two distinct values on A^n. Connectivity of the Hamming graph gives an adjacent input pair where its values differ. Distinct constant words of length n have Hamming distance exactly n, so every sensitivity bound must be at least n. In particular, an infinite E rules out every finite bound.

For sufficiency, choose a common permitted letter at each length outside E, using a fixed priority order on B. At each of the finitely many lengths in E, use any permitted selector. Output distances are zero outside E and at most n at an exceptional length n. This achieves (12).

For effectivity, the language

$$
V_c=\{x\in A^*:(x,c^{|x|})\notin R\}
$$

is regular. Projecting V_c to the unary length alphabet gives the lengths not in U_c. Complement and finite union therefore construct an epsilon-free unary automaton for E. Finiteness is decided by checking whether a useful accepting path can traverse a cycle. Return K_min = 0 if E is empty. Otherwise, if E is finite, its largest element is computed by a longest-path computation in the useful acyclic graph.

The priority choice outside E depends on a unary regular length predicate. The exceptional part has finite domain and therefore a regular graph. Their union is a total regular selector achieving (12). At length zero, totality ensures E does not contain zero; every c^0 denotes the same empty word. ∎

This subsumes the obstruction in Proposition 3. The permission sets in that example have no common letter at any positive length, so E is infinite.

## 10. Finite-valued relations give a stronger context lemma

### Proposition 9

Suppose R is k-valued, meaning that every fiber has at most k outputs, and an epsilon-free m-state automaton recognizes R. Every selector f of R with sensitivity K, whether regular or not, satisfies both context bounds (2) and (3) with

$$
C=K(km-1).
\tag{13}
$$

### Proof

Fix an input suffix z. For each reachable state q, fix one initial-to-q path labeled (u,v). At most k different output suffixes t can be accepted from q on input z: otherwise the concatenations (uz,vt) would give more than k different outputs for the single input uz.

Every output suffix on input z appearing in R is accepted from some reachable state. Thus at most km distinct such output suffixes appear, even when their preceding input prefixes vary arbitrarily.

For any fixed prefix length, the selector's suffix values form a connected image of the prefix Hamming graph, with at most km vertices and edge distances at most K. A shortest path has at most km − 1 edges, giving the suffix bound.

For the prefix bound, fix an input prefix z. For each coaccessible state q, fix one accepting continuation. There can be at most k different output prefixes on z reaching q, since concatenating that one continuation would otherwise give more than k outputs for one input. Apply the same connected-image argument. ∎

The context bound alone gives no bound on K. Section 14 decides regular synthesis for this class as part of the polynomial-growth case.

## 11. Exact reformulation as a regular subrelation problem

### Proposition 10

Q16 has a positive answer on R if and only if there are a total synchronous regular subrelation S ⊆ R and a finite K such that

$$
\forall x,x'\ (d_H(x,x')=1
\Longrightarrow
\forall y\in S(x)\ \forall y'\in S(x'):
d_H(y,y')\le K).
\tag{14}
$$

### Proof

For the forward implication, take S = graph(f). For the reverse implication, take the ordinary lexicographically least regular selector of S. Its selected outputs satisfy (14), so it has sensitivity at most K and also selects from R. ∎

This removes functionality from the unknown language at the cost of universal output quantifiers. It does not permit choices that depend on an input pair.

In particular, build the distance automaton over A × A whose runs choose y ∈ R(x), y' ∈ R(x') for an adjacent input pair and count their output disagreements. Test limitedness over the regular language L_1 of paired inputs with exactly one input disagreement. Totality of R ensures that every word of L_1 has an accepting run. Limitedness decides the weaker statement

$$
\exists K\ \forall x,x'\ (d_H(x,x')=1
\Longrightarrow
\exists y\in R(x)\ \exists y'\in R(x'):
d_H(y,y')\le K).
\tag{15}
$$

Proposition 3 satisfies (15) with K = 0 but has no stable selector. Therefore (15) cannot replace (14).

The game formulation of limitedness does not remove this gap. Proposition 2.4 and its proof in Mikołaj Bojańczyk, *Star Height via Games*, equate limitedness with existence of a finite-memory strategy retaining bounded runs. Instantiate its supplied regular language with L = L_1. On the paired automaton, that strategy sees the input alphabet A × A, so its transition choices may depend on both inputs. [Primary paper, Proposition 2.4 and its proof](https://www.labri.fr/perso/anca/Games/Bib/bojanczyk-limitedness.pdf).

Q16 instead needs retained pairs to arise from the independent choices permitted by one S: the relevant quadruples must be all

$$
\{(x,y,x',y'):(x,y)\in S,\ (x',y')\in S,
d_H(x,x')=1\}.
$$

Neither ordinary limitedness nor its stated game formulation imposes that requirement.

## 12. Relation state plus a position clock is not a complete policy class

The following example rules out one proposed finite normalization. It does not rule out a more substantial computable state bound.

Take A = B = {0,1}. A three-state automaton has initial state q0, all states accepting, and exactly these transitions:

| State | Input | Permitted output and next state |
|---|---|---|
| q0 | 0 | 1 → q0 |
| q0 | 1 | 1 → q2 |
| q1 | 0 | 1 → q1 |
| q1 | 1 | 0 → q1; 1 → q2 |
| q2 | 0 | 0 → q2; 1 → q0 |
| q2 | 1 | 0 → q1 |

Each state has an outgoing transition for every input letter, so the relation is total. Moreover, every input suffix is feasible from every state; suffix-feasibility subsets supply no additional distinction.

The function

$$
f(x)_i=
\begin{cases}
0,&i>1\text{ and }x_{i-1}=x_i=1,\\
1,&\text{otherwise}
\end{cases}
\tag{16}
$$

is an accepted regular selector. To check acceptance, follow the unique transition carrying the output prescribed by (16). Inductively, being in q0 implies that the prefix is empty or ends in 0, and being in q2 implies that it ends in 1. Thus from q0 the prescribed output is always 1; from q2 it is 1 on input 0 and 0 on input 1. These are allowed and preserve the stated implications. From q1, input 0 prescribes the allowed output 1, while either prescribed output on input 1 is allowed; output 1 leads to q2 and output 0 stays in q1. This proves that every input has the prescribed accepting path.

The graph of (16) is regular because an automaton can retain the previous input letter. An edit affects at most positions i and i + 1, so K = 2 works.

Now consider a deterministic policy that chooses an allowed transition using only the relation state, current input letter, and input position modulo a fixed period p. Write α_t for its chosen output at (q1,1) and β_t for its chosen output at (q2,0), where t is a clock phase. These are the only choices.

At every prefix length n ≥ 2, the inputs 0^(n−1)1 and 0^(n−2)11 reach q2 and q1 respectively, regardless of the policy. They differ at one position and have the same clock phase. Call this unordered state pair B = {q2,q1}, and write A = {q0,q1}.

The paired transition behavior on an unchanged continuation is:

| Pair | Input and policy condition | Next pair | Output disagreement |
|---|---|---|---|
| A | 0 | A | 0 |
| A | 1 with α_t = 0 | B | 1 |
| B | 0 with β_t = 0 | B | 1 |
| B | 0 with β_t = 1 | A | 0 |
| B | 1 with α_t = 1 | B, with states exchanged | 1 |

If every α_t is 1, use a continuation of all 1s from B. It produces an output disagreement at every position. If some α_t is 0 and every β_t is 0, use all 0s from B instead.

In the remaining case, some α phase is 0 and some β phase is 1. From B, read 0s until a β phase equal to 1 returns to A. From A, read 0s until a phase with α_t = 0, then read 1. This returns to B and produces a disagreement. Periodicity guarantees that each wait is finite. Repeat arbitrarily many times.

All states accept, so every finite prefix of these paired runs gives an accepted input pair differing in exactly the original one position. Its output distance is unbounded. No policy in this class is stable, although (16) is stable. ∎

The previous-input memory in (16) is a concrete reason that merely enumerating policies on the supplied relation states and a position clock is incomplete.

## 13. Why the checked published results do not decide Q16

### 13.1 Supplied-transducer robustness

Henzinger, Otop and Samanta, *Lipschitz Robustness of Finite-state Transducers*, FSTTCS 2014, Theorem 7, decides robustness for a **supplied** synchronized functional transducer and a supplied bound under the paper's assumptions. Functional letter-to-letter transducers include the selector class required here.

The theorem does not existentially synthesize a selector from R. Its nondeterministic results instead compare sets of outputs. The paper's conclusion identifies robust-transducer synthesis as future work.

[Primary paper, including Theorem 7 and the conclusion](https://drops.dagstuhl.de/storage/00lipics/lipics-vol029-fsttcs2014/LIPIcs.FSTTCS.2014.431/LIPIcs.FSTTCS.2014.431.pdf).

### 13.2 Approximate sequential uniformization

Filiot, Jecker, Madnani and Sunny, *Approximate Problems for Finite Transducers*, ICALP 2025, Definition 5.7 asks for a sequential function uniformly close to some selector. That differs from requiring a selector itself to be Lipschitz across different inputs.

Their Theorem 5.8 concerns the Levenshtein family. Section 6 explicitly leaves Hamming approximate uniformization as future work and states that the proof does not extend to the letter-to-letter setting. Neither its negative result nor that separate open question settles Q16.

[Primary paper, Definition 5.7, Theorem 5.8 and Section 6](https://drops.dagstuhl.de/storage/00lipics/lipics-vol334-icalp2025/html/LIPIcs.ICALP.2025.155/LIPIcs.ICALP.2025.155.html).

### 13.3 Hamming comparison of supplied transducers

Dartois, Héam, Jecker and Vescovo, *Hamming Distance Between Finite Transducers*, MFCS 2026, studies bounded comparison and deviation of supplied transducers. Its comparison universally quantifies over pairs of outputs for the same input.

For a supplied f, the synchronous regular relation

$$
\{(f(x),f(x')):d_H(x,x')=1\}
$$

reduces sensitivity verification to bounded deviation. This still leaves f to be synthesized. The paper's conclusion discusses approximate synthesis as a future direction.

[Primary paper, Section 1 and Section 6](https://drops.dagstuhl.de/storage/00lipics/lipics-vol386-mfcs2026/html/LIPIcs.MFCS.2026.47/LIPIcs.MFCS.2026.47.html).

## 14. Polynomially many displays per input

**Theorem.** There is an algorithm for Q16 on every total relation satisfying
$\max_{x\in A^n}|R(x)|\le p(n)$ for some polynomial $p$. The hypothesis is decidable. Neither the polynomial nor a bound on the selector or its sensitivity is an input.

### A finite family of reference functions

Determinize the automaton over paired letters, trim it, then forget output labels while retaining the identities of parallel edges. Denote this input automaton by $D$, with $m$ states. Its accepting paths on $x$ are in bijection with $R(x)$. Two different paths on one word between states in the same strongly connected component would give two different cycles with the same input label by appending a fixed return. Repeating these cycles between an accessible prefix and an accepting suffix gives exponential fiber growth. Conversely, in the absence of such paths, a run is determined by its endpoints and its list of intercomponent edges and their positions. There are at most $m-1$ such edges, giving polynomial growth. The two-path condition is a finite synchronous product test with an edge-disagreement flag. This also proves the claimed test for the hypothesis. [Allauzen, Mohri and Rastogi, ambiguity of finite automata](https://cs.nyu.edu/~mohri/pub/namb.pdf)

Form $E$ by keeping only edges within components of $D$, with **every** state initial and final. Each ordered pair of states supports at most one path on any given input. Every word $x\ne\varepsilon$ labels some path in $E$, since an accepting run on $x^{m+1}$ contains a complete copy of $x$ within one component. The empty word labels an empty path.

If a stable regular selector $f$ exists, take its constants $P,H$ from the padding lemma of section 2. Its output on every $x$ lies within $D_0=2H$ of an output of $E$ on $x$. Indeed, run $D$ on the pair selected by $f$ on $x^{1+mP}$. Among the copies with zero-based indices $0,P,\ldots,mP$, at least one lies in a single component. Both surrounding lengths are multiples of $P$. The padding lemma proves the assertion.

For each input word $v$ let $T_v$ be the path-count matrix of $E$, using **ordinary integer multiplication**. The entries are zero or one and every word has a path, so these matrices form a computable finite monoid of nonzero matrices. Choose a nonempty word of minimum matrix rank over the rationals and take a positive power $w$ giving an idempotent $e=T_w$. Rank cannot increase on taking powers, so $e$ has the same minimum rank $r\ge1$. The identity matrix has maximum rank and cannot lower this minimum.

Write $C=\{c:e_{cc}=1\}$. An idempotent has trace equal to rank, so $|C|=r$. For distinct $c,d\in C$, the $c$ and $d$ summands in $(e^2)_{cd}$ give $e_{cd}\ge2e_{cd}$, hence $e[C,C]=I$. Write $L=e[:,C]$, $J=e[C,:]$. These columns are a basis of the column space, and restricting them to $C$ gives the identity, whence $e=LJ$ and $JL=I$.

For any $x$ put $U_x=JT_xL$. Since $eT_xe=LU_xJ$ has rank $r$, $U_x$ is invertible. These nonnegative integer matrices form a finite multiplicatively closed set, by $U_xU_y=U_{xwy}$. Each has a nonnegative integer inverse given by a power of itself. Consequently each permutes the standard basis (an invertible map of the additive monoid of nonnegative integer vectors permutes its indecomposable nonzero elements). From every $c\in C$ there is exactly one path on $wxw$ ending in $C$, since its central-to-central path-count matrix is $U_x$. Define $h_c(x)$ as the output on its middle $x$ segment. This constructs a total synchronous regular function by absorbing the two fixed guards into the initial and final conditions of the automaton.

We next choose one guard $W$ whose loops distinguish all the different functions $h_c$. For each pair with unequal functions find a word $x$ where they disagree by the synchronous product test. Put $t=wxw$ and take $t^k$ with $k$ the order of $U_x$. Its matrix is $LU_x^kJ=e$. Its unique loops based at the two central states emit different words, since their first $t$ segments differ on $x$. Concatenate $w$ and all these test words to make $W$. Each factor has matrix $e$, and the concatenation of their respective central loops is the unique loop on $W$ at that state. Thus $T_W=e$, with distinct loop outputs whenever the corresponding functions differ. Using $W$ in place of $w$ around $x$ gives the same $h_c(x)$. Indeed the counts of paths using each possible entry and exit of the middle segment depend only on $e,T_x,e$, and the unique successful middle path is unchanged.

Take $N$ divisible by $P$ with $N-2>H+2D_0$. For every $x$ take an $E$-path within $D_0$ of $f(W^NxW^N)$. At each internal boundary of two adjacent $W$ blocks its state belongs to $C$, because in $e^2=e=LJ$ the paths through $C$ exhaust the count for every pair of endpoints. Consecutive such boundary states on the left agree since $e[C,C]=I$. Thus the $N-2$ interior copies of $W$ on the left emit the loop of one state $c$, and the middle segment emits $h_c(x)$ by the guarded-path property. For any two inputs of the same length, the selected outputs on the common left guard differ in at most $H$ sites. The two approximating paths therefore differ there in at most $H+2D_0$ sites. Distinct functions would have incurred at least one disagreement on each of the $N-2$ interior loops. Hence one reference function serves **all inputs at each length**. By the padding bound its distance to $f(x)$ is at most $D_0+2H$ there.

### Deciding and synthesizing the lengthwise choice

The finite family just computed need not consist of stable selectors. For a reference $h_c$ at length $n$, let $a_c(n)$ be the largest, over inputs $x$ at that length, of the distance from $h_c(x)$ to the closest member of $R(x)$. Let $b_c(n)$ be the maximum one-edit output distance of $h_c$ at that length, taking zero for an empty maximum. The criterion is

$$
\sup_n\min_{c\in C}\max\{a_c(n),b_c(n)\}<\infty.
$$

Necessity follows from the uniform approximation just proved and the triangle inequality. For sufficiency, given a bound $d$, choose a good $c$ at each length and a compatible output within $d$ of its value. The resulting sensitivity is at most $3d$.

For effectivity, a word in a regular test language carries one independent track per $c$, all of the same length. A track supplies either a repair test (an arbitrary input) or a sensitivity test (two inputs with exactly one substitution). A distance automaton checks validity of all tracks, guesses one index $c$, and charges only for its test. For a repair test the minimum cost is the distance to $R(x)$ as in Proposition 6. For a sensitivity test the two copies of the functional graph yield the exact disagreement count. The empty length can be handled separately with cost zero. For fixed positive length the maximum cost over test tuples is exactly the minimum in the display. Each individual worst test can be supplied simultaneously, and any tuple costs at most this minimum. Apply distance-automaton limitedness from Proposition 6. On a positive answer enumerate $d$ until the threshold holds. For each $c$ its good lengths form a unary regular language by complementing the length projection of its failing tests at that fixed threshold. Choose the first good index by these predicates and apply lexicographic uniformization to its bounded repair relation. This returns a graph automaton and the bound $3d$. ∎

The endpoint uniqueness inside components is essential to this argument. Two cycles with the same input and different displays make the path-count matrices of their powers unbounded. Boolean multiplication records reachability but loses the counts used to extract the functions $h_c$.

## 15. Extending a partial display rule

Let $g:D\to B^*$ have a synchronous regular graph with regular domain $D\subseteq A^*$. On $D$ require its exact value. Outside $D$ allow every output. For this total relation Q16 has the following criterion.

**Theorem.** A stable regular extension exists exactly when a finite $H$ bounds the output disagreements on every aligned interval where two equal-length members of $D$ agree. The criterion is decidable and constructs an extension.

Necessity follows from Corollary 1 applied to the extension. To test it, take two copies of the graph of $g$ and mark a single common interval with three phases (before, during, after). During the interval require equal input letters and charge one for unequal output letters. Otherwise allow arbitrary letters and charge zero. The useful positive-cycle test of Proposition 4 computes $H$ or detects unbounded cost.

Fix an $m$-state automaton for $D$, with $m\ge1$, and an input $x$ of length $n$. Call a nonempty interval viable if some member of $D\cap A^n$ agrees with $x$ there. For each inclusion-maximal viable interval $I$ use the lexicographically first such completion $v_I$. At each covered site use $g(v_I)$ at that site for the covering maximal interval with earliest start. At an uncovered site use a fixed letter. On $D$ the whole word is the unique maximal interval and is its own completion, so this extends $g$. The rule has a synchronous regular graph. On a marked input position, interval endpoints can be guessed, and viability is a regular completion test. Maximality, earliest start and lexicographic minimality each exclude the existence of a competing witness by complement and projection. Check the chosen output letter against the graph of $g$, and exclude paired words having any incorrectly labeled position.

At most $m$ maximal viable intervals cover any site $t$. For each take a witnessing run and its state just before $t$. For two distinct maximal intervals covering $t$, the earlier start has the earlier end. If the states agreed, joining the earlier run's prefix to the later run's suffix would witness viability of their union, contradicting maximality.

Change $x$ at one site $p$. Write $T=\{p-1,p,p+1\}\cap[1,n]$, and call a maximal interval special when it meets $T$. A maximal interval disjoint from $T$ stays maximal in the other word. Indeed a newly viable strict superset must contain $p$, and restricting it to the side of $p$ containing the old interval would already have given a viable strict superset before the edit. Such a shared interval has the same completion. If both chosen intervals at a site are nonspecial, they coincide by the common priority order. Singleton viability can change only at $p$, so an uncovered site away from $p$ is uncovered in both words.

There are at most $3m$ special intervals per word. For a fixed special interval $I$ in one word, any maximal interval $J$ of the other word intersecting $I$ contains $p$ or an endpoint of $I$. Otherwise it lies strictly inside $I$ on one side of the edit. Toward the outer endpoint on that side it can be extended within the unchanged part of $I$, contradicting maximality (if $p\notin I$, the whole of $I$ is available). Thus there are at most $3m$ possibilities for $J$. Counting both orders, at most $18m^2$ pairs of chosen intervals can contribute differences. Their two completions agree on the intersection except possibly at $p$. Each of the at most two pieces away from $p$ costs at most $H$ by the hypothesis. This gives the uniform sensitivity bound $36m^2H+1$, including the edited site once. ∎

The freedom to use the interval rule on $A^*\setminus D$ is used in sufficiency. For instance, requiring the output there to belong to $0^*1^*$ in Proposition 2 adds a global compatibility constraint. The same forced identity map on $D=0^*1^*$ has interval disagreement zero and extends to the identity if all other displays are permitted.
