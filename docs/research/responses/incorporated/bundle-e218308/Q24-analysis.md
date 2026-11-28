# Q24-request-01 · Bounded disk explanations are equivalent to near unanimity

**Answer.** There is a total decision procedure. A finite ordered library on a finite nonempty domain has a uniform disk pin bound if and only if it has a near-unanimity polymorphism. More precisely, for every $k\ge 2$, budget $k$ works in the disk if and only if there is a preserving operation of arity $k+1$ satisfying the near-unanimity identities. Thus on a domain of size at least two the sharp disk and unrestricted budgets coincide, including when they are infinite.

An $m$-ary near-unanimity operation returns $a$ whenever at least $m-1$ of its arguments equal $a$. Preservation means that applying the operation columnwise to any $m$ rows returns another row of the same table.

The planar step is a test for eliminating **all occurrences of one existential variable at once**. Cut those occurrences apart. If a tree of copies passes the usual test of support at every port but a single common value is impossible, the same library admits arbitrarily large pin conflicts. The proof allows other terminals between any two occurrences. This is what permits variable elimination in unrestricted formulas without a crossover gadget.

## 1. A tree lemma about a common value

Let $C$ be a finite nonempty set, $q\ge 1$, and
$$
F\subseteq U\subseteq C^q .
$$
Call $U$ the free table and $F$ the frozen table. Assume that $U$ contains every constant tuple, and $F$ projects onto $C$ at each position (is *subdirect*). An occurrence of $U$ can receive a request to restrict it to $F$. A variable can receive a request to fix its value. In a disk realization, each such request gets a separate terminal on an equality branch. The underlying incidence graph is a tree or forest. Each constraint keeps its numbered positions.

**Tree lemma.** If $F$ has no constant tuple, then for every $K$ there is a finite forest with a list of requests such that all requests together are infeasible and every sublist of at most $K$ is feasible.

Here and below a variable may have arbitrarily many incident constraints. No variable occupies two positions of a single constraint in these forests. The proof uses permanently imposed conditions in intermediate constructions. They are ordinary requests in the final instance by the following substitution argument.

*Substitution.* A box may stand for a forest with distinct exposed variables. Its free table is computed with its permanent requests imposed. Freezing the box imposes a further group of requests inside it. In a forest of such boxes, substitute independent copies and put every permanent request on the final list. If the abstract list is infeasible, so is the full expanded list. Any $K$ expanded requests touch at most $K$ nonpermanent groups. Satisfy those entire groups and **all** permanent requests. The solutions inside the substituted boxes agree at their prescribed interfaces, giving a solution for the selected requests. The expansion is still a forest because replacing a vertex of a tree by a forest attached once at each incident edge cannot form a cycle. Equality branching is understood as a variable vertex. In particular, this argument counts the pins implementing unary guards in the same budget as all other pins.

### 1.1. Root guards and supports

A rooted forest with fixed requests describes the set of possible values at its root. Such a set can serve as a unary guard by attachment at that one variable. For a guarded nonempty $B\subseteq C$ define
$$
B_0=B,\qquad B_{n+1}=\bigcap_{i=1}^{q}\pi_i(F\cap B_n^q).
$$
This descending sequence stabilizes in at most $|C|$ steps. Its limit $S$ contains every subdirect support in $B$. Indeed, any subdirect support in $B$ survives every step, and any nonempty fixed point is such a support.

Each step has a rooted tree description. Require the root to belong to $B_n$. For each $i$, attach a fresh $F$-box at position $i$ and an independent $B_n$-guard at each other position. The resulting root set is exactly $B_{n+1}$. In particular $S$ is a guard when nonempty. If $S$ is empty, there is a finite tree of $F$-boxes that admits no assignment with all its variables in $B$. To see this, carry out the same construction with $B$ as an abstract unary test, then forget those tests. Requiring all variables to lie in $B$ reinstates every test. This last tree uses only $F$-boxes, with the restrictions to $B$ to be supplied by its use.

### 1.2. When every pair of ports mixes in the free table

Suppose that for all distinct positions $i,j$ the directed binary projection $E_{ij}=\pi_{ij}U$ is strongly connected on $C$. Each projection contains the diagonal. A path of at least $|C|-1$ free boxes therefore permits **any prescribed pair** of endpoint values, even if its ordered pair of positions changes at each step. Indeed, the next projection contains the current set of reachable values and strictly enlarges it whenever it is a nonempty proper subset. Choose witnessing rows along the path. A hanging tree of free boxes can be filled from one given value by constant rows.

We construct trees whose outer values force one root value. In the finite structure with sole relation $F$, a color $a$ can be folded onto a different color $b$ if changing any one occurrence of $a$ to $b$ in any row always produces a row. In this case the map replacing $a$ by $b$ is a retraction onto the induced table on the other colors: replace the occurrences one at a time. Repeat on the induced tables until no such fold remains. Let $S$ be the surviving set and $h:C\to S$ the composite retraction. The induced table $F\cap S^q$ is still subdirect, by applying $h$ to original rows witnessing each projection. It contains no constant tuple, so $|S|\ge2$. The argument below uses $S$ to choose leaf values and to prove rigidity. It does not require a guard for $S$. The use of folds and labeled trees is related to the dismantling argument of Briceño, Bulatov, Dalmau and Larose. [Dismantlability, connectedness, and mixing in relational structures](https://arxiv.org/abs/1901.04398)

For each $a\in S$ build a rooted tree of any prescribed depth $N$, measured in boxes, with a specified satisfying assignment having root $a$. With every box frozen and the outer leaves pinned to their specified values, every $S$-valued solution has root $a$. At depth zero pin the root to $a$. At positive depth, for each $b\in S\setminus\{a\}$ choose a row and a position with entry $a$ for which replacement by $b$ fails in the induced table. Use the distinguished position at the root and attach the depth-$N-1$ trees for the specified colors of its other positions. These copies are independent. Induction forces the other positions, excluding every $b\ne a$. Here $q\ge2$, since unary subdirect $F$ cannot lack a constant tuple.

Request also root value $b\in S\setminus\{a\}$. The full requests are infeasible even over $C$: applying $h$ to any solution would preserve all the requested values and contradict rigidity. Conversely, there is a full $F$-assignment with root $b$ when the leaf requests are ignored. Assign from the root outward using subdirectness.

We verify sparse feasibility. Select at most $K$ requests and mark the corresponding boxes or variables. Take the minimal subtree of the incidence tree joining these marks and the root. It has at most $K+1$ leaves and at most $K+1$ vertices of degree at least three. At sufficiently large $N$ there is a band of $|C|$ consecutive box layers, strictly between root and leaves, containing no marked vertex and no branching vertex of this subtree, including at the ends of the band. For example, choose $N=(2K+6)(|C|+3)$. One can fit $2K+3$ disjoint candidate bands with a spare layer between them, and there are at most $2K+2$ exceptional vertices counting the root. Within the band the active subtree is a union of disjoint paths from its inner to its outer edge: away from the root a path can end only at a mark or a branching vertex. The band endpoints can be taken at variable levels.

Work first on the minimal marked subtree. On its inner side use an $F$-assignment with root $b$. On its outer side use the specified leaf-matching assignment. These assignments meet all the selected requests on their respective sides. On each active path interpolate between its two assigned endpoint values using the free projections. Keep the entire chosen row of each box on that subtree. Each hanging branch starts at one assigned value and can be filled outward with constant free rows, since all its boxes and pins are unmarked. Thus the selected requests are feasible. This proves the lemma in the strongly connected case.

### 1.3. Reducing an arbitrary pair of ports

We prove the tree lemma by induction on the lexicographic pair $(|C|,q)$. The unary and one-color base cases cannot meet its hypotheses. Section 1.2 settles the case of strongly connected projections. Otherwise fix $i\ne j$ with $E=\pi_{ij}U$ not strongly connected.

All adapters below are ordinary two-terminal tree gadgets. An edge of $E$ uses one free box, with the other ports unrestricted. The reachability preorder $P$ of $E$ is a serial path of $|C|$ copies because $E$ is reflexive. Naming the two ends in reverse order gives $P^{-1}$. If $E$ is exactly equality then every free row already agrees at $i,j$. Forget position $j$ in both tables, applying the induction hypothesis to arity $q-1$. The projected boxes are realized by leaving port $j$ unrestricted. Subdirectness persists and a frozen diagonal in the projection would be a frozen diagonal in the original table.

Suppose next that $E$ has more than one weak component and contains an off-diagonal edge. Let $\mathcal{B}$ be its partition into weak components. Then $1<|\mathcal{B}|<|C|$. A serial gadget realizes the equivalence relation of belonging to the same block: compose $E$ with its reverse and repeat $|C|$ times. The single composite is reflexive and symmetric, contains both orientations of each $E$-edge, and never leaves a weak component. Each block $B$ is therefore a rooted guard obtained by fixing the other end to a representative.

For each block compute the support of Section 1.1 inside $B$. If a nonempty support $S$ occurs, use permanent $S$-guards and apply domain-size induction to $F\cap S^q\subseteq U\cap S^q$. Otherwise, for every $B$ take a finite $F$-tree $L_B$ admitting no assignment entirely in $B$. Make a new box from the disjoint union of these trees. At **every** variable attach an equivalence adapter with a new exterior code port. In the free version all tree boxes use $U$; in the frozen version all use $F$. The adapters stay free in both versions.

The new data domain is $\mathcal{B}$. This encoding is exact: the relation on physical code ports is saturated under changing each representative independently within its block. For an abstract tree of these boxes, choose one physical representative per wire variable; rows can then be witnessed independently in each box. A code pin is realized by fixing a representative. The same argument applies with any set of box occurrences frozen. The free code table contains all constant tuples, by taking all data variables equal to a representative. The frozen code table is subdirect: to attain a specified code at one port, prescribe a representative at its associated variable and extend over that $F$-tree by subdirectness. The other components also admit assignments. It has no constant tuple since constant code $B$ would give an all-$B$ assignment to $L_B$. Domain-size induction on the code tables and substitution prove the claim.

It remains that $E$ is weakly connected but not strongly connected. For each $b\in C$ choose as $P_b$ either $P$ or $P^{-1}$ so that its row
$$
B_b=\{c:P_b(b,c)\}
$$
is proper. If both rows were full, $b$ could reach and be reached from every color, contrary to the choice of $E$. The row contains $b$, and it is guarded by the two-port adapter with its first port pinned to $b$. A nonempty subdirect support inside any $B_b$ again finishes by domain-size induction. In the other case take an $F$-tree $L_b$ with no all-$B_b$ solution, for each $b$.

Use their disjoint union as one new box, with a distinct exterior code port $y_v$ for every variable $v$ of $L_b$, connected by $P_b(y_v,v)$. Codes now range over all of $C$. As before the frozen code relation is subdirect: choose the underlying value equal to the single prescribed code, extend the tree, and take the other codes equal to their underlying values. Constant code $b$ is impossible because of $L_b$. In the free version any constant code is possible by reflexivity and constant rows.

**Every ordered two-port projection of this new free table is strongly connected.** Across different components it is full. Within $L_b$ it contains both directions of every pair $s,t$ whose rows in $P_b$ have a common member $c$: set every underlying variable of that component to $c$, exposing $s,t$ at the chosen ports and $c$ elsewhere. The row-intersection graph is connected. Indeed, whenever $P_b(s,t)$ holds the two rows meet at $t$ by reflexivity, and the undirected graph of $P_b$ is connected. Thus Section 1.2 applies directly to the new code table, regardless of its arity. This finishes the induction.

## 2. Eliminating a variable in a disk with repeated names

A disk table may have an arbitrary number of *distinct physical terminals* labeled by the same formal name. Evaluating this table on the diagonal means assigning the same value to all occurrences of a name. This is a semantic convention; it adds no wires to the disk.

Suppose the library has finite disk width. Consider a disk $H(u_1,\ldots,u_q,z)$ whose distinguished terminals are the occurrences of a variable to be quantified; they may be interspersed with $z$ in any order. First regard the side positions $z$ as independent. Define
$$
C=\{c:\exists z\ H(c,\ldots,c,z)\}.
$$
This unary table has an **unpinned** disk witness. Terminate all side ports and join the remaining ports to one equality tree with an exposed branch. There are no other boundary terminals to enclose. If $C$ is empty this witness, terminated, can serve as a false component with arbitrary independent free terminals.

Fix a side tuple $\alpha$. On $C$ use the free table $U=\pi_u H\cap C^q$ and frozen table $F=\{u\in C^q:H(u,\alpha)\}$. The rooted iteration of Section 1.1 from $C$ computes the largest subdirect support $S_\alpha$. Then
$$
\exists y\ H(y,\ldots,y,\alpha)
\quad\Longleftrightarrow\quad
S_\alpha\ne\varnothing .
$$
A constant frozen row survives every pruning. For the converse assume $S_\alpha\ne\varnothing$ and there is no constant frozen row. Use the rooted pruning tree with side pins $\alpha$ as a permanent guard for $S_\alpha$. On this guarded domain the hypotheses of the tree lemma hold. A request to freeze an occurrence is the group of pins fixing its own exterior side terminals to $\alpha$. Actual value requests are single terminal pins at equality branches. Every forest in the lemma expands to a disk: attach oriented copies along single ports and realize any variable junction by a plane equality tree. Each attachment keeps every unused terminal on the exterior. The full expanded list is incompatible, while any $K$ pins extend even if all guard pins are kept. Taking $K$ at least the assumed disk budget and at least one contradicts that budget. Feasibility for the empty selection certifies initial satisfiability. This proves the equivalence.

There is one **fixed unpinned disk** for the right-hand test, working for all $\alpha$ on the semantic diagonal. In the depth-$|C|$ pruning tree start with the unpinned $C$-guard. At each occurrence use an independent copy of $H$, leaving each side terminal exposed with its original formal name. Terminate the final root. On setting all copies of the side tuple to $\alpha$, this disk accepts precisely when the last root set is nonempty. None of the side pins used in proving the equivalence are part of this new disk. If $q=1$, ordinary termination also suffices. A variable with no occurrences may be skipped since $D$ is nonempty.

For instance, to test $\exists y\,R(x,y,x,y)$ split the two $x$ positions into independent side terminals and take the two $y$ positions as the distinguished ports. Evaluate all copies of the side terminals at $x$ after the pruning tree has been drawn. The only step that physically joins the original opposite $y$ ports is construction of the unary $C$-guard, where the $x$ ports have already been terminated. Such guards can contain cycles even though the pruning construction attaches its pieces in a tree.

Start an unrestricted primitive-positive formula with the disjoint union of its atomic boxes, exposing one separately named occurrence per argument position. Include an unconstrained terminal for any unused free variable. At this point the conjunction is represented exactly on the semantic diagonal. Apply the preceding elimination once per bound variable, always taking **all** its currently exposed occurrences as the distinguished ports. The resulting disk again represents the desired formula on the diagonal of the remaining names. The equivalence was proved pointwise for independent side positions, so subsequent repetitions of those names cause no change to the proof. This finite induction yields a disk representation on a semantic diagonal for every unrestricted terminal relation.

## 3. The criterion and the algorithm

Assume a disk budget $k\ge2$. If some partial assignment on an initially satisfiable unrestricted diagram fails, existentially quantify all unpinned terminals first. Represent the resulting relation by the diagonal construction. Pin all copies of each remaining formal name to the prescribed value. The disk is initially satisfiable since the original relation has a row, and the full list fails. At most $k$ physical pins already fail. Keep their formal names on the **original** diagram. Any original extension would give a diagonal disk row satisfying those physical pins, a contradiction. Thus the unrestricted problem has the same budget.

Put $m=k+1$. In the unrestricted operation indicator, a variable for each tuple in $D^m$ gives its proposed output. For each list of $m$ rows of each basic table, impose that table on the variables indexed by the columns. Unpinned, every coordinate projection solves it. Prescribe the near-unanimous outputs. Any $m-1$ prescriptions extend by choosing a coordinate outside their at most $m-1$ exceptional positions. The unrestricted budget therefore forces the entire prescription to extend. The resulting function preserves every table and is near-unanimous. In the other direction, given such an operation, take $m$ completions each omitting a different pin of a hypothetical minimal conflict of size at least $m$. Applying the operation wire by wire preserves all constraints, and every pin has its prescribed value in at least $m-1$ inputs. This yields a completion of the full list.

For a singleton domain return budget zero. For $d=|D|\ge2$, let $r$ be the maximum arity after including the free equality junctions. Their tables are preserved by every operation. Zhuk proved that existence of a near-unanimity polymorphism of a finite table library is decidable. For an explicit finite loop, Barto and Draganov's Theorem 1.1 states the upper bound $\tfrac12(2r-2)^{3^d}+1$ on the least arity when an operation exists. The larger integer $L=(2r)^{3^d}+2$ therefore suffices. [Zhuk, Theorem 1 and Corollary 1](https://arxiv.org/abs/1108.1671) · [Barto and Draganov, Theorem 1.1](https://arxiv.org/abs/1712.01731)

1. For $m=3,\ldots,L$, enumerate tables $f:D^m\to D$, fixing the near-unanimous entries to their required outputs.
2. For each $f$ and each basic relation, check every list of $m$ rows. If every columnwise output row belongs to its relation, return $m-1$ and the operation table.
3. If the search finishes without an operation, return **unbounded**.

The loop terminates on both answers. The first positive arity gives the sharp budget by the criterion and the equality-wire lower bound. The external arity theorem concerns ordinary operations. Sections 1–2 justify applying it to disks. The pending reports `Q24-verified-results.md` and `Q24-planar-width-bound.md` develop the Boolean and small-budget cases and a ceiling on finite disk width. The decision above is independent of that ceiling.

For equality alone, any ternary majority with arbitrary choices on three distinct values suffices, and two different endpoint pins on one wire attain two. For Boolean OR, zero pins at every leaf of a plane binary tree and a one at its output form a minimal conflict of size one more than the leaf count. Releasing any leaf lets that input supply the one, and releasing the output admits the all-zero evaluation. Both controls concern the same entire diagram under each pin deletion.

## Additional bound on the first violation of a budget

Let $r$ be the largest arity including the free junctions, and $d=|D|$. If budget $k\ge2$ fails, there is a disk with exactly $s$ terminals whose full assignment is minimally inconsistent, where
$$
k<s\le\max\{r,d(k-1)\}.
$$
To see the step bound, join two adjacent boundary ends of a satisfiable disk of width at most $k$. Let $P$ be a minimal conflict of size greater than $k$ after the join. For each possible common value $a$, $P$ together with the two cut-end pins to $a$ is inconsistent before the join. A witness of size at most $k$ must use at least one cut-end pin: a proper subset of $P$ inconsistent before the join stays inconsistent after it. Keep the at most $k-1$ old pins in each witness. Their union rejects every common value after the join, and hence equals $P$ by minimality.

Every connected diagram can be assembled from single boxes by disjoint union and adjacent joins. Cut exterior cycle edges until a tree remains, and reverse the cuts. A connected plane graph with a cycle has a nonbridge on its outer facial walk: otherwise each edge on that walk has the outer face on both sides, so the outer face is isolated in the connected planar dual despite the existence of a bounded face. Tree attachments join different components through one wire, and disjoint union takes the maximum of their widths. A minimal conflict lies in one initially satisfiable component. At the first violation, either a box has at most $r$ pins or the join estimate applies. Terminating all other terminals leaves the required witness. This bound controls terminal count independently of the decision algorithm.
