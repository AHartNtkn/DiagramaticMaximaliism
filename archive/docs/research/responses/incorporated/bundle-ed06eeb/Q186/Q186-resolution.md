# Q186 — Deriving a drawing convention from failed native distinctions

## Result

**Complete inadequate readings by their native context profiles, and draw the incidences that those profiles determine.** The failure certificate specifies which distinctions need repair. The construction derives the number of registered positions, the links between them, whether those links are reversible, whether several paths must reach the same position, and whether the original bits should remain.

This is a complete construction for a finite monoid supplied by its multiplication table, with exact product recovery or specified finite observations of products. It uses a predeclared ability to draw and trace finite incidences at positive resolution. No action on positions, picture catalogue, group name, permutation degree, or instruction naming a replacement display is supplied in the native input.

The same implementation gives the following results. “Added positions” means the positions of the added context-profile display, not its total ink, area, or information capacity.

| Native demand | Best original uniform bit readings | Derived repair | Original bits retained |
|---|---|---|---:|
| Recover every product in the six-element noncommutative group | One parity bit; three elements per bit value | Three positions with reversible routes | 0 |
| Recover every product in the abstract four-element monoid in §7 | One unit/nonunit bit; two elements per bit value | Two positions; some routes converge | 0 |
| Recover every product in the six-element cyclic group | The same parity partition as the first group | Three cyclic positions | 1 |
| Recover every product in the Klein four group | Two independent XOR bits | No extension | 2 |
| Read only parity of products in the first group | One XOR bit | No extension | 1 |

These are exact mathematical and executable results, not measurements of human performance. The extra-position optimum is global among finite group actions, conditional on the original binary readings. For arbitrary monoids, the general optimizer is exact for the specified disjoint context-quotient construction. The four-element example also attains the unrestricted minimum among total-function displays. Section 12 supplies a counterexample to extending the general monoid optimality claim further.

The mathematical ingredients are established quotient/action constructions. The result here is their use as a failure-directed design rule, with a native-only input boundary, explicit physical interpretation, generated figures, independent checking, and exact limits. It does not assert a new Cayley theorem or a geometry that mathematics uniquely selects.

## 1. Starting information and physical allowance

### 1.1 Native information

Supply a finite nonempty set $M$, a total multiplication table $M\times M\to M$, and, optionally, a finite list of observations $o_j:M\to A_j$. The program checks associativity and finds the identity. For full recovery, take the identity observation $o(a)=a$.

The required pairs are

\[
D=\{\{a,b\}:a\ne b\text{ and some }o_j(a)\ne o_j(b)\}.
\]

An adequate display must preserve multiplication and distinguish every pair in $D$. Therefore observations remain recoverable after arbitrarily many compositions, not just on the initial inputs. The input files have exactly `elements`, `multiplication`, and optional `observations`. The compiler rejects action maps, medium names, renderer parameters, supplied predicates, and extra fields.

The example labels in the actual inputs are $x_0,x_1,\ldots$. Names such as $r,s$, “swap,” and “reset” are explanatory labels assigned after synthesis. The engine does not branch on those names. The table-generating fixture code and the native-only input files are separate from the synthesis program.

### 1.2 Physical resources

Fix a resolution unit $\delta>0$. The designer can place distinguishable marks at registered positions, draw finite polygonal strokes, add finite glyphs, juxtapose two drawings, and compare registered positions. The reader can inspect a binary site, follow a directed stroke, recognize its endpoint, and apply a fixed two-input Boolean rule. No unbounded alphabet, infinitely precise position, or free scan of an arbitrarily long path is assumed.

For a crossing, the designer can use a gap/nonjunction glyph. Marked joins, including numbered endpoints, are actual joins; other crossings are not. This is a generic incidence convention. It is a design commitment, not something that follows uniquely from the native multiplication table. The generated figures use black and white, four-pixel resolution units, eighty-pixel row separation, four-pixel strokes, and sixteen-pixel white crossing casings. Their crossing clearances are checked.

The initially proposed principle is independently registered binary sites, with the same two-input truth function at every site. It is plausible because each local action uses two observed bits and writes one bit, with no movement between site addresses.

What is withheld is the native meaning of those bits, their truth function, any action on positions, the number of positions needed after failure, all links, the possibility of convergence, and the decision to retain or discard a bit.

### 1.3 Explicit design priorities

The implemented priorities are fixed before seeing the examples:

1. Within the original uniform-bit principle, maximize the number of required pairs distinguished. For each truth function, use a minimum basis attaining all the distinctions available for that truth function. Break remaining ties by the input ordering.
2. Repair precisely the required pairs still identified, using a minimum total number of context positions in the construction below.
3. For that repair, retain a minimum subset of the original bits needed for adequacy.

These are conditional priorities. They do not minimize every weighted combination of ink, area, learning, and reading costs. In general, two different binary signatures can induce incomparable partitions. The program reports the complete scalar evidence rather than pretending that there must be one intrinsically strongest signature.

## 2. The complete obstruction for the original principle

Let a site mean a predicate $p:M\to\{0,1\}$. A fixed site-local implementation of multiplication is possible at that site precisely when there is a Boolean function $t$ with

\[
p(ab)=t(p(a),p(b))\qquad(a,b\in M). \tag{1}
\]

**Factorization test.** Group native operand pairs by their two predicate bits. If two pairs in one group give opposite output bits, (1) is impossible. Otherwise the four output bits define $t$. A nonconstant predicate realizes all four input-bit pairs, so its truth function is unique.

For each of the sixteen truth functions, collect all its admissible nonconstant predicates. A faithful uniform-bit display exists exactly when one such collection distinguishes every required pair. Necessity follows by projecting any adequate bit string to its individual sites. Sufficiency follows by applying (1) independently at every site. Constant sites add no distinctions.

This covers every finite straight-line implementation using arbitrary Boolean gates independently at each site: the completed local calculation is still one Boolean function of the two input bits. Adding sites, scratch strips, or more local gates cannot repair a pair that all admissible predicates identify. Allowing different truth functions at different sites also does not repair either principal obstruction below, because their nonconstant predicates all induce the same partition up to complementation.

### 2.1 The group criterion

For a group $G$, a nonconstant predicate satisfying (1) is a surjective homomorphism onto a two-element group, after possibly exchanging the two bit labels.

**Proof.** Surjectivity transfers associativity to the two-element image. The image of the native identity is an identity on both output values. Images of native inverses give inverses. There is only one two-element group up to exchanging labels. ∎

Consequently a finite group has a faithful uniform binary-site multiplication display exactly when it is an elementary abelian two-group. An embedding into a product of two-element groups forces commutativity and $g^2=1$; conversely a basis over $\mathbb F_2$ supplies XOR coordinates.

All binary characters together identify precisely the cosets of

\[
N=G'G^2, \tag{2}
\]

where $G^2$ denotes the subgroup generated by squares. Every binary character kills commutators and squares. Conversely $G/N$ is a finite vector space over $\mathbb F_2$, and its linear coordinate functions distinguish its elements. This proves both inclusions in (2).

For the first six-element group, $N=\{e,r,r^2\}$. Every admissible nonconstant bit is parity or its complement. The three even elements remain indistinguishable, regardless of the number of sites.

## 3. The invention rule: preserve all native contextual answers

There are two related constructions: refine proposed readings until native operations transport their classes consistently, then preserve the full profile of that transport.

### 3.1 A failed reading determines new context addresses

Start with any proposed finite answer partition $\pi$ of $M$. Define

\[
x\mathrel{\theta_\pi}y
\quad\Longleftrightarrow\quad
\pi(ax)=\pi(ay)\text{ for every }a\in M. \tag{3}
\]

**Refinement theorem.** $\theta_\pi$ is the coarsest left-invariant equivalence refining $\pi$. Here left-invariant means

\[
x\mathrel\theta y\Longrightarrow ax\mathrel\theta ay\quad\text{for every }a. \tag{4}
\]

**Proof.** Taking $a=1$ in (3) proves refinement. If $x\theta_\pi y$, then for every $a,b$, associativity gives
$\pi(a(bx))=\pi((ab)x)=\pi((ab)y)=\pi(a(by))$, proving left invariance. If $\sigma$ is another left-invariant refinement of $\pi$, $x\sigma y$ implies $ax\sigma ay$, hence $\pi(ax)=\pi(ay)$ for every $a$. Thus $\sigma\subseteq\theta_\pi$. ∎

This is constructive splitting, not picture search. Each new distinction has a witness $a,x,y$: the original reading agrees on $x,y$ but disagrees on $ax,ay$. The new addresses are exactly the distinct vectors of these contextual readings.

Every left-invariant partition is obtained by applying (3) to itself. Thus enumerating and checking all left-invariant partitions is exactly a search over all possible outputs of this refinement operation, without enumerating geometric figures. A single binary starting partition need not generate every such partition. The executable reports the single-predicate derivations when they exist; they exist for all the new quotient views used here.

### 3.2 Class values do not suffice; their complete profiles can

Let $X_\theta=M/\theta$ for a left-invariant equivalence. For each native value $a$, define its profile

\[
P_\theta(a):X_\theta\longrightarrow X_\theta,
\qquad P_\theta(a)([x])=[ax]. \tag{5}
\]

Equation (4) makes this independent of the chosen representative $x$.

The relevant native questions are: **for each context class $[x]$, which class does $ax$ reach?** The full profile is exactly the data required to answer all these questions jointly. It identifies $a,b$ precisely when

\[
a\mathrel{K_\theta}b
\quad\Longleftrightarrow\quad
ax\mathrel\theta bx\text{ for every }x\in M. \tag{6}
\]

Any datum sufficient for all these answers determines the profile: recover its value separately at each context class. Therefore the profile is the coarsest sufficient datum for this specified family of questions, up to a bijection of its possible values.

The native identity and associativity give

\[
P_\theta(1)=\operatorname{id},\qquad
P_\theta(ab)=P_\theta(a)\circ P_\theta(b). \tag{7}
\]

**Proof.** At $[x]$, the right side is $[a(bx)]=[(ab)x]$. ∎

The denotation has changed: a native value is displayed by a function between registered context classes. It is not displayed by the single class $[a]$, or by the truth values of the original predicates evaluated only at $a$. Confusing these is exactly the error that would claim three coset indicators distinguish all six native values as static bits.

### 3.3 When the profile contracts back to an original bit

Since $x=1$ is among the contexts, $K_\theta\subseteq\theta$. Equality holds exactly when $\theta$ is also right-invariant.

**Proof.** Right invariance gives $a\theta b\Rightarrow ax\theta bx$, so $\theta\subseteq K_\theta$. Conversely that inclusion gives right invariance directly. ∎

Thus when a two-class partition is a two-sided congruence, its entire context profile is determined by its one class bit. The induced two-element multiplication is its truth function. When several such bits use the same truth function and distinguish all demanded pairs, the original principle already preserves everything required. No extension is justified by this criterion.

### 3.4 Repair exactly the failure certificate

Let $E(a)$ be the chosen original bit string. Its unresolved required pairs are

\[
D_E=\{\{a,b\}\in D:E(a)=E(b)\}. \tag{8}
\]

For each left-invariant $\theta$, compute which pairs in $D_E$ have distinct profiles. Select a family $\Theta$ covering all of $D_E$, minimizing

\[
m=\sum_{\theta\in\Theta}|M/\theta|. \tag{9}
\]

Different quotients use distinct, tagged copies of their class positions. The resulting datum is

\[
a\longmapsto\left(E(a),\big(P_\theta(a)\big)_{\theta\in\Theta}\right). \tag{10}
\]

**Repair theorem.** Equation (10) distinguishes every required pair if and only if the chosen profiles distinguish every pair in $D_E$. Every factor preserves multiplication, so composition preserves all required observations on every finite term.

**Proof.** A pair already distinguished by $E$ needs no further distinction. For a pair identified by $E$, equality of (10) is exactly equality of all selected profiles. Composition follows from (1) and (7); induction handles finite terms. ∎

After choosing the profiles, perform a second exact pair-cover search to remove original bits whose distinctions are now redundant. The code optimizes this retention conditional on the selected repair and original basis.

### 3.5 From the profile to actual ink

Create one input and one output position for each class of each selected quotient. Generate the incidence relation

\[
R_a=\{([x],[y]):[ax]=[y]\}. \tag{11}
\]

Apply the same finite-incidence drawing routine to every $R_a$. Total multiplication and left invariance imply exactly one outgoing link per input position. The routine is not told “draw a permutation,” “draw a reset,” or “switch to three objects.” Those properties are derived from the relation.

To multiply $a b$, place $R_b$ first and $R_a$ second, identify their equally named intermediate positions, and follow paths. Equation (7) proves that the endpoint relation is $R_{ab}$. A fresh single-layer answer can be drawn by linking each starting position to its recovered endpoint. The reader uses no native operand-pair lookup.

Two concatenations denote the same native value when their endpoint profiles and retained bits agree. Their entire polygonal strokes need not be equal. The construction claims correctness of endpoint reading, not an isotopy theorem for all ink patterns.

## 4. Applicability, termination, and exact optimality

### 4.1 Every finite monoid is in the constructive scope

The equality partition is left-invariant. Its profile sends $x\mapsto ax$, and evaluation at the identity recovers $a$. Therefore a faithful construction with at most $n=|M|$ context positions exists. The search terminates after finitely many partitions and pair-cover states.

This regular $n$-position construction is only a termination bound. It can reproduce as much data as the native table, and by itself would not beat the prohibited table-encoding baseline. The principal examples achieve strict reductions, $3<6$ and $2<4$, and the reader composes the resulting profiles rather than consulting stored products.

### 4.2 Finite groups: a global minimum for the added positions

This subsection concerns full native-value recovery. For a restricted observation demand, use the required-pair criterion in §3.4; the identity-kernel condition below need not hold or be needed.

For a group, every left-invariant equivalence is equality of left cosets $xH$ of a subgroup $H\le G$. To prove this, take $H=[1]$; invariance under left multiplication and inverses shows that it is a subgroup and that $[x]=xH$.

The kernel of the induced profile is the normal core

\[
\operatorname{core}_G(H)=\bigcap_{g\in G}gHg^{-1}.
\]

Indeed $a$ fixes every left coset exactly when $g^{-1}ag\in H$ for every $g$.

Let $N=\ker E$ for the original binary group homomorphism. The exact repair criterion is

\[
N\cap\bigcap_i\operatorname{core}_G(H_i)=\{1\}. \tag{12}
\]

Consequently the least added-position count is

\[
m_E(G)=\min\left\{\sum_i[G:H_i]:
N\cap\bigcap_i\operatorname{core}_G(H_i)=1\right\}. \tag{13}
\]

This minimizes over **all finite group actions that repair $E$**, not merely over the partitions enumerated by this implementation. Every group action decomposes into disjoint orbits, and each orbit is isomorphic to the coset action of a stabilizer. Conversely every family in (13) supplies such an action. The standard faithful-action case $N=G$ is the usual minimum permutation degree; the subgroup/core formulation is documented in [Elias, Silberman, and Takloo-Bighash](https://www.math.uic.edu/~rtakloo/papers/group-paper/delta.12.pdf).

For a fixed repair kernel $K=\bigcap_i\operatorname{core}(H_i)$, the original bits restrict injectively to $K$. A basis of their restrictions retains exactly $\log_2|K|$ bits. Fewer cannot distinguish the $|K|$ values in a profile fiber. This explains the zero retained bits for $S_3$, one for $C_6$, and two for the unchanged Klein group.

Equation (13) is conditional on the original readings. The complete design policy also chooses an original signature and a specific tied repair. It does not claim a global optimum over arbitrary mixtures of sites, paths, multi-state marks, or alternative physical actions.

### 4.3 Computable design bounds

Let $B_n$ be the number of set partitions of $n$ elements and $p=|D|\le n(n-1)/2$. The implementation checks $2^n-2$ nonconstant predicates and all $B_n$ partitions. Its pair-cover dynamic program has at most $2^p$ states. It keeps one lexicographic optimum per state, rather than enumerating exponentially many tied witnesses.

A bound on its arithmetic/comparison work is

\[
O\!\left(2^n n^2+B_n n^3+
(2^n+B_n)2^p\operatorname{poly}(n)\right). \tag{14}
\]

Here $B_n\le n^n$. The $n^3$ term covers the additional right-invariance audits, not just left-invariance tests. These are finite exact bounds; no polynomial-time discovery claim is made. The quotient collection is computed once and reused for the residual repair search.

## 5. A physical construction bound at fixed resolution

The compact figures are measured directly. A separate grid construction proves that arbitrary emitted profiles have finite-resolution drawings with polynomial physical cost.

For $m\ge1$ and a function $f:\{0,\ldots,m-1\}\to\{0,\ldots,m-1\}$, use input positions

\[
(0,8i\delta)
\]

and output positions, for every $j=0,\ldots,m-1$,

\[
(8(m+1)\delta,8(m+j)\delta).
\]

For input $i$, draw the three-segment path to output $f(i)$ through

\[
(8(i+1)\delta,8i\delta),\qquad
(8(i+1)\delta,8(m+f(i))\delta).
\]

Input rows and output rows are disjoint. Vertical segments have distinct columns. Horizontal output segments coincide only when their targets agree; mark those intentional joins with a filled junction dot. All other crossings receive a gap/nonjunction glyph supported within distance $2\delta$ of the crossing. Distinct grid events are at least $8\delta$ apart, giving positive clearance. Each path's centerline length is $8\delta(2m+1+f(i)-i)\le24m\delta$, so all paths together have length at most $24m^2\delta$. The length includes the short continuation implied by a crossing gap.

The bare width is $8(m+1)\delta$ and height $8(2m-1)\delta$. Padding each side by $4(m+1)\delta$ gives a rectangle of width $16(m+1)\delta$ and height $24m\delta$, hence area at most $384(m+1)^2\delta^2$. This allowance covers fixed-size glyphs and binary port indices; the native context-class legend is separate data. There are $O(m^2)$ crossing/join events. For $m=0$, no incidence panel is needed.

Translate the next panel by $(8(m+1)\delta,8m\delta)$ so its input positions equal the preceding output positions. This gives a staircase layout; it is not necessary to force both boundaries to have the same vertical offset. Following every input through two panels costs at most $48m^2$ length units, apart from fixed glyph-reading and endpoint-reporting costs. Thus neither arbitrary path length nor arbitrary crossing precision is hidden in a unit-cost “follow an edge” primitive.

This is a separate general construction bound. The implemented compact renderer uses a different two-segment layout, checks its clearances, and rejects inadequate layouts. Its verified scope is the delivered figures; it is not asserted to implement this universal grid construction.

## 6. First construction: the six-element noncommutative group

For explanation, label the native values

\[
e,r,r^2,s,rs,r^2s
\]

with $r^3=s^2=e$ and $sr=r^2s$. Equivalently, the native multiplication is

\[
(i,b)(j,c)=(i+(-1)^b j\bmod3,\ b\oplus c), \tag{15}
\]

with index $3b+i$. These formulas generate the native-only input table; no action images reach the compiler.

### 6.1 The rejected bit forces a third address

The scalar search rejects the predicate with truth set $H=\{e,s\}$. Both operand pairs $(r,r)$ and $(r,r^2)$ give input bits $(0,0)$, but their product bits are respectively $0$ and $1$. In particular $r,r^2$, initially assigned the same bit, must become different context addresses because left multiplication by $r$ makes their answers differ.

The refinement (3) yields precisely

\[
H=\{e,s\},\quad rH=\{r,rs\},\quad r^2H=\{r^2,r^2s\}. \tag{16}
\]

The implementation finds this partition by minimization. The independent refinement certificate then finds the smallest binary predicate generating it; the set $H$ is not supplied to the synthesis engine.

### 6.2 Why the full profile is required

The class of $e$ equals the class of $s$. Nevertheless their answers in context $rH$ differ: $er\in rH$, whereas $sr=r^2s\in r^2H$. The class $[a]$ alone is therefore insufficient. Keeping every context answer gives the following derived single-element profiles, using port labels $0,1,2$:

| Native value | Destination of 0 | Destination of 1 | Destination of 2 |
|---|---:|---:|---:|
| $e$ | 0 | 1 | 2 |
| $r$ | 1 | 2 | 0 |
| $r^2$ | 2 | 0 | 1 |
| $s$ | 0 | 2 | 1 |
| $rs$ | 1 | 0 | 2 |
| $r^2s$ | 2 | 1 | 0 |

This is six descriptions of single native values, not a table of thirty-six native products. Composition uses the same path-following procedure for every pair.

Inverse laws force every profile to be bijective: $P(a)P(a^{-1})=P(a^{-1})P(a)=\mathrm{id}$. Hence the generated incidences are reversible routes. A two-position action cannot repair parity: every two-position permutation group has exponent two and identifies $r$ with $e$. Three positions suffice by (16). They also give a faithful profile by themselves, so the parity bit is removed.

### 6.3 Read an actual product

![Derived three-position computation of r times r](figures/s3-demo-1.png)

The displayed port numbers are one-based. Trace the first $r$ and then the second:

\[
1\to2\to3,\qquad2\to3\to1,\qquad3\to1\to2.
\]

The result is the profile of $r^2$. The original parity calculation gives $0\oplus0=0$, which also describes $e$ and $r$.

Native decoding does not need a multiplication table. In zero-based port coordinates, every derived map has the form

\[
f(t)=i+(-1)^b t\pmod3.
\]

Read $f(0)$ to recover $i$. Read $f(1)$: equality to $i+1$ means $b=0$, and equality to $i-1$ means $b=1$. Thus two traced paths recover the full native answer. The third path verifies it. The rendered cost table below uses the uniform procedure tracing all three, and is an upper bound rather than a reading optimum.

The separate $sr$ figure and the interactive reader verify composition order. The right operand is always traversed first.

## 7. Changed demand: the same rule must introduce convergence

Supply this abstract monoid, initially with opaque labels. The following explanatory renaming does not supply any action display:

| $\cdot$ | $e$ | $s$ | $a$ | $b$ |
|---|---|---|---|---|
| $e$ | $e$ | $s$ | $a$ | $b$ |
| $s$ | $s$ | $e$ | $b$ | $a$ |
| $a$ | $a$ | $a$ | $a$ | $a$ |
| $b$ | $b$ | $b$ | $b$ | $b$ |

### 7.1 Strongest original implementation

Every nonconstant scalar predicate factors through

\[
\{e,s\}\mid\{a,b\}.
\]

The unit indicator uses AND; its complement uses OR. Here is a proof covering all sixteen possible truth functions.

A surjective homomorphism from a monoid onto two values gives a two-element monoid. Apart from relabeling, its nonidentity value either squares to the identity, giving $C_2$, or is idempotent, giving the identity-plus-zero monoid. In a $C_2$ image, the native idempotents $a,b$ map to the identity; $sa=b$ then forces $s$ to map to the identity, making the homomorphism constant. In the other image, both units $e,s$ map to the identity, and $sa=b$ forces $a,b$ to have the same image. The unit indicator attains this remaining quotient.

Thus the residual pairs are exactly $\{e,s\}$ and $\{a,b\}$.

### 7.2 Derived profiles and forced new capability

The same search selects

\[
X=\big\{\{e,a\},\{s,b\}\big\}.
\]

This two-class partition is already left-invariant. Its bit still fails (1): $e$ and $a$ have the same bit, but $es=s$ and $as=a$ have different bits. Its full profiles are

\[
e=(0,1),\qquad s=(1,0),\qquad a=(0,0),\qquad b=(1,1). \tag{17}
\]

Consequently two routes converge for $a$ and for $b$, at different destinations. No bit survives after redundancy elimination.

This capability is required, not an arbitrary drawing flourish. In any faithful total-function display, a nonidentity idempotent cannot act bijectively: $f^2=f$ and bijectivity imply $f=\mathrm{id}$, contradicting faithfulness. Even if the original unit bit is retained, an all-permutation repair cannot work here. A monoid homomorphism into a group sends $a$ to the identity; $as=a$ then sends $s$ to the identity, and $b=sa$ also maps to the identity. Such a repair distinguishes neither residual pair.

One position admits only one total function. Therefore at least two positions are required; (17) attains this bound among all total-function displays.

### 7.3 Actual reading

![The same construction derives convergent paths for s times a](figures/m4-demo-1.png)

To read $sa$, follow $a$ first. Both starting paths reach intermediate port 1. The $s$ panel sends that position to port 2, yielding $b$. Reversing the panels gives $as=a$, with both paths ending at port 1. The original bit yields zero in both cases.

The distinction between reversible routing and convergence was not an input mode. It follows from the inverse laws in §6 and the nonidentity idempotents here. The same quotient, profile, pair-cover, and incidence-drawing functions are used in both cases.

## 8. Retain the original medium when its readings suffice

For the Klein group, with multiplication supplied as the four-by-four XOR table, the compiler derives two separating predicates and the common XOR truth function. Their kernel intersection is equality. Thus $D_E=\varnothing$, the minimum repair uses zero positions, and both bits remain.

![The original two-bit convention is retained](figures/v4-demo-1.png)

Two bits are necessary because one bit has only two possible values and four native values must be distinguished. Two bits suffice by the derived code and sitewise XOR. The implementation does not introduce paths simply because it can.

On the same $S_3$ source as §6, change the demand to parity of every product. One XOR bit distinguishes every required pair, so again $D_E=\varnothing$, no paths are added, and the one bit remains. This change of use alters neither the multiplication table nor the physical allowance.

## 9. What the binary obstruction alone cannot determine

The constructive rule uses the full native multiplication table. A rule receiving only its successful binary quotients cannot recover the missing information.

Use common native labels $(i,b)\in\mathbb Z_3\times\mathbb Z_2$ and either of two products:

\[
(i,b)\star_\varepsilon(j,c)
=\big(i+(-1)^{\varepsilon b}j\bmod3,\ b\oplus c\big),
\qquad\varepsilon\in\{0,1\}. \tag{18}
\]

For $\varepsilon=1$ this is the first six-element group; for $\varepsilon=0$ it is $C_6$. Their complete binary evidence is identical: for every one of the sixteen truth functions, they have exactly the same predicates, with exactly the same quotient operation on the same labeled fibers. Both leave parity classes of size three.

Here “binary evidence” means successful predicates, their induced truth functions, and the resulting valid/invalid classification. It excludes the particular native operand pairs and table values used as counterexample witnesses for rejected predicates. Those witnesses can reveal additional native information and need not agree between the two sources.

Nevertheless, with $s=(0,1)$, $r=(1,0)$,

\[
s\star_0 r=(1,1),\qquad s\star_1 r=(2,1).
\]

**Indistinguishability theorem.** A rule allowed only the common labels and all successful binary-predicate/truth-function data receives identical input in the two cases. It therefore cannot output one fixed label-faithful product interpretation valid for both. Returning both as unresolved alternatives does not answer the specified product question.

Under the promise that the source is one of these two tables, the one yes/no query “is $s r=(1,1)$?” is sufficient and necessary. Zero extra bits cannot distinguish identical evidence; the displayed query supplies exactly one bit. No unrestricted information lower bound is inferred from this two-source experiment.

### 9.1 Figures after that least extra distinction

The same selected three-class partition appears in both sources. What differs is its contextual transport:

- In $S_3$, $s$ reverses the ternary positions. Its profile and $r$'s profile jointly distinguish all six values, so parity becomes redundant.
- In $C_6$, $s$ fixes those positions. The ternary profile distinguishes the $i$-coordinate; the original parity bit must remain to distinguish $b$.

![C6 retains parity while adding three cyclic positions](figures/c6-repair-demo-1.png)

Two added positions cannot separate the native order-three subgroup, so three are the minimum repair in either source. In $C_6$, one retained bit is necessary because the selected profile identifies exactly two native values per profile.

For comparison, a pure permutation display of $C_6$ requires five positions: a faithful generator must have order six, and on fewer than five positions neither a six-cycle nor disjoint three- and two-cycles fit. A three-cycle together with a disjoint two-cycle on five positions attains the bound. That separate figure is a comparison; the selected repair is the smaller mixed convention of one bit and three positions. Five is not a minimum across all physical conventions.

## 10. Design, construction, and reading costs

### 10.1 Common accounting

Use the same finite-resolution marks and registered access for all methods. Count separately:

- design work: native table accesses and finite search transitions, with the total algorithmic bound (14);
- stored data: bits or endpoint entries, plus layout/legend data;
- construction: registered positions, drawn segments, crossing glyphs, ink length, and area;
- reading: binary inspections, Boolean evaluations, indexed symbolic accesses, traced length in units of $\delta$, and result emission.

A $k$-bit symbol takes $k$ binary inspections when read. An indexed table lookup is allowed to the symbolic baseline; no artificial linear scan is imposed. A path costs its actual length under the declared tracing algorithm, not one unit regardless of length. These counts are not human time estimates.

### 10.2 Actual design work

The table below gives exact indexed native-table accesses after input dimensions and entry ranges are checked. The $n^2$ supplied input entries are separate. The “context” column includes left-stability generation and right-stability audits. The last column includes validation, scalar search, context search, product-certificate checks, and the group audit. Intermediate set operations and comparisons are covered by (14), not misreported as zero-cost table accesses.

| Source/use | Predicates tested | Partitions tested | Left-stable partitions | Scalar accesses | Context accesses | Total indexed native-table accesses |
|---|---:|---:|---:|---:|---:|---:|
| $S_3$, full | 62 | 203 | 6 | 2,232 | 8,112 | 11,360 |
| $C_6$, full | 62 | 203 | 4 | 2,232 | 8,172 | 11,420 |
| Four-element monoid | 14 | 15 | 7 | 224 | 580 | 1,128 |
| Klein group | 14 | 15 | 5 | 224 | 592 | 1,161 |
| $S_3$, parity | 62 | 203 | 6 | 2,232 | 8,112 | 11,396 |

The evidence build computes pure-profile comparison optima even when the selected display retains only bits. That diagnostic work is included. A production implementation could skip those optional comparisons when $D_E$ is empty. No optimal-design-time claim is made.

### 10.3 Construction and reading of the actual figures

For each two-panel product with $m$ positions there are $3m$ registered endpoint marks and $2m$ links. The table counts the actual compact drawings; explanatory captions contribute to the reported canvas size. Trace counts follow every starting position through both stages. A coincident suffix is charged again if the procedure traverses it again.

| Demonstration | Links / straight segments / crossings | Centerline ink length, px | All paths traced, px | Four-pixel trace steps | Canvas, px |
|---|---:|---:|---:|---:|---:|
| $S_3:rr$ | 6 / 12 / 4 | 1,780.43 | 1,780.43 | 447 | 860 × 564 |
| $S_3:sr$ | 6 / 11 / 3 | 1,711.48 | 1,711.48 | 429 | 860 × 564 |
| Monoid $sa$ | 4 / 7 / 1 | 1,089.48 | 1,085.88 | 272 | 860 × 484 |
| Monoid $as$ | 4 / 7 / 1 | 1,089.48 | 1,089.48 | 273 | 860 × 484 |
| $C_6:sr$, pure comparison | 10 / 15 / 3 | 3,691.87 | 3,691.87 | 925 | 1052 × 724 |
| $C_6:sr$, selected repair | 6 / 9 / 2 | 1,670.21 | 1,670.21 | 419 | 860 × 612 |

The $C_6$ repair additionally uses one bit per operand/result and one XOR evaluation. The Klein computation uses four input-bit inspections, two XOR evaluations, and two output-bit writes. If XOR must instead be compiled to NAND, each XOR has the standard four-gate construction; that changes the calculation tariff, not feasibility.

These are construction counts and valid reading procedures, not minimum reading times. The two-path $S_3$ decoder in §6 improves on the uniform all-paths count. Detecting coincident suffixes can also avoid repeated tracing in the convergent example. Such improvements do not change the claimed native distinctions or the necessity of the added capability.

### 10.4 Strongest original implementation

For $S_3$ and $C_6$, even every admissible bit together only yields parity. For the four-element monoid it only yields units versus nonunits. Thus the original principle has **no finite adequate implementation** for the full demands. Its best quotient implementation is one bit and one XOR or AND evaluation, but that implementation does not answer the full native question. Repeated local gates and arbitrarily many sites do not change this conclusion (§2).

For the Klein group and the parity-only use, the original principle is adequate and is retained with the minimum possible number of bits. Comparing an inadequate one-bit answer to an adequate multi-position answer as though both answered the same question would be invalid.

### 10.5 Ordinary symbolic methods

Give the symbolic baseline the same native table already supplied to the designer. With $h=\lceil\log_2 n\rceil$, its table has $n^2h$ data bits, excluding indices. Given fresh native IDs, reading two IDs and the selected result requires $3h$ bit reads plus indexed addressing; materializing the result adds $h$ writes. Thus the six-element example needs nine such bit reads, and the four-element example six. Table layout and entry copying are construction costs, but there is no invention search.

The diagrams are not claimed to beat that baseline. Given fresh IDs, they additionally require encoding those IDs into individual diagrams. When diagrams are already present, their construction is sunk; the analogous symbolic comparison must also start from already prepared symbolic operands. Encoding cost must not be removed only from the preferred method.

Compact symbolic arithmetic is also available. Equation (15) computes an $S_3$ product from one conditional modular sign, one addition modulo three, and one XOR. For the four-element monoid, encode

\[
e=(0,0),\quad s=(0,1),\quad a=(1,0),\quad b=(1,1)
\]

and compute

\[
(r,v)(t,w)=\big(r\lor t,\ v\oplus(\neg r\land w)\big). \tag{19}
\]

This uses OR, NOT, AND, and XOR. Its denotation is $x\mapsto(\neg r\land x)\oplus v$; direct substitution proves (19). These are competitive ordinary methods, and there is no demonstrated diagram speed advantage over them.

An individual-element profile dictionary has $nm\lceil\log_2m\rceil$ endpoint-data bits if stored as literal fixed-width entries. For $S_3$ this is 36 bits, versus 108 bits for literal native pair products; for the four-element monoid it is 8 versus 32. These comparisons exclude different legends and drawing geometry, which are separately charged above. They establish a strict reduction in literal semantic dictionary data, not an end-to-end cost win.

More generally, for full recovery with $b$ retained bits and $m$ added positions, put $k=\lceil\log_2\max(2,m)\rceil$. A literal individual-element dictionary stores $n(b+mk)$ data bits. Starting from two fresh native IDs costs $2h$ ID-bit reads, $2(b+mk)$ dictionary-bit reads, and two indexed accesses before constructing the already-counted drawings. This gives 18 bit reads for the $S_3$ inputs, 8 for the four-element monoid, and 20 for the mixed $C_6$ repair. These are generic dictionary bounds, not asserted minima.

For generic native-ID decoding, a code-sorted inverse legend uses at most $n(b+mk+h)$ data bits. Binary search uses at most $\lceil\log_2(n+1)\rceil$ code comparisons, each requiring at most $b+mk$ bit comparisons, or $2(b+mk)$ bit reads when neither operand is cached, followed by $h$ result bits. The explicit decoders in §§6–7 avoid this generic search. A semantic legend for selected quotient class meanings needs at most $n\sum_i\lceil\log_2|M/\theta_i|\rceil$ class-label bits; original-predicate truth sets need at most $nb$ bits if listed separately. Native names and the fixed glyph legend are additional fixed text common to the chosen presentation and must be charged if teaching the convention is part of the task. No learning-time estimate is inferred from their storage size.

### 10.6 Fixed menus

A supplied menu already containing the generated convention can match its construction and reading costs, and can avoid this invention search. There is no universal superiority theorem over such a menu.

A genuinely bounded menu of permutation diagrams with at most $B$ positions misses the native cyclic group $C_p$ for any prime $p>B$: a permutation of order $p$ needs a $p$-cycle. This is a structural failure of that bounded menu. An unbounded parametric function-diagram template can express the outputs here; calling it one “menu entry” does not make it an informative finite-picture baseline.

The positive claim is therefore automatic derivation of meanings, addresses, incidences, and required capability from native data within the stated construction rule. The rule has no stored collection of target figures and no group-specific renderer switch. It does have a generic incidence-drawing bias, as explicitly allowed in §1.

## 11. Evidence boundary and missing-information result

The supplied [Q128 evidence](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/9d00bab/docs/research/responses/pending/Q128-02-evidence.zip) proves the binary local criterion and explicitly leaves the $S_3$ refusal within that language. The supplied [task-selection engine](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/5b36095/tools/engines/task_carrier_synthesis/README.md) searches supplied geometric grids and reader primitives. The [structure-discovery overview](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/5b36095/docs/domain-problems/discovering-structure.md) already discusses subgroup actions among its available algebraic families.

This resolution does not redescribe that existing coset construction as new mathematics. The actual engine enumerates fixed points of the context-refinement operation (3) and selects among them using the original failure's residual pair-cover constraints. For each selected quotient in the examples, the separate refinement checker then derives it from a rejected binary predicate; that derivation is an explanatory certificate, not a predicate supplied to the engine or a claim that the engine began with the displayed subgroup.

The entire contextual answer profile determines the incidences, and native identities force reversibility or convergence. The changed monoid demand runs through the same code and generates a capability excluded by permutation-only displays. The $C_6/S_3$ theorem also establishes exactly what additional evidence the binary obstruction fails to provide. The selected figure adapter obtains its mode, position count, maps, bits, truth function, and baseline from the certificate; native-case names supply only annotations. Tests repeat that adapter call with unlisted case identifiers and opaque display labels.

The connection between contextual distinguishability and transition algebra has established precedents in algebraic automata theory; see [Adámek, Milius, and Urbat, *Syntactic Monoids in a Category*](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.CALCO.2015.1). All proofs needed for the finite construction above are supplied here, rather than requiring that general theory.

## 12. Exact limitations, with a counterexample

Native data do not uniquely select ink styles, plane versus physical tokens, crossing glyphs, or the tariff assigned to reading actions. The positive construction is relative to the explicitly stated physical operations. Section 9 proves a separate impossibility when even the native evidence is restricted to binary quotient summaries.

For general monoids, different cyclic actions can have intersecting forward orbits. The disjoint copies in (9) may then cost more than a single action identifying some of their states. This cannot happen between group orbits and is why §4.2 has stronger optimality.

An exact counterexample is the four-element semilattice of subsets of $\{1,2\}$, with union as multiplication. The disjoint context-quotient optimizer needs four positions. On the three-element set $\{*,1,2\}$, however, define

\[
f_A(*)=*,\qquad
f_A(i)=\begin{cases}*&i\in A,\\i&i\notin A.\end{cases}
\]

Then $f_A\circ f_B=f_{A\cup B}$, and different subsets give different maps. The two forward orbits $\{*,1\}$ and $\{*,2\}$ have the same fixed point $*$, reducing four separate positions to three. A faithful two-position action would have to use all four total maps, which do not form a commutative idempotent monoid. Hence three is the unrestricted minimum, while four is the disjoint-quotient minimum. The standalone checker enumerates all fifteen native partitions and all six injective unital assignments on two positions to verify these claims.

This counterexample closes the optimality boundary; it is not an unimplemented dependency of the positive examples. The main synthesis remains total for every finite monoid and exact for its declared construction class. It does not solve unspecified infinite presentations, all possible physical media, empirical legibility, or a universal ranking of visual invention.

## 13. Executable evidence and verification

The bundle supplies complete code, not templates:

| File | Purpose |
|---|---|
| `synthesize.py` | Strict native-only input validation; scalar feasibility; complete stable-partition enumeration; weighted residual pair cover; redundant-bit elimination; metered design reads |
| `build_evidence.py` | Native-only fixtures, certificates, reader replay against every product, twelve relabelings per source/use, figure data |
| `independent_verify.py` | Independent scalar oracle over all sixteen truth functions; independent exhaustive small-action enumeration |
| `context_refinement.py` | Derivations of new context addresses from rejected predicates and witnessed native splits |
| `scope_checks.py` | Residual group repair and the exact monoid optimality counterexample |
| `audit_synthesis.py` | Independent checks of scalar evidence, stable partitions, cover minima, data boundaries, decoding, and solver cases |
| `renderer.py` | Generic finite-incidence SVG, PNG, and self-contained HTML generation |
| `check-reader.js` | Executes the actual HTML reader code and checks it against source data and native products |
| `run_all.py` | Rebuilds and runs the complete verification |

The mathematical tools use only the Python standard library. PNG preview generation additionally uses Pillow; SVG and self-contained HTML do not require it. The JavaScript check uses Node. The supplied generated figures can be viewed without regenerating them.

Independent action counts are:

| Source | Degrees checked | Number of faithful unital actions at those degrees |
|---|---|---|
| $S_3$ | 1, 2, 3 | 0, 0, 6 |
| $C_6$ | 1, 2, 3, 4, 5 | 0, 0, 0, 0, 20 |
| Four-element monoid | 1, 2 | 0, 2 |

Every accepted action is checked on every native product. The synthesis audit also checks all 4,096 three-candidate weighted-cover instances on a three-pair universe, including tie handling. Native-only input, invalid-monoid rejection, and generic figure-adapter provenance tests are included. The figures' inline reader code computes endpoint composition and Boolean operations without a native multiplication table. Its tests cover all 140 displayed-case operand pairs and UI answers, 776 associativity checks, seven displayed demonstrations, and eighteen path-selection interactions. Twenty-six individual diagrams are checked against their certificates. The main native-use certificates additionally cover the parity-only demand.

SVG/PNG layouts have been rendered and inspected. The actual inline JavaScript is executed under Node with a minimal form DOM. This is not a browser-layout test or a human usability experiment; neither is claimed.

## 14. Disposition of the request

| Obligation | Resolution |
|---|---|
| Native subject, use, and physical resources stated separately | §§1–2; strict native-only input files |
| Target display, action, and named switch withheld | Input schema and boundary tests; generic quotient/profile/incidence functions |
| Proved inadequacy of the initial principle | Exact factorization theorem; group criterion; four-element monoid proof |
| Failure directs a constructive convention | Rejected-predicate refinement (3), residual pair set (8), repair theorem (10) |
| Derive a new physical capability and its native use | Three-position reversible routes; forced convergence; conditional retained bit |
| Actual figures support ordinary correct operations | §§6–9; seven static figures and the interactive reader |
| Same rule responds materially differently to changed demand | The four-element monoid requires convergence; $C_6$ retains parity; the Klein and parity-only demands retain original sites |
| Compare original, symbolic, and fixed-menu implementations | §10, with separate design, construction, and reading costs |
| Informative criterion or bound connecting obstruction to design | Exact residual cover; group core criterion (12); optimal repair (13); finite search and grid bounds |
| Specify knowledge limits and least extra evidence | $C_6/S_3$ identical binary evidence; one necessary and sufficient bit under a two-source promise |
| Avoid overstated generality | Exact non-group counterexample and explicit physical/algorithmic scope |

No failed case is left as a refusal in the unchanged binary medium. Each full demand used to demonstrate failure has an actual constructed convention, a native decoding procedure, and an independently checked composition law.
