# Q183 — Deriving alternatives from a distinguished assignment

## Resolution

The request has a constructive answer for finite one-to-one allocation problems. The source supplies allocation laws, individual preferences, and one distinguished allocation. The reader asks which coordinated reallocations make nobody worse off, which exact changes can coexist, and which improvements are maximal. Directed cycles derived from those data determine the primitive changes. Incidence between cycles determines compatibility. A finite comparison diagram then has an exact inverse to native allocations.

The worked example starts with **120 legal allocations**, derives **five relevant alternatives**, and produces the attached figure. No alternative list, cycle coordinates, answer partition, or finished renderer is supplied in the input. One individually attractive assignment is excluded by a global completion obstruction. Every displayed state can be decoded; every displayed arrow has a stated native interpretation.

This is a task-specific construction using matching theory and order, not a claim that an isolated specimen determines its own context. The latter claim is false, as proved in §8. The assignment polytope supplies a strong existing construction; §7 derives its exact relation to this figure, including what its fractional positions do and do not mean.

**Deliverables.** `Q183-figure.svg` is the static figure. `Q183-explorer.html` permits selecting states and changing which persons must retain their original tasks. `source.json` supplies only the native example. `q183.py` derives the comparison. `render.py` generates the figure and explorer. `verify.py` compares the derivation against independent enumeration. The complete package includes these files and the generated evidence.

## 1. Native source, question, and added principle

There are five named persons and five named indivisible tasks. A legal allocation is a bijection

$$
m:\{1,2,3,4,5\}\longrightarrow\{1,2,3,4,5\}.
$$

Thus every person receives one task, and every task is assigned once. No other allocation restriction is imposed initially. The distinguished allocation is

$$
M=(1,2,3,4,5).
$$

Tuple position denotes the person; the value denotes that person's task. The following is a constructed exact example, not empirical preference data:

| Person | Task 1 | Task 2 | Task 3 | Task 4 | Task 5 |
|---|---:|---:|---:|---:|---:|
| 1 | **0** | 3 | −1 | −1 | 5 |
| 2 | 1 | **0** | 4 | −1 | −1 |
| 3 | −1 | 4 | **0** | 1 | −1 |
| 4 | −1 | −1 | 3 | **0** | −1 |
| 5 | −1 | −1 | −1 | −1 | **0** |

Only comparisons within one person's row are used. There is no interpersonal utility scale, sum objective, probability, time parameter, or continuous motion law.

The reader's question is:

> Which complete reallocations make nobody worse off than $M$? Which smallest exact coordinated changes can coexist? What are the maximal improvements, and which named person receives which task at each alternative?

The added comparison principle is **no person loses relative to the distinguished allocation**. Call an allocation satisfying that condition *baseline-safe*. This selects the comparison family from the native legal allocations. An allocation outside that family can still be a legal bijection; it is excluded by the stated use.

The physical constraint is indivisibility and exclusive assignment. The display constraint is a single readable static diagram, with a selectable version for native readback. No intermediate pixel position is presumed to denote a partly reassigned task.

The source deliberately withholds the relevant alternatives, the persons who can vary, any primitive-exchange list, any compatibility constraints, any Pareto labels, and any spatial arrangement. The input matrix has named entries, but it does not decide which entries can participate in a complete baseline-safe reallocation.

## 2. A derivation that does not presupply the decisive space

### 2.1 General finite input

Let $W,J$ be finite sets of the same cardinality. Let $E\subseteq W\times J$ specify allowed person–task pairs, let $M:W\to J$ be an allowed bijection, and let each person have a decidable preference preorder. Numeric utilities are one exact way to specify these preferences.

For this use, the comparison family is

$$
\mathcal F=
\{N:W\overset{\sim}{\longrightarrow}J:
(i,N(i))\in E\text{ and }N(i)\succeq_i M(i)
\text{ for all }i\}.
$$

This formula specifies the question's constraints; it is not a supplied enumeration or chart. The construction below finds primitive choices before enumerating $\mathcal F$.

Construct a directed graph on persons:

$$
i\longrightarrow j
\quad\Longleftrightarrow\quad
i\ne j,\quad (i,M(j))\in E,\quad M(j)\succeq_i M(i).
\tag{1}
$$

An arrow means that person $i$ accepts the task currently assigned to person $j$. It is an individually acceptable proposed assignment, not yet a complete reallocation.

### 2.2 Exact global feasibility test for individual proposals

**Proposition 1.** An arrow $i\to j$ in (1) participates in some baseline-safe allocation if and only if it belongs to a directed simple cycle.

**Proof.** If $N\in\mathcal F$, then

$$
\pi_N=M^{-1}\circ N:W\to W
$$

is a permutation. Every changed assignment belongs to one of its nontrivial cycles, and every arrow in that cycle satisfies (1). Conversely, execute one directed cycle and leave all other persons at their original tasks. Every task on the cycle changes recipient once, so the result is a bijection; all changed assignments satisfy the preference and allowance conditions. ∎

For an existing arrow $i\to j$, membership in a directed cycle is equivalent to a return path $j\leadsto i$. A shortest return path has no repeated vertex and completes the arrow to a simple cycle. Hence arrows between distinct equivalence classes of mutual directed reachability can be deleted exactly. A person is fixed throughout the comparison family if and only if that person belongs to no nontrivial directed cycle.

This is already a substantive selection step: individually attractive entries need not survive the global one-to-one allocation law.

### 2.3 Derived primitive directions and their exact inverse

Let $\mathcal C$ be the set of directed simple cycles of (1), identified under cyclic rotation. For example, $(1,2,3)$, $(2,3,1)$, and $(3,1,2)$ denote the same directed cycle. Reversing a cycle of length at least three is a different cycle when the directed assignments differ.

Form an incompatibility graph $H$ whose vertices are cycles. Join two distinct cycles exactly when their person sets intersect. Let $\mathcal I(H)$ be the set of independent vertex sets of $H$, including the empty set.

**Theorem 2.** There is a bijection

$$
\boxed{\mathcal F\cong\mathcal I(H).}
\tag{2}
$$

For $S\in\mathcal I(H)$, its native allocation is

$$
N_S(i)=
\begin{cases}
M(\operatorname{next}_C(i)),&i\text{ belongs to the unique }C\in S,\\
M(i),&i\text{ belongs to no selected cycle}.
\end{cases}
\tag{3}
$$

**Proof.** Disjoint person sets make (3) well-defined. The selected cycles permute their original tasks, and all other tasks retain their recipients, so (3) is a bijection. The definition of (1) verifies every allowance and preference condition. In the other direction, take the nontrivial cycles in the unique permutation-cycle decomposition of $M^{-1}N$. Those cycles have disjoint person sets and are directed cycles of (1). Applying either construction after the other returns the initial cycle set or allocation. This proves both completeness and absence of duplicate encodings. ∎

There is no quotient by utility equality. Two different assignments remain different alternatives even if all their utilities agree. Only different writings of the same directed cycle are identified.

### 2.4 Why these directions are earned

Define the exact new person–task pairs of $N$ by

$$
\Delta(N)=\{(i,N(i)):N(i)\ne M(i)\}.
$$

**Proposition 3.** The inclusion-minimal nonempty sets among $\{\Delta(N):N\in\mathcal F\}$ are precisely the changes obtained by one directed simple cycle. Moreover,

$$
\Delta(N_S)\subseteq\Delta(N_T)
\iff S\subseteq T.
\tag{4}
$$

**Proof.** If $S$ has at least two cycles, the new pairs of one selected cycle give a nonempty proper baseline-safe change. Conversely, suppose a baseline-safe change uses a nonempty subset of the new pairs of one cycle. If person $i$ takes their successor's original task, exclusivity forces that successor to move. Repeating this argument around the cycle forces every new pair of that cycle. The same argument, applied to each selected cycle, proves (4). ∎

The inclusion relation is on **exact new assignment pairs**, not merely on sets of persons who move. A larger directed cycle may have a smaller cycle on some of its persons using different assignments; that does not make its exact change decomposable.

Thus the primitive choices are forced by the native bijection law and an exact disagreement relation. Their compatibility is forced by person incidence. Their names, screen coordinates, colors, and orientation are not forced.

## 3. Computing the example

All five baseline utilities are zero. Applying (1) yields

$$
1\leftrightarrow2\leftrightarrow3\leftrightarrow4,
\qquad 1\longrightarrow5.
$$

The last proposal offers person 1 utility 5. Nevertheless, person 5 accepts only task 5. Giving that task to person 1 would force person 5 to accept utility −1. There is no baseline-safe completion. Equivalently, $1\to5$ has no return path, so Proposition 1 deletes it.

Person 5 is now derived to be fixed. After deleting that proposal, the undirected graph obtained by forgetting arrow directions is a path. It has no undirected cycle, so a directed simple cycle cannot have length at least three. The complete primitive list is therefore

$$
X=(1\ 2),\qquad Y=(2\ 3),\qquad Z=(3\ 4).
$$

The incompatibilities are $X\!-\!Y$ and $Y\!-\!Z$. There is no incompatibility between $X$ and $Z$. This derives three binary activation coordinates:

$$
(x,y,z)\in\{0,1\}^3,
\qquad x+y\le1,
\qquad y+z\le1.
\tag{5}
$$

The coordinate meanings are discovered exchanges, not the rows or columns of the original matrix. Equation (5) has exactly five solutions.

| State | Derived coordinate | Native allocation | Utility vector |
|---|---|---|---|
| $M$ | $000$ | $(1,2,3,4,5)$ | $(0,0,0,0,0)$ |
| $X$ | $100$ | $(2,1,3,4,5)$ | $(3,1,0,0,0)$ |
| $Y$ | $010$ | $(1,3,2,4,5)$ | $(0,4,4,0,0)$ |
| $Z$ | $001$ | $(1,2,4,3,5)$ | $(0,0,1,3,0)$ |
| $X+Z$ | $101$ | $(2,1,4,3,5)$ | $(3,1,1,3,0)$ |

The notation $X+Z$ means simultaneous execution of the two disjoint exact changes. It is not addition of assignments or an average.

### Pareto order is calculated, not supplied

Write $N\prec P$ when every person weakly prefers $P(i)$ to $N(i)$, and at least one strictly prefers it. For this particular matrix, direct comparison of the five utility vectors shows that strict Pareto order agrees with strict inclusion of their cycle sets.

Its cover pairs are exactly

$$
M\prec X,\quad M\prec Y,\quad M\prec Z,
\quad X\prec X+Z,\quad Z\prec X+Z.
\tag{6}
$$

Here a cover means that there is no third baseline-safe allocation strictly between the endpoints in this order. The direct comparison $M\prec X+Z$ follows by two arrows and is omitted as redundant.

Equality of the two orders is **not** asserted for every source. Adding a disjoint baseline-safe cycle always preserves each person's utility, but an entirely indifferent cycle gives no strict improvement. Also, overlapping cycles can be Pareto-comparable without retaining the same new pairs. The executable therefore computes the Pareto relation and exact-extension relation separately.

## 4. The actual figure and native readback

![Derived primitive exchanges and the five-state comparison](Q183-figure.svg)

The five state marks have exact native meanings given in the table. Upward arrows mean precisely the Pareto covers in (6). In this instance they also mean adding one compatible primitive change while retaining all previously changed person–task pairs.

The figure's upper primitive panel explains why those states, rather than all 120 allocations, are relevant. Its incompatible-choice annotations certify the missing combinations. The green maximal-state marks are computed from (6), not input labels.

### Readback from a neighboring state

Starting at $M$, select the neighboring state $X$. Formula (3) returns

$$
(2,1,3,4,5).
$$

Persons 1 and 2 exchange their original tasks; the utility changes are $+3,+1,0,0,0$. This is an explicit witness that the original allocation is not Pareto efficient.

### Readback from the maximal alternatives

Selecting $X+Z$ returns $(2,1,4,3,5)$. Persons 1–4 all strictly improve. Selecting $Y$ returns $(1,3,2,4,5)$, improving persons 2 and 3 to utility 4 each while persons 1 and 4 retain utility zero.

These are exactly the two maximal baseline-safe alternatives. Neither dominates the other: $X+Z$ is better for persons 1 and 4, and $Y$ is better for persons 2 and 3. A rule for choosing between them would require an additional objective. The figure displays both.

Both are also Pareto efficient among all 120 native allocations: a dominator of either would itself be baseline-safe, and the five-state enumeration has no such dominator. This does **not** say that these are the only globally efficient allocations; another efficient allocation could lower someone's utility below the baseline and thus be irrelevant to the selected use.

### Readback from an excluded simultaneous choice

Trying to activate $X$ and $Y$ would require person 2 to receive both task 1 and task 3. That is not a function from persons to tasks. Activating $Y$ and $Z$ would assign person 3 both task 2 and task 4. Thus the absent combinations have concrete native certificates.

The individual proposal $1\to5$ has a different certificate: it can occur in a legal bijection, but every such completion makes person 5 worse off. The figure distinguishes failure of the native bijection law from exclusion by the no-loss comparison principle.

### Conclusions returned to the original allocation

The original allocation admits three indivisible exact no-loss changes. Two can coexist; the third conflicts with both. Exactly four persons can be made strictly better off simultaneously, witnessed by $X+Z$. Five cannot: person 5 has no strictly better task. There are two incomparable maximal baseline-safe reallocations.

These statements require the derived context. Merely drawing the five original person–task pairs establishes none of them.

### What the geometry warrants

| Visible feature | Native interpretation |
|---|---|
| State mark | One exact baseline-safe allocation |
| Directed arrow | One cover in strict Pareto order; also one added compatible cycle in this example |
| Directed path | A chain of strict Pareto improvements |
| Maximal-state marker | No baseline-safe allocation strictly Pareto-dominates that state |
| Primitive incompatibility | No one allocation can execute both exact baseline-relative cycles |
| Increasing vertical level | A chosen topological order of the comparison relation |
| Left/right order, spacing, arrow length, colors | Author conventions for legibility |
| Undrawn point on an arrow or between marks | No native allocation is assigned to it |

A missing arrow does not prohibit arbitrary reassignment. For example, $X\to Y$ is a legal replacement between two baseline-safe complete allocations. It reduces person 1's utility from 3 to 0, so it is not an arrow in this improvement diagram. Nor does incompatibility prohibit doing $X$, undoing it, and replacing it by $Y$. It prohibits retaining both sets of exact new assignments simultaneously.

The chart draws the **augmented face poset** of compatible cycle sets, with a matching Pareto order in this example. It is not the ordinary geometric realization of the compatibility complex. That realization would be a segment joining $X,Z$ and an isolated vertex $Y$, with different point meanings.

## 5. Invariance and changed use

### 5.1 Re-description does not create the comparison

Let $\rho$ and $\tau$ independently relabel persons and tasks. Transport the baseline as

$$
M'=\tau\circ M\circ\rho^{-1}.
$$

Transport allowed pairs and preferences in the same way. Definition (1) then transports exactly under $\rho$. So do its cycles, incompatibilities, and alternative order. The inverse commutes with transport:

$$
N'_{\rho S}=\tau\circ N_S\circ\rho^{-1}.
\tag{7}
$$

This handles baselines that are not the identity tuple; the construction does not depend on diagonal coordinates.

For each person $i$, replace their utility values by $f_i(u_i)$, where $f_i$ is strictly increasing. Both baseline thresholds and every individual comparison are unchanged. Therefore the five alternatives, cycle incompatibilities, cover relation, and frontier are unchanged. Utility annotations change, but the comparison does not.

These are exact invariance statements. They do not assert identical pixel coordinates after a relabeling. The renderer uses an input-order convention to arrange incomparable marks. Nor do they justify summing individually ordinal utility values.

### 5.2 A changed question changes the comparison

Now require persons 1 and 4 to retain their original tasks. Any directed cycle meeting either person is forbidden. The same derivation deletes $X,Z$ and retains $Y$, so the comparison family becomes

$$
\{M,Y\}.
$$

This is not a new projection of the same five-point diagram: it is a different question with different admissibility constraints. The explorer permits this change and recomputes the applicable diagram from its derived query data.

### 5.3 Counting improvements loses named-person information

The states $X,Y,Z$ each improve exactly two persons, but person 2 receives task 1, task 3, and task 2, respectively. Hence no function of the number of improved persons can recover person 2's task on this family.

The count chart cannot satisfy the selected-person readback contract. Equations (2)–(3) do satisfy it because they retain the actual permutation. This is the discrete analogue of the root-tracking diagnostic in §8.

## 6. What this design improves, and a limited minimality theorem

The word “useful” refers here to specific inferences and required reconstruction work. No human reading-time experiment is claimed.

| Competitor | What it supplies | Why the tailored comparison is different |
|---|---|---|
| Draw only $M$ | Current assignments and their utilities | Does not determine acceptable reallocation cycles, compatibility, or the frontier |
| Plot every input parameter | The 25 utility entries | Includes the attractive but globally unusable entry $u_{1,5}=5$; entries are not complete alternatives |
| Enumerate all native allocations | All $5!=120$ bijections | Leaves the reader to apply the no-loss filter and compare the surviving assignments |
| Show only the number improved | Counts 0, 2, 4 | Identifies $X,Y,Z$, destroying named-person readback |
| Show only the Pareto frontier | $Y,X+Z$ | Answers the maximal-choice question but suppresses the independent primitive changes and their extensions |
| Show three primitives and two conflicts | A compact exact rule for all five choices | A valid cheaper design if the reader is willing to form the compatible subsets |
| Draw the full single-cycle exchange graph | Eight undirected edges among five allocations | Includes replacements that reduce some utility; does not make improvement adjacency the displayed relation |
| Use the assignment polytope | The same five vertices and their convex hull | A strong complete construction, treated exactly in §7 |
| Choose a two-dimensional projection | Screen positions for alternatives | Does not itself justify which alternatives, identifications, or adjacencies are relevant |

An exact finite stratification by allocation identity also has five singleton strata, but supplies neither a useful order nor the no-loss selection. A stratification only by efficiency has two verdicts and loses the requested allocation readback. The proposed view computes both identities and their comparison relation.

Orbit reduction is not required. Persons and tasks are named, and the reader asks who receives what. Quotienting by arbitrary permutations of those names would answer a different question. Isomorphic redescriptions are instead related by (7). An orbit-based method equipped with the same identity data and comparison question could recover the same result; no superiority over that method is claimed.

**Proposition 4 (relative minimality).** Require a directed graph with one directly selectable mark per baseline-safe allocation, exact native decoding, no auxiliary state marks, and positive-length reachability equal to the requested strict order. Then the example needs at least five marks and five arrows. Its Hasse diagram attains these bounds.

**Proof.** Exact selection and decoding require distinct marks for the five allocations. For each cover $N\prec P$, a path from $N$ to $P$ cannot pass through another mark: it would denote a state strictly between them, contradicting the cover property. Each of the five covers therefore needs a direct arrow. All other strict comparisons follow from paths through these arrows. ∎

This is not minimality among every possible encoding or every useful figure. In particular, the three primitives with two conflict edges are smaller if direct selection of every complete allocation is unnecessary. If the only question were whether $M$ is Pareto efficient, one improving witness would suffice. The broader question in §1 is what earns the five-state figure.

## 7. The strongest relevant continuous construction

Assignment polytopes and alternating-cycle reconfiguration are existing constructions. The relation between perfect-matching adjacency and single alternating cycles is explicitly studied by Ito et al. [R2]; assignment polytope structure is treated by Balinski and Russakoff [R1]. The calculations below are given directly for this instance rather than attributed as a new general result.

### 7.1 Recovering the polytope from the same native constraints

Let $A_{ij}\ge0$ be a fractional assignment matrix with every row and column sum equal to 1 and zero entries on person–task pairs excluded by the no-loss filter. The only allowed entry in row 5 is $A_{55}$, so $A_{55}=1$. Column 5 then forces $A_{15}=0$. Along the remaining path, row and column sums force the reciprocal off-diagonal entries to agree.

Every such matrix therefore has the unique form

$$
A(x,y,z)=
\begin{pmatrix}
1-x&x&0&0&0\\
x&1-x-y&y&0&0\\
0&y&1-y-z&z&0\\
0&0&z&1-z&0\\
0&0&0&0&1
\end{pmatrix},
$$

with

$$
P=\{(x,y,z):x,y,z\ge0, x+y\le1, y+z\le1\}.
\tag{8}
$$

At fixed $y\in[0,1]$, the cross-section is the square

$$
0\le x,z\le1-y.
$$

Thus $P$ is a square pyramid whose base is $y=0$, with vertices $M,X,Z,X+Z$, and whose apex is $Y$. Its five vertices are precisely the solutions of (5). Its affine dimension is 3: the entries $A_{12},A_{23},A_{34}$ recover $x,y,z$ independently.

The pyramid has eight edges: four around the square and four from the apex to its vertices. Three of them, $Y\!-\!X$, $Y\!-\!Z$, and $Y\!-\!(X+Z)$, are absent from the five-arrow improvement figure. They are valid single-cycle replacements, but are not Pareto improvements in either direction.

There is also a precise obstruction to a cheaper affine drawing: an injective affine map preserving these assignment differences cannot put this three-dimensional affine span in two dimensions. Our two-dimensional Hasse drawing does not promise affine fidelity; it preserves the finite order and labels instead.

### 7.2 Intermediate positions depend on an extra native interpretation

For the original deterministic task, only the five vertices denote native alternatives. A point such as $(1/2,0,1/2)$ gives half-valued assignment entries and is not a bijection. Therefore the original brief does not authorize treating the filled square or pyramid as additional allocations.

If a changed brief permits lotteries over baseline-safe allocations, the exact alternatives are probability distributions on five allocations: a four-dimensional simplex. Their marginal assignment matrices map onto $P$, but that map is not injective.

For example,

$$
L_1=\tfrac12\delta_M+\tfrac12\delta_{X+Z},
\qquad
L_2=\tfrac12\delta_X+\tfrac12\delta_Z
$$

both map to $(1/2,0,1/2)$. Under $L_1$, nobody improves with probability $1/2$; under $L_2$, that probability is zero. The probability that persons 1 and 4 both improve is likewise $1/2$ versus zero. Identical marginals do not determine these joint conclusions.

The complete inverse relation is constructive. At a point $(x,y,z)\in P$, all safe lotteries with those marginals are

$$
\begin{aligned}
p_Y&=y, & p_{X+Z}&=t,\\
p_X&=x-t, & p_Z&=z-t,\\
p_M&=1-x-y-z+t,
\end{aligned}
$$

where

$$
\max(0,x+y+z-1)\le t\le\min(x,z).
\tag{9}
$$

**Proof.** The marginal equations force these five expressions. Nonnegativity is exactly (9), and the probabilities sum to 1. The interval is nonempty: $x+y+z-1\le x$ follows from $y+z\le1$, and $x+y+z-1\le z$ follows from $x+y\le1$. Both upper bounds are nonnegative. Conversely every $t$ in the interval supplies nonnegative probabilities with the requested marginals. ∎

A unique lottery lift exists exactly when the interval endpoints agree. Thus even after adding randomness, the full native question determines whether the pyramid suffices or whether the probability simplex must be retained. This is a second exact demonstration that interpolation semantics cannot be supplied by the picture alone.

## 8. Context, ambiguity, and root tracking

### 8.1 An isolated specimen cannot determine arbitrary legal neighborhoods

Let $U(B)$ be the supplied part of a brief and $F(B)$ the native conclusion requested from its surrounding alternatives. A rule depending only on $U(B)$ can return $F(B)$ for every admissible completion only if

$$
U(B_1)=U(B_2)\Longrightarrow F(B_1)=F(B_2).
\tag{10}
$$

This follows immediately because the rule receives the same input on both sides. Conversely, if (10) holds, a set-theoretic answer can be defined as the common value on each input class; computability is a separate requirement.

For the attachment's diagnostic, the fibres at $t=0$ of $y^2=t$ and $y^2=t^2$ are both $\{0\}$. For every $t<0$, the first has no real solution and the second has the distinct solutions $y=|t|$ and $y=-|t|$. Thus the isolated fibre fails (10).

No fixed finite jet order repairs the unrestricted analytic case. For any $m$, choose an even $e>m$ and odd $o>m$. The equations $y^2-t^e=0$ and $y^2-t^o=0$ have the same Taylor polynomial through total degree $m$ at the origin, but their negative-$t$ fibres have two real roots and none, respectively. Supplying the full family law repairs this information deficit. A polynomial degree bound $d$ plus its degree-$d$ Taylor coefficients is another sufficient repair for polynomial families of degree at most $d$.

### 8.2 The same allocation can support incompatible comparison families

Keep the exact matrix and distinguished allocation of §1, but compare two admissibility policies:

| Policy | Baseline-safe family | Largest attainable utility for person 2 |
|---|---|---:|
| Reallocate only within departments $\{1,2\}$, $\{3,4\}$, $\{5\}$ | $M,X,Z,X+Z$ | 1 |
| Keep persons 1 and 4 at their original tasks | $M,Y$ | 4 |

Both policies pass through exactly the same $M$, with the same observed baseline utilities. They give incompatible answers to “Can person 2 reach utility 4 without anyone losing?” A drawing of $M$ cannot choose a policy.

The constructive repair is to supply the permitted-reallocation policy and run the derivation, or to show the two resulting diagrams with explicit policy labels. An unlabelled union would obscure which comparisons each policy authorizes. A history should retain its policy label; it must not silently concatenate permissions from different policies.

### 8.3 Counting roots is not tracking roots

Even the complete incidence relation

$$
E=\{(t,y):y^2=t^2\}
$$

does not give unique continuous continuation through the collision. Starting from the selected root $y=1$ at $t=1$, both $s_1(t)=t$ and $s_2(t)=|t|$ are continuous solutions. They agree for $t\ge0$ and disagree for $t<0$.

A branch-preserving continuation rule, a region with unique path lifting, or explicit display of all continuations resolves the question under its respective contract. Merely drawing root counts does not. Starting at $(0,0)$ alone does not distinguish even the two analytic branches $y=t$ and $y=-t$. Requiring differentiability at zero selects $s_1$ over $s_2$ only after the positive-side branch $y=t$ is already specified.

The five-state allocation diagram avoids the analogous identification: (3) recovers each named person's actual task, and §5.3 proves that the improvement count cannot do so.

### 8.4 No canonical arbitrary tie-breaking

If an automorphism fixes every supplied distinction while permuting candidate choices with no common fixed choice, a single selected choice cannot be equivariant: it would have to be fixed by every such automorphism. The constructive options are to retain the whole set, add a distinguishing datum, or declare a tie-breaking convention.

Our construction retains both maximal alternatives. It claims invariance of the comparison and inverse maps under relabeling, not a uniquely compelled screen orientation or chosen maximizer.

## 9. Scope and costs

### 9.1 Checkable scope on the original brief

The exact finite construction applies when the original brief specifies:

1. Finite equally sized person and task sets.
2. A distinguished allowed bijection.
3. Allowed person–task pairs and exact terminating preference comparisons.
4. The no-loss comparison question, with any additional persons pinned to their original tasks.
5. A requirement to retain allocation identities when named-person readback is requested.

These conditions are checked before a figure is accepted. They do not assume a supplied state graph, axes, or answer-labelled partition. The included implementation uses exact rational utility tables. Preferences not given by numeric scores also fit the mathematical theorem when the required comparisons terminate.

The supported admissibility form is exactly the bijection law, pair eligibility, individual preference thresholds, and pins. An additional coupled constraint requires another proof. For example, requiring the permutation relative to $M$ to be even leaves only $M,X+Z$ in this example. The single exchanges cease to be admissible, so the new primitive admissible change has two cycles. The producer rejects unrecognized constraint fields; it does not interpret an arbitrary natural-language policy. The optional input title and question are documentation for its fixed no-loss task.

A sharper structural condition gives a compact primitive description: **after applying (1), forgetting arrow direction gives a forest**. This is a finite graph test derived from the input table. There can then be no directed simple cycle of length greater than two. For $n\ge1$, the primitive changes are exactly reciprocal edges, at most $n-1$, and compatibility means disjoint endpoint sets. The empty allocation problem has one alternative and no primitive changes. The worked example satisfies the forest condition.

### 9.2 Construction cost

Reading an explicit utility table and deriving (1) requires $O(n^2)$ exact comparisons. A directed reachability search from each person computes all return-path tests in $O(n(n+m))$ time. General simple-cycle enumeration has potentially factorial output: for $n\ge2$, a complete directed graph has $(n-1)!$ directed Hamiltonian cycles modulo rotation. There is no general small-picture guarantee.

For a graph with $n$ vertices, $m$ arrows, and $c$ simple directed cycles, Johnson's enumeration algorithm gives $O((n+m)(c+1))$ time with $O(n+m)$ working space apart from stored output [R3]. That is an available implementation improvement, not a claimed bound for the simpler exhaustive routine delivered here.

Once the cycles are known, checking one proposed simultaneous selection takes time linear in the listed cycle lengths by rejecting a person visited twice. Decoding takes $O(n)$ time to write the native allocation. Explicit pairwise conflict enumeration can use $O(nc^2)$ time. If $N$ allocations are explicitly displayed, computing all their pairwise utility comparisons costs $O(nN^2)$; a direct cover calculation adds $O(N^3)$.

The delivered producer uses that iterative reachability procedure, followed by exhaustive simple-path cycle search. It generates compatible cycle sets directly, with $O(1+cN)$ disjointness-mask tests, and uses integer masks for cover detection. Computing all single-cycle replacements adds $O(nN^2)$. These operation counts are in addition to the bit costs of exact rational arithmetic and integer masks. Stable names in pinned views are obtained by first enumerating the unpinned cycles, so a stricter pin condition need not lower the construction cost of this implementation. The core has no arbitrary size cutoff. The standalone HTML producer precomputes all pin subsets and explicitly limits that feature to eight persons; the static renderer can be invoked separately.

Even the forest subclass can have many complete alternatives: $k$ disjoint reciprocal pairs give $2^k$ cycle selections. A primitive-incidence description then has $O(k)$ size, while a directly selectable mark for every allocation requires $2^k$ marks. That is an output-size obstruction, not a failure of the inverse map.

### 9.3 Reading cost and author conventions

The static example has three primitive changes, two incompatibilities, five state marks, five improvement arrows, and five-entry allocation annotations. A reader can recover any displayed allocation by copying its tuple, or by performing its at most two selected exchanges. Proving an excluded pair impossible requires identifying the one person assigned two tasks.

The program performs the comparisons; the picture does not remove that computational cost. The measurable reduction is 120 native allocations to five relevant selectable states, not an asserted psychological speedup. The strongest matching-polytope method can recover the same alternatives.

The author supplies the no-loss use, the requirement to inspect all exact extensions, the conventions for naming cycles and ordering incomparable states, an upward orientation for the order, colors, typography, and screen dimensions. Those decisions are separated from the derived alternative set, compatibility relation, order, and inverse.

## 10. Executable evidence

The package uses Python's standard library for derivation, independent mathematical checks, SVG generation, and HTML generation. No network access or external service is required to reproduce the mathematical evidence.

The independent checker enumerates task permutations directly and filters them by the native constraints. It does not derive its expected alternatives by repeating the cycle-enumeration algorithm. It checks the example, modified pin constraints, relabelings, monotone utility recodings, and every directed eligibility graph on four persons. It also checks exact rational lottery reconstructions in (9).

The generated `verification.json` records the actual executed checks and their counts. Those bounded checks support the implementation; Theorem 2 and Propositions 1–4, with the preceding proofs, establish the mathematical statements beyond the tested sizes. The package README supplies the exact reproduction commands.

The executed mathematical checks reported:

| Check | Result |
|---|---|
| Original source | 120 native permutations; exactly five baseline-safe alternatives |
| Original relations | Three primitives; five Pareto covers; five exact-extension covers; eight single-cycle exchange edges; two maximal alternatives |
| Added pins | All 32 subsets; 58 alternatives in total across those queries; pins 1 and 4 leave $M,Y$ |
| Re-description | All 120 person input orders; an independent task reorder; independent person/task renaming; two strictly increasing rowwise recodings |
| Exhaustive four-person inputs | All 4,096 directed off-diagonal eligibility graphs; 98,304 candidate permutations; 16,640 baseline-safe assignments checked against the producer |
| Fractional and lottery calculations | Exact affine rank, square identity, marginal-map rank, fibre direction, and 55 feasible points on a finite rational grid; equal-marginal lotteries have joint-improvement probabilities $1/2$ and 0 |

The four-person sweep checks the assignment set, native readings, primitive cycles, cycle-selection inverse, retained arcs, and fixed persons. The fixture and changed-use checks additionally compare all three edge relations. The lottery fibre for every point is proved in §7; the rational grid is an implementation check, not a substitute for that proof.

The SVG was rasterized and visually inspected. The explorer also passed a real-DOM audit in QtWebEngine 5.15.2: all 32 pin combinations, 58 state selections and native readouts, 64 checkbox activations, three neighbor-button actions, and Enter/Space activation. The audit checks retention of a still-admissible selection, return to the baseline after a selection becomes inadmissible, and the Clear pins action. The optional `ui_check.py` uses an installed Slicer QtWebEngine; `ui-verification.json` records the tested HTML hash. These are programmatically dispatched browser events, not a human usability study.

## 11. Closure of the request

| Requested obligation | Resolution |
|---|---|
| Begin from native laws and a distinguished instance | The bijection law, utility table, and $M$, §1 |
| State the reader question, extra principle, physical constraints | No-loss coordinated reallocation, retained identities, and indivisible tasks, §1 |
| Withhold the decisive alternatives and arrangement | Input has no cycles, comparison states, or verdict strata; §§1–3 derive them |
| Earn what varies and what is displayed | Exact cycle-support test, primitive-pair theorem, compatibility, §§2–3 |
| Produce a figure | Generated SVG and selectable HTML, §4 |
| Recover actual alternatives or an impossibility certificate | Exact inverse (3), neighboring and maximal-state readback, conflicting pairs, §§2–4 |
| Return a native conclusion about the original | Failure of Pareto efficiency, four simultaneous strict gains, two maximal choices, §4 |
| Distinguish meaningful adjacency from drawing convention | Exact legend and omitted-transition example, §4 |
| Resolve family ambiguity | Impossibility theorem, two labelled policies, constructive recomputation, §8 |
| Address root existence and selected-root tracking | Separate counterexamples and continuation repairs, §8 |
| Compare cheap baselines and strongest construction | Comparison table, limited minimality, assignment pyramid, §§6–7 |
| Test re-description and changed use | Independent relabeling, monotone recoding, pins, lottery semantics, §§5 and 7 |
| Account for production and reading costs | Explicit complexity, output-size obstruction, countable reading task, §9 |
| Give a checkable scope condition | Finite assignment criteria and forest test, §9 |
| Identify what the author still supplies | Question, readout contract, and rendering conventions, §§1 and 9 |

The resolution is constructive within the stated scope and proves why the context-free version cannot be required. No unresolved claim about a universally preferred comparison space is used to justify the example.

## References

**[R1]** M. L. Balinski and Andrew Russakoff, *On the Assignment Polytope*, SIAM Review 16(4), 516–525 (1974). [Publisher](https://epubs.siam.org/doi/abs/10.1137/1016083). Used as the established assignment-polytope comparison; the five-vertex pyramid in §7 is derived explicitly here.

**[R2]** Takehiro Ito, Naonori Kakimura, Naoyuki Kamiyama, Yusuke Kobayashi, and Yoshio Okamoto, *Shortest Reconfiguration of Perfect Matchings via Alternating Cycles* (2019). [Author paper](https://arxiv.org/abs/1907.01700). Its reconfiguration notion uses a single alternating cycle between successive perfect matchings, as distinguished from the improvement arrows here.

**[R3]** Donald B. Johnson, *Finding All the Elementary Circuits of a Directed Graph*, SIAM Journal on Computing 4(1), 77–84 (1975). [Publisher](https://epubs.siam.org/doi/10.1137/0204007). Source for the output-sensitive cycle-enumeration bound, not for the custom executable's running time.

**[P57]** Project context, [Q57 at the requested commit](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/d38d537/archive/docs/research/addressed/Q57.md): equation-derived continuous views with explicitly bounded certification scope.

**[P143]** Project context, [Q143 at the requested commit](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/d38d537/archive/docs/research/addressed/Q143.md): pinned readings distinguish conclusions forced globally from those restricted by reachable alternatives.

**[P169]** Project context, [Q169 at the requested commit](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/d38d537/archive/docs/research/addressed/Q169.md): legal event orders alone do not force an interpretation of filled geometric cells. The present figure consequently assigns no deterministic allocation to interpolated positions.
