# Q170 — Deriving a method interpretation that returns usable native witnesses

## Resolution and scope

There is a complete structural answer for the following substantial finite class:

> Given native finite operation tables, an exact rational score, and a promise to preserve native meet, join, selection identity and score on every selection, decide whether a directed minimum-cut method can implement the promised tasks. Neither Boolean coordinates, a graph, capacities nor a decoder is supplied.

The procedure derives the coordinates, decides a finite rational cone-membership problem, constructs a graph, runs minimum cut, and decodes **every** optimal cut into an exact native selection. A rejection supplies either a violated native equation or a rational separating certificate. The comparison class permits arbitrarily many Boolean vertices, redundant coordinates and unknown dictionaries; it excludes independently optimized auxiliary vertices and arbitrary answer-first encodings. A structural theorem eliminates those unknown dictionaries before the finite optimization problem is built.

A second procedure derives witness-preserving route quotients from finite native transition rules. It resolves the track diagnostic without receiving its projection and handles an independently supplied mechanical task. The square diagnostic is settled separately because equality of optimal values is weaker than the required identity of a returned selection.

These are scoped synthesis theorems, not a claim to classify all encodings or to introduce new lattice, automata or graph-cut theory. The unrestricted version for arbitrary rule-defined subjects is undecidable; §11 gives the reduction. The complete executable, native inputs, exact certificates, figures and independent native checks accompany this report.

## 1. Both contracts, before an interpretation

### 1.1 Native contract

The native input is a nonempty finite set of distinct selection identifiers \(L\), two total tables

\[
\wedge,\vee:L\times L\to L,
\]

and a rational score \(f:L\to\mathbb Q\). Equality of identifiers is native selection identity. Equality of scores does **not** identify selections. The procedure checks the operation laws; a distributive lattice is not assumed merely because the operations were named meet and join.

The promised reader interface is:

1. Select any native \(x\), read its exact score through the diagram, and recover that same \(x\).
2. Combine selections by the two native operations; target intersection and union must respectively denote their native meet and join.
3. For supplied native bounds \(\ell,u\), minimize \(f(x)\) subject to \(\ell\le x\le u\), where \(x\le y\iff x\wedge y=x\). Return an exact minimizing selection, or evidence that the interval is empty.
4. Optionally ask whether an interval has a selection of score at most a supplied rational threshold.

The unconstrained request uses the derived least and greatest native selections. The same base diagram serves all interval requests; only the interval constraints change. A single fixed additive score offset is allowed. Singleton intervals \([x,x]\) force preservation of the score at **every** native \(x\). This prevents an interpretation that encodes only an already computed optimum from satisfying the larger interface.

The decoder may retain the native identifiers and the native join table, or call the supplied native join operation. Every such call is charged. It may also retain an inverse dictionary instead, at the storage cost stated in §10. It does not rerun the native optimization during readback.

The executable accepts finite JSON operation tables with string identifiers and exact integer or rational-string scores. A rule-defined source is also in scope if it provides a complete finite enumeration and effective operation/score evaluation; materializing that input is charged. An incomplete sample or an enumeration without a completion guarantee is not such an input.

### 1.2 Candidate method contract

The candidate method accepts a finite directed graph, distinct terminals \(s,t\), and nonnegative rational capacities. Its output selection is an actual vertex subset \(S\) with \(s\in S\), \(t\notin S\). Its cost is

\[
\operatorname{cap}(S)=\sum_{v\in S,\,w\notin S}c_{vw}.
\]

It may return **any minimum cut**, accompanied by a feasible \(s\)-to-\(t\) flow whose value equals that cut's capacity. The flow/cut equality certifies optimality: conservation bounds the value of any feasible flow by the capacity of every cut. The witness to decode is the cut subset, not a flow value or a fractional relaxation vector.

The implementation uses exact rational Edmonds–Karp augmentation, but the proof covers every lawful minimum-cut selection, including another implementation's tie choice. Its drawing records directed incidence, capacities and the selected side. A crossing of two drawn arcs is not an additional vertex. Distinct layouts with the same directed incidence have the same meaning.

If a weaker method contract permits `Decline`, a substantive certified return still transports, but an unconditional answer guarantee does not follow. Repetition need not overcome a lawful permanent decline. The provided finite implementation does not decline on valid inputs. A timeout is not `NoFeasible`.

### 1.3 The exact comparison class

We seek an injective native-to-selection map

\[
E:L\hookrightarrow\{0,1\}^{V}
\]

with an unknown finite set \(V\), such that each coordinate preserves native meet and join as Boolean AND and OR. Constant coordinates are allowed. All native selections must be encoded. Every encoded selection must have cut cost \(f(x)-\kappa\), for one fixed offset \(\kappa\). Returned optima must decode to native selections, including after the promised interval constraints.

Every nonterminal coordinate is a specified function of the native selection. There is no independently optimized latent coordinate in this class. The number of coordinates is not bounded in advance. The method may use finite penalty arcs to prevent nonnative selections from minimizing.

The following rejections concern this class. They do not rule out an arbitrary computable encoding, a different task, a different optimizer, or a procedure that solves the native problem first. For the weaker task “return any unconstrained optimizer,” several rejected exact-score interpretations still give a correct answer; §6 makes this explicit.

## 2. Discovering the coordinates from the native operations

### Theorem 1: elimination of all unknown Boolean dictionaries

An injective meet/join-preserving Boolean interpretation exists exactly when the native tables define a finite distributive lattice. In that case every nonconstant Boolean coordinate is a threshold at a uniquely determined native join-irreducible selection. Every faithful interpretation must use every such threshold at least once.

**Derivation.** Check idempotence, commutativity, associativity, absorption and distributivity on the native tables. Failure gives the exact operation equation and operands. These equations hold for Boolean AND/OR, so an injective interpretation would reflect them back to the native tables. In particular, a nondistributive lattice cannot pass.

Derive the least selection \(0\), and form

\[
P=\{p\ne0:\ p=a\vee b\Longrightarrow p=a\text{ or }p=b\}.
\]

The order on \(P\) is inherited from the native table. In a distributive lattice such a \(p\) is join-prime: if \(p\le a\vee b\), then

\[
p=(p\wedge a)\vee(p\wedge b),
\]

so \(p\le a\) or \(p\le b\). Define, only now,

\[
\chi_p(x)=[p\le x],\qquad \eta(x)=\{p\in P:p\le x\}.
\]

Induction on the finite native order proves \(x=\bigvee\eta(x)\): split every nonzero nonirreducible \(x\) into a join of two strictly smaller selections. Hence \(\eta\) is injective. Join-primeness and the meet law give

\[
\eta(x\wedge y)=\eta(x)\cap\eta(y),\qquad
\eta(x\vee y)=\eta(x)\cup\eta(y).
\]

A subset \(I\subseteq P\) is an ideal if \(q\in I,p\le q\Rightarrow p\in I\). Every \(\eta(x)\) is an ideal. Conversely, if \(I\) is an ideal, join-primeness shows \(p\le\bigvee I\Rightarrow p\le q\) for some \(q\in I\), hence \(p\in I\). Therefore

\[
\boxed{\eta:L\cong\operatorname{Idl}(P),\qquad d(I)=\bigvee I.}
\tag{1}
\]

This is the finite distributive-lattice construction of Birkhoff; a formal proof is available in [1]. Here the native operation tables are used to compute it, rather than receiving it as an interpretation.

Now let \(h:L\to\{0,1\}\) be any nonconstant coordinate preserving the two operations. Its true set is a nonempty upward-closed, meet-closed prime filter. Its least element \(p\), obtained by meeting all its members, satisfies

\[
h(x)=1\iff p\le x.
\]

Primeness makes \(p\) join-prime, hence join-irreducible. Thus \(h=\chi_p\). The only other coordinates are constants.

Finally, let \(p_*\) be the join of all native selections strictly below \(p\). Irreducibility implies \(p_*<p\). All thresholds except \(\chi_p\) take the same values at \(p_*,p\): any other join-irreducible below \(p\) is below \(p_*\). Therefore an interpretation omitting \(\chi_p\) fails to distinguish these two native selections.

This proves that an unknown faithful dictionary of any finite size consists precisely of all the derived thresholds, possibly repeated and supplemented by constants. No graph interpretation has been guessed, enumerated or assumed. ∎

## 3. Discovering whether the score fits the candidate method

Set \(p=|P|\), and form columns indexed by native selections:

\[
U=\big[1,\chi_q:q\in P\big],\qquad
V=\big[\chi_q(1-\chi_r):q,r\in P,\ q\ne r\big].
\]

Solve the exact rational feasibility problem

\[
\boxed{
f(x)=C+\sum_{q\in P}a_q\chi_q(x)
 +\sum_{q\ne r}c_{qr}\chi_q(x)(1-\chi_r(x)),\quad c_{qr}\ge0,
}
\tag{2}
\]

for every native \(x\). The constant and unary coefficients are unrestricted rationals. This has \(|L|\) equations and \(1+p+p(p-1)\) coefficients before splitting free variables.

### Why this is necessary for the entire comparison class

By Theorem 1, every candidate Boolean coordinate is a derived threshold or a constant. A directed cut arc contributes its capacity times \(h_v(x)(1-h_w(x))\). Substitute the threshold classification into every arc. Arcs between repeated equal thresholds vanish; repeated threshold pairs aggregate with nonnegative coefficients; constant coordinates contribute constants or unary terms. The result is exactly (2).

Consequently, adding arbitrarily many redundant interpreted vertices cannot evade this test. The procedure has normalized an unbounded-size class of candidate dictionaries and graphs to one finite cone problem. This is the structural step that bounded adapter enumeration does not supply.

### A finite rejection certificate

If (2) is infeasible, the procedure returns a rational vector \(y\), indexed by native selections, satisfying

\[
U^{\mathsf T}y=0,\qquad V^{\mathsf T}y\ge0,\qquad f^{\mathsf T}y<0.
\tag{3}
\]

For a supposed decomposition \(f=Ua+Vc\), the first two relations would give \(y^{\mathsf T}f=y^{\mathsf T}Vc\ge0\), contradicting the last one. Checking these finite equalities and inequalities proves rejection; no unsuccessful unbounded search is involved.

The executable uses exact rational Phase-I simplex with Bland's terminating pivot rule [2]. It returns either rational coefficients satisfying every equation or a row satisfying (3), and checks the result with exact arithmetic. It does not interpret a floating-point solver status as proof. Its particular simplex implementation is not claimed polynomial-time; see §10.

## 4. Constructing and running the method

### Theorem 2: exact synthesis, every returned cut, and native negatives

The comparison class in §1.3 admits an interpretation if and only if the lattice tests and (2) succeed. On success, the following construction works for every native interval and every minimum cut the candidate method may return.

Use target vertices \(\{s,t\}\sqcup P\); the disjoint union means terminals are distinct from every native identifier. Add the soft arcs:

| Derived coefficient | Target arc | Capacity |
|---|---|---:|
| \(a_q>0\) | \(q\to t\) | \(a_q\) |
| \(a_q<0\) | \(s\to q\) | \(-a_q\) |
| \(c_{qr}>0\) | \(q\to r\) | \(c_{qr}\) |

Let

\[
K=\sum_q\max(-a_q,0),\quad
W=\sum_q|a_q|+\sum_{q\ne r}c_{qr},\quad M=W+1,\quad\kappa=C-K.
\]

For every cover relation \(q<r\) in \(P\), add \(r\to q\) of capacity \(M\). Such an arc penalizes selecting \(r\) without selecting its prerequisite \(q\). A subset is an ideal exactly when no such arc crosses its cut: the cover relations generate the finite order.

For an ideal \(I=\eta(x)\), write \(S=\{s\}\cup I\). The hard arcs contribute zero and the soft arcs give

\[
\operatorname{cap}(S)
=\sum_q a_q\chi_q(x)+K+
  \sum_{q\ne r}c_{qr}\chi_q(x)(1-\chi_r(x))
=f(x)-\kappa.
\tag{4}
\]

Every ideal cut has capacity at most \(W\). Every nonideal cut crosses a hard arc, hence has capacity at least \(M>W\). An ideal exists, for example the empty ideal. **Every minimum cut is therefore an ideal**, not merely one specially chosen minimum cut.

Decode a returned cut by

\[
\boxed{D(S)=\bigvee_{q\in S\cap P}q.}
\tag{5}
\]

Equation (1) proves its exact native identity; equation (4) proves optimality. At most \(p\) native join lookups implement readback. The result may be used in any promised native meet/join expression. Target intersection and union have exactly those meanings. A tied optimum remains its own native selection.

### Interval requests and infeasibility

For a query \([\ell,u]\), additionally add:

- \(s\to q\) of capacity \(M\) whenever \(q\in\eta(\ell)\);
- \(q\to t\) of capacity \(M\) whenever \(q\notin\eta(u)\).

Cuts avoiding every hard arc are exactly the ideals \(\eta(x)\) with \(\ell\le x\le u\). If the interval is nonempty, one such cut costs at most \(W<M\). Thus **every** minimum cut is valid and decodes to a native interval minimizer.

If the interval is empty, every cut crosses a hard arc, so its minimum capacity is at least \(M\). Conversely, a certified minimum capacity at least \(M\) excludes a native feasible selection, since every such selection would encode to a cut costing at most \(W\). This is the required coverage argument for negative transport. The minimum-cut method has not returned “no cut”; the adapter derives native infeasibility from its certified capacity and the complete encoding.

A cheaper native obstruction is a threshold \(q\in\eta(\ell)\setminus\eta(u)\), which would have to be both selected and unselected. Such a threshold exists exactly when \(\ell\nleq u\).

For a nonempty interval, a certified minimum capacity \(v\) gives native minimum \(v+\kappa\). It excludes all native selections of score at most \(b\) precisely when \(v+\kappa>b\). An adapter rejection from (3) is a different statement and never implies that the native task has no solution.

The base graph, without temporary interval penalties, remains the score diagram for later selections. If a later meet/join result lies outside the interval just queried, its native score is read from that base graph using (4). ∎

## 5. Fresh application: maintenance-period selections

An independent worker supplied the native fixture before the engine was implemented. The fixture supplied twelve period identifiers, complete gcd/lcm operation tables and the following score table. It supplied no ordered features, Boolean coordinates, target graph, capacities or decoder. Its native-only optimum was withheld until the engine returned its result. This is a test of generic derivation, not evidence of empirical superiority over direct enumeration.

| Period \(d\) | 1 | 2 | 3 | 4 | 6 | 8 | 9 | 12 | 18 | 24 | 36 | 72 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| \(f(d)\) | 5 | 4 | \(13/2\) | 4 | \(11/2\) | \(11/2\) | \(9/2\) | \(11/2\) | \(7/2\) | 7 | \(7/2\) | 5 |

The selections are the positive divisors of 72; native meet is gcd, native join is lcm, and identity is equality of integer periods. The engine uses the supplied operation tables, not integer factorization.

It derives

\[
P=\{2,3,4,8,9\},\qquad 2<4<8,\quad 3<9.
\]

It then derives the score decomposition

\[
f(d)=5-\chi_2(d)+\tfrac32\chi_3(d)
       +\tfrac32\chi_8(d)-2\chi_9(d).
\tag{6}
\]

The coefficient of \(\chi_4\) is zero. This particular independent score is modular; no pair term was needed. Pair terms are exercised by the separate exhaustive two-coordinate score checks in §12.

The actual network has soft arcs

\[
s\to2:1,\quad s\to9:2,\quad3\to t:\tfrac32,\quad8\to t:\tfrac32,
\]

and order arcs \(4\to2\), \(8\to4\), \(9\to3\), each of capacity 7. Here \(W=6\), \(M=7\) and \(\kappa=2\).

![Synthesized maintenance-period network and actual returned cut](figures/derived_period_network.png)

The implementation actually returns

\[
S=\{s,2,3,9\},\quad\operatorname{cap}(S)=\tfrac32.
\]

The accompanying flow sends \(3/2\) units along \(s\to9\to3\to t\). It respects capacities and has the same value as the cut, proving minimum capacity. Native readback computes

\[
D(S)=\operatorname{lcm}(2,3,9)=18,\qquad f(18)=\tfrac32+2=\tfrac72.
\]

Another lawful minimum cut adds vertex 4, giving native period 36. Exhaustive checking of all 32 cuts found exactly these two native minimizers. Their subsequent native uses differ:

\[
\gcd(18,12)=6,\qquad\gcd(36,12)=12.
\]

The readback therefore returns the actual selected period; it does not replace both witnesses by their common score.

The original fixture requested unconstrained optimization and subsequent gcd/lcm uses. The larger interval API was separately declared after the first fixture run; the original input was not retrospectively changed. An independent arithmetic checker then evaluated all 144 pairs \((\ell,u)\), using \(\ell\mid d\mid u\), without the derived graph. There are 60 nonempty intervals and 84 empty intervals. The engine agrees on every interval of the original and renamed inputs. The stronger interval service explains why all-state score preservation is a useful contract; it is not silently assumed to follow from the original unconstrained request.

### Harmless re-description

The independent fixture also replaces all period names by opaque identifiers. The engine reruns from those tables and again derives a valid interpretation. The checker verifies all native operation equations under the supplied renaming and the complete set of decoded optima.

In general, a native isomorphism sends join-irreducibles to join-irreducibles and commutes with \(\eta\). Therefore it preserves cone feasibility and the set of native answers. A pivot order or tie choice may produce a different weighted graph or choose another tied optimum. Literal graph-layout equality is not the invariance claim.

## 6. An apparently adequate test that the reuse contract rejects

Change only \(f(6)\) from \(11/2\) to \(6\). Every unconstrained threshold question “does some selection have score at most \(b\)?” still has the same answer: the minimum remains \(7/2\). The complete unconstrained argmin set also remains \(\{18,36\}\).

Nevertheless,

\[
f(2)+f(3)-f(2\wedge3)-f(2\vee3)
=4+\tfrac{13}{2}-5-6=-\tfrac12.
\tag{7}
\]

Every directed cut feature is submodular under intersection and union. For the indicator of one arc \(q\to r\), its difference between the two sides is exactly

\[
[q\in A\setminus B,\ r\in B\setminus A]
 +[q\in B\setminus A,\ r\in A\setminus B]\ge0.
\]

Thus its indicator satisfies

\[
g(A)+g(B)\ge g(A\cap B)+g(A\cup B).
\]

Nonnegative sums preserve the inequality. Meet/join preservation transfers it to the native selections. Thus (7) rejects every exact-score interpretation in the stated class.

A normalized certificate of type (3) is

\[
y(1)=-2,\quad y(2)=2,\quad y(3)=2,\quad y(6)=-2,
\]

with all other entries zero. It annihilates the constant and unary columns, is nonnegative on every pair-cut column, and has \(y^{\mathsf T}f=-1\). The program also emits and verifies a certificate chosen by its exact simplex run.

The lost promise is concrete. The old graph returns 18; a legal subsequent gcd with 12 returns 6. The old graph assigns that selection score \(11/2\), while the changed native score is 6. An interval query \([6,6]\) exposes the same error.

**For the original unconstrained optimization task alone, the old graph still works.** Looking up the changed score natively also supplies the correct later score, but that lookup replaces the promised graph-based score reading and its cost must be charged. Rejection here concerns the richer interpretation contract, not all possible uses of minimum cut.

### Corrections and restrictions

One valid restriction is the native interval \([18,72]=\{18,36,72\}\). It is a chain and excludes the changed period. Rerunning the derivation produces an exact unary model for this restricted task. Another correction is to keep a direct native score lookup and weaken the graph's score promise.

Adding independently optimized graph vertices cannot repair the submodularity violation while preserving the same native lattice coordinates and exact score. If \(f(x)=\min_z F(\eta(x),z)\) for a submodular cut function \(F\), choose minimizing \(z_x,z_y\). Submodularity gives

\[
f(x)+f(y)\ge
F(\eta(x\wedge y),z_x\wedge z_y)+
F(\eta(x\vee y),z_x\vee z_y)
\ge f(x\wedge y)+f(x\vee y).
\]

Equation (7) contradicts this too. A change of task, scoring promise, source score or candidate method is required.

### A rejection that auxiliary vertices do repair

On the native three-bit Boolean lattice, set \(f(x,y,z)=-xyz\). Every expression in (2) has degree at most two, so its third alternating difference is zero. Here

\[
f(111)-f(110)-f(101)-f(011)+f(100)+f(010)+f(001)-f(000)=-1.
\]

These eight signs form another exact separating certificate. This rejects the no-latent-coordinate class even though the function is submodular.

The larger class allowing one optimized Boolean variable \(u\) succeeds:

\[
-xyz=\min_{u\in\{0,1\}}u(2-x-y-z).
\]

Use arcs \(s\to u\), \(u\to x\), \(u\to y\), \(u\to z\), all of capacity 1. Their cut cost is \(1+u(2-x-y-z)\). Subtract 1 and minimize over \(u\). Every globally optimal cut projects to a native optimum; readback ignores \(u\). Distinct target cuts can now denote the same native selection. The coordinate \(u\) is not promised to be a native selection test preserving both native operations. This is a change of comparison class, not a counterexample to Theorem 2. The executable checks the displayed identity for all eight native assignments and both values of \(u\).

## 7. Deriving a route interpretation without a supplied projection

The path method has a different input contract: a finite deterministic action-labelled directed graph, a start, goals, and optionally an exact length or a finite regular trace monitor. A lawful positive output is an ordered action path satisfying the query. A negative output includes a successor-closed reachable set disjoint from the accepting states. A length monitor is part of the compiled query and its state cost is charged.

The native input is a finite set \(X\), partial deterministic operations \(\delta_a:X\rightharpoonup X\), an exact start, and typed observations \(o(x)\). The reader may inspect observations and continue with the named operations. Goal predicates are included among the observations that the interpretation must preserve.

Selections in a returned path are indexed by **integer path position plus the retained native start**. They denote the exact native state reached by that prefix. A displayed vertex without that history is not promised to name one native state. Readback retains the native transitions and costs one lookup per replayed action.

Starting from equality of observations and goal flags, repeatedly split native classes according to

\[
\operatorname{sig}_{i+1}(x)=
\left(o(x),\left[\begin{cases}
\bot&\delta_a(x)\text{ undefined},\\
[\delta_a(x)]_i&\text{otherwise}
\end{cases}\right]_{a}\right).
\tag{8}
\]

The symbol \(\bot\) denotes disabledness, not a native state or an implicit self-loop. There are at most \(|X|-1\) strict refinements. The final equivalence \(\equiv\) preserves observations, enabledness and the class of every successor. It therefore defines a deterministic quotient graph without assuming a projection.

For every action word \(w\), induction gives

\[
\bar\delta_w([x])\text{ defined}\iff\delta_w(x)\text{ defined},\qquad
\bar\delta_w([x])=[\delta_w(x)].
\tag{9}
\]

Thus **every** lawful quotient path from the encoded start has a unique native replay with the same action word and observations. Every native path also projects. Positive witnesses and certified negative results both transport. An exact-length query is enforced by a counter from 0 through the requested length; the empty path is not a one-lap witness.

The quotient is coarsest among uniform deterministic state maps preserving every stated future operation and observation. Any such map's kernel refines the initial observation partition and, inductively, every split in (8). If the derived quotient has more than \(B\) vertices, no map in this class fits a \(B\)-vertex base graph. This is a rejection of uniform operational quotients, not arbitrary task-specific encodings or encodings with uncharged target memory. Individual distinguishing continuations give finite lower-bound certificates.

This construction is finite behavioral minimization, related to the strong-preservation methods in [4]. It is not claimed as a new minimization algorithm. Its role here is to expose the exact path-position readback and access conditions that a decision-only account omits.

### Triangle diagnostic

Name native states \(v_i\), where \(v\in\{0,1,2\}\) is a base position and \(i\in\{0,1\}\) is a track. The untwisted operation preserves \(i\) on all three edges. The twisted operation changes \(i\) on the edge from position 2 to position 0. Native start is \(0_0\). The task requires exactly three steps and equality of the final native state with that start.

![Untwisted and twisted tracks over the same triangle](figures/triangle_native_endpoints.png)

The engine receives native transitions and the return-to-start predicate, not the base projection. On the reachable native states, (8) derives respectively three and six classes for preserving all future return observations. A separate exact-length-3 monitor imposes the actual one-lap request. The actual candidate results are:

| Native source | Actual path-method result | Native readback |
|---|---|---|
| Two disjoint triangles | `next; next; next` | \(0_0,1_0,2_0,0_0\) |
| One six-cycle | Certified `no_path` for exact length 3 | The sole three-step word ends at \(0_1\), so it is not a witness. |

The six-cycle's negative certificate is the closed reachable set in the quotient/length-monitor product, with no accepting state. Six steps return to the start, but answer a different query. The three-versus-six minimum is for the **uniform future-observation contract**, not a minimum encoding size for only the single three-step yes/no question.

### Fresh native mechanism

A second independent fixture supplies sixteen native records

\[
(d,c,p),\quad d\in\{0,1,2,3\},\ c\in\{\text{released},\text{engaged}\},\ p\in\{A,B\}.
\]

The observations are the home lamp \([d=0]\) and clutch status. The actions engage/release the clutch, advance one detent when engaged, calibrate to detent 1 when released, and flip the plate when released. The task is to reach home with the clutch released from \((2,\mathrm{released},A)\).

The first source treats the plate as decorative. Refinement derives eight classes: the plate is irrelevant to every promised future observation. The engine returns

\[
\text{engage; advance; advance; release},
\]

with exact native replay

\[
(2,R,A),(2,E,A),(3,E,A),(0,E,A),(0,R,A).
\]

The reader can select zero-based path index 2 and recover exactly \((3,E,A)\), including plate A, because replay retained the native start. Returning only its quotient vertex would lose the plate identity.

The changed source makes plate B reverse the direction of advance. Immediate observations, enabledness, start and goals are unchanged. Both sources are strongly connected: all 256 ordered native-state reachability questions have the same positive answer. The same displayed four-action route still succeeds from the supplied start.

Nevertheless, refinement now derives sixteen classes. From a released state, `calibrate; engage; advance` reaches detent 2 with plate A and detent 0 with plate B. Thus the two plate states no longer agree on promised continuations. If the reusable path method has an eight-vertex base-graph budget, the first source passes and the second fails within the declared uniform-quotient class. The independent native checker confirms these distinctions without using the synthesized quotient.

## 8. The square diagnostic: values, selections and lawful tie outputs

Let native selections be \(V=\{0,1\}^2\), and let the candidate maximize a linear objective on \(P=[0,1]^2\). For every vector \(c\),

\[
\max_{v\in V}c\cdot v=\max_{z\in P}c\cdot z
=\max(0,c_1)+\max(0,c_2).
\]

The equality follows by optimizing the two coordinates independently, or by expressing every square point as a convex combination of corners. It settles all optimal-value queries.

![Native corners and an admissible relaxed midpoint optimum](figures/square_value_and_witness.png)

For \(c=(1,0)\), the midpoint \(z=(1,1/2)\) is a lawful optimum. Under a value-only contract, choose \((1,0)\); it has the same value. More generally, set coordinate \(i\) to 1 when \(c_i>0\), to 0 when \(c_i<0\), and choose either endpoint when \(c_i=0\). This decodes every relaxed optimizer into some native optimizer while preserving value.

Under the stronger contract preserving the returned point's other coordinate, a decoder would need a native corner with \(x=1\), \(y=1/2\). There is none. Access to the complete native specimen cannot manufacture it.

Restricting the method to return a vertex repairs the stronger contract, but refines its admissible-output relation. A particular deterministic vertex-returning implementation can therefore succeed where the original arbitrary-optimum contract fails. Allowing value-preserving rounding weakens the reader's promise. Enlarging the native selection set to the filled square changes the subject. These are distinct corrections.

Native infeasibility does follow from infeasibility of a relaxation that includes every native selection: the inclusion supplies coverage. Feasibility, equality of optima and recovery of a specified point are different directions and require different arguments.

## 9. What the available information determines

### General finite readback test

Let \(t\) be all information available during readback, including retained history and the current candidate output \(b\). Let \(I_{t,b}\) be the native inputs compatible with that information and with \(b\) being a lawful candidate return. Let \(W(i,b)\) be the acceptable native witnesses, including every preservation obligation.

A single deterministic readback value works on that information class exactly when

\[
\bigcap_{i\in I_{t,b}}W(i,b)\ne\varnothing.
\tag{10}
\]

For finite explicitly available sets this condition is decidable and supplies a choice. The necessity is that the decoder receives the same arguments for every compatible input; sufficiency is to select a member of each nonempty intersection. This is an access audit, not the structural discovery step of §§2–4. With infinite descriptions, existence of a set-theoretic choice does not automatically give an effective decoder.

For a deterministic implementation, quantify only over its actual outputs. For an arbitrary-answer contract, quantify over every lawful output. Existence of one decodable output does not guarantee that a black-box implementation will return it. A filter that rejects bad outputs is a partial decoder unless a terminating selection/retry guarantee is separately proved.

### Realizable indistinguishability witnesses

If the only track-source oracle answers projected base-vertex reachability from the start, the two track systems give identical answers to every permitted query. Yet the fixed base word `next` repeated three times closes natively in only one. No adaptive use of that oracle separates them. One extra realizable test—perform the three lifted transitions and compare the resulting native identifier with the retained start—does separate them. It costs three transition evaluations and one equality test. In the twisted case it detects the nonexistent witness; it does not turn that word into a native closed lap.

If the only square-source oracle gives optimal linear values, the native corners and the filled square have identical answers for every objective, while literal readback of all square optima works only for the latter. The finite sets \(V\) and \(V\cup\{(1,1/2)\}\) similarly agree on every linear optimum value but disagree about readback of the particular midpoint. A membership probe at that midpoint is one realizable additional bit. For the finite pair, it settles that particular output; it does not settle every point on the edge. That distinction avoids confusing one-output and all-output guarantees.

In the route engine, the retained start plus transition access supplies a different missing distinction: it identifies the native state at each selected path index. If only the quotient vertex survives and its equivalence class has several native states, exact native identity cannot be recovered uniformly without additional information. Retaining a native identifier at every displayed step permits constant-time indexed readback, but costs one identifier per step; replay uses less retained history and costs the prefix length.

## 10. Costs and comparisons

Write \(n=|L|\), \(p=|P|\), and let rational bit lengths be charged separately from table lookups and arithmetic counts.

| Stage | Cost and retained information |
|---|---|
| Materialize native input | Complete enumeration, \(2n^2\) operation entries and \(n\) exact scores; rule-evaluation cost is additional. |
| Check laws and derive thresholds | \(O(n^3)\) table operations with the direct algorithms provided; \(O(np)\) threshold bits. |
| Derive capacities | Rational feasibility with \(n\) equations and \(2(p+1)+p(p-1)\) nonnegative variables after splitting free coefficients. |
| Implemented exact feasibility | Bland Phase I; finite but no polynomial pivot bound claimed. Its dense tableau and row-transform matrices use \(O(n(p^2+n))\) rational entries. |
| Construct the graph | \(p+2\) vertices and \(O(p^2)\) arcs; \(O(p^2)\) arithmetic and order checks once the structure is available. |
| Translate one interval | \(O(p)\) clamp decisions using precomputed threshold bits; cloning a dense network also costs \(O(p^2)\). |
| Execute the provided cut solver | Exact Edmonds–Karp. Its dense scans give an \(O((p+1)^5)\) worst-case arithmetic bound here; rational arithmetic costs are additional. [3] |
| Verify a flow/cut certificate | \(O(p^2)\) arithmetic for capacity bounds, conservation and cut equality. |
| Decode one selection | At most \(p\) native join lookups; no native optimization. Native table access remains charged. |
| Alternative source-free readback | Retain \(\eta(x)\mapsto x\) for all \(x\), using \(O(n(p+\log n))\) bits apart from dictionary overhead and native label lengths. |

The feasibility problem is a rational LP, so an alternative polynomial-time rational LP algorithm can implement the structural criterion. That is not a runtime claim about the included simplex code.

For one native score table, direct minimization takes \(O(n)\) score comparisons and returns a native identifier immediately. The twelve-period demonstration has **no claimed computational advantage over that baseline**. Solving the task and drawing its answer is sufficient for the weaker single-answer contract. It is not a construction of the promised all-selection score diagram or reusable meet/join interface.

For \(Q\) subsequent interval requests with a fixed score, compare

\[
T_{\rm derive}+Q(T_{\rm translate}+T_{\rm cut}+T_{\rm readback})
\quad\text{with}\quad Q\,T_{\rm native\ scan}.
\]

Reuse is a time benefit only if the per-query right-hand saving is positive and repays preprocessing. Direct indexes, cached answers and a native implementation of the same structure are stronger baselines than scanning; no universal speed advantage is asserted. The supplied exact diagram certifies method applicability and exposes native score/selection semantics, independently of whether deployment should choose it for speed.

For \(N\) native transition states and \(A\) named actions, naive route refinement has at most \(N-1\) strict rounds, each examining \(NA\) successor entries and \(N\) observation-class identifiers. After reading and interning observations, deterministic signature sorting gives \(O(N^2(A+1)\log(N+1))\) time and \(O(N(A+1))\) records. Parsing, sorting keys and interning arbitrary-size typed observations, and storing native identifiers, incur their actual input-size costs in addition. The provided code groups signatures with Python dictionaries rather than claiming their worst-case behavior equals deterministic sorting. A query monitor with \(k\) states can multiply the graph by \(k\). Native replay of a path of length \(r\) costs \(r\) transition lookups and emits \(r+1\) native states if the whole trace is requested. The independent pairwise lower-bound checks are verification overhead, not required to run the path method.

### Comparison with the specified baselines

| Baseline | Relation to this result |
|---|---|
| Direct solution / answer-first encoding | Wins for the small unconstrained fixtures on preprocessing cost. Does not by itself satisfy the stronger reusable diagram contract. |
| Bounded exhaustive adapter search | Can decide a genuinely finite table/program class. A code-length bound without an execution/verification bound need not make search decidable. Here the prime-filter theorem collapses an **unbounded-size** dictionary class before the finite cone test. |
| Known reductions and equivalences | Birkhoff coordinates, graph-cut energy constructions and behavioral minimization are established. [1,4,5] The result combines them with exact source-side contracts and all-output/negative transport; no literature novelty claim is made. |
| Recognizing a fixed graphical language, Q32 | Q32 derives inverse translations into a specified junction geometry. This task instead derives whether a chosen optimizer's admissible outputs and costs support specified native operations and witnesses; it needs no equivalence of the entire subject with a graphical theory. [6] |
| Bounded display synthesis, Q119 | Q119 supplies finite synthesis and cost models, and already treats residual-language minimization. The route engine is a diagnostic specialization, not a replacement for that contribution. The main cut theorem adds score compatibility and elimination of arbitrary redundant dictionaries. [7] |
| Matching interpreted views, Q158 | Its prime-threshold and incidence reconstructions are directly relevant. The extra test here determines whether an independent method's capacity semantics fits the native score and whether every admissible method output decodes. Having the dictionary alone does not establish either fact. [8] |

## 11. Why an unrestricted total procedure is impossible

For a program index \(e\), give the native subject the decidable witness predicate

\[
W_e(n)\iff\text{program }e\text{ halts within }n\text{ steps}.
\]

Membership is decidable by a bounded simulation. Let the candidate method have one fixed valid input and always return a single symbol \(\star\). A total correct decoder from that return into a native witness exists exactly when \(e\) halts: when it halts, some constant \(n\) is a decoder; when it does not, no native witness exists.

A total sound and complete applicability decider on these unrestricted rule-defined subjects would therefore decide halting. Such a decider cannot exist [9]. This is about unbounded computable adapters, not the finite table class solved above. Enumerating \(n\) eventually finds a witness in a halting case; running forever in the other case produces no rejection certificate.

The finite theorem avoids this obstruction by receiving a complete finite native domain, total finite tables and rational scores. Its negative certificates are explicit finite witnesses of violated laws or inequalities, rather than lack of success in an unbounded search.

## 12. Executable evidence and completion ledger

Run the complete derivation from this directory with Python 3.10 or later:

```bash
python3 q170.py --fixtures . --output results.json
python3 verify_fresh_native.py
```

The engine uses only the Python standard library. Figure regeneration additionally uses Matplotlib:

```bash
python3 make_figures.py
```

The generic entry points also accept a single native instance:

```bash
python3 q170.py --lattice examples/period_schedule.json --output one_period_result.json
python3 q170.py --lattice examples/period_schedule.json --lower period_6 --upper period_6 --output singleton_result.json
python3 q170.py --routes examples/decorative_plate.json --output one_route_result.json
```

These are complete commands against included inputs. The CLI permits arbitrary valid native instances of the same schemas. The engine does not consult the fixture's descriptive integer-period metadata when deriving thresholds, capacities or decoding.

The recorded run established:

- Every one of the 32 cuts in each accepted period network was checked; exactly 12 were native ideals and exactly two decoded to native optimum selections.
- All 144 intervals in each accepted original/renamed period instance were compared with direct native optimization: 60 feasible, 84 infeasible.
- The changed-score instance produced an exact separating certificate while retaining the original native optimum value and minimizers.
- All \(3^4=81\) scores in \(\{-1,0,1\}\) on the two-bit native lattice were compared with the independent exact criterion \(f(01)+f(10)\ge f(00)+f(11)\): 50 accepted, 31 rejected. Every accepted graph's cuts were checked.
- The nondistributive five-element diamond produced an explicit distributivity counterexample.
- The cubic source produced a verified rejection certificate; all eight native assignments verified the one-auxiliary correction.
- The two track sources returned respectively an actual three-action witness and a checked negative result for that exact length.
- The fresh mechanism, its opaque renaming and its changed transition rule produced 8, 8 and 16 behavioral classes. Pairwise continuation checks certify the distinctions.
- The independent native audit confirms the optima, traces, native renamings, all 144 arithmetic interval requests for all three score tables, and all 256 reachability questions in both mechanism sources.
- Typed-observation and terminal-name regression checks prevent different JSON readings or a native identifier named like a terminal from being incorrectly identified.

Finite tests check the implementations and examples. The theorems above supply the all-input and all-lawful-output guarantees.

| Requested issue | Resolution |
|---|---|
| Start with both contracts | §1 specifies native identity, later uses, target hypotheses, allowed returns and retained access. |
| Derive before knowing the translation | §2 reconstructs thresholds and eliminates every unknown finite meet/join dictionary; §3 derives capacities or a rejection certificate. |
| Apply the method and inspect/reuse a witness | §5 gives the actual returned cut, matching flow, period 18, and subsequent gcd; files reproduce the run. |
| One result versus every result | §4 proves every minimum cut decodes; §§7–9 specify path and relaxed-output quantifiers. |
| Decline and negatives | §§1.2 and 4 separate decline, adapter rejection, native interval infeasibility and native threshold failure. |
| Lost native distinction and correction | §§6–9 give concrete failed score transport, missing auxiliary features, track endpoint identity, midpoint identity and permitted repairs. |
| Harmless re-description | §§5 and 7 plus the independent native renamings preserve applicability and native semantics. |
| Apparently adequate tests that miss applicability | Unchanged global minima in §6 and unchanged full native reachability in §7. |
| Fresh unsupplied interpretation | Native period and mechanism fixtures were independently supplied without encodings or decoders. |
| Incomplete information | §9 gives indistinguishable sources and realizable additional probes with explicit costs. |
| No general impossibility from failed search | Rejections use finite certificates; §11 proves the actual unrestricted undecidability boundary. |
| Compare costs and prior work | §10 includes preprocessing, translation, execution, readback, information retention and all requested baselines. |

## References

1. Matthew Doty, **Birkhoff's Representation Theorem for Finite Distributive Lattices**, Archive of Formal Proofs, 2022. [Formalization](https://isa-afp.org/entries/Birkhoff_Finite_Distributive_Lattices.html). Original: Garrett Birkhoff, **Rings of sets**, Duke Mathematical Journal 3 (1937), 443–454, [DOI](https://doi.org/10.1215/S0012-7094-37-00334-X).
2. Robert G. Bland, **New Finite Pivoting Rules for the Simplex Method**, Mathematics of Operations Research 2(2) (1977), 103–107. [Publisher](https://pubsonline.informs.org/doi/abs/10.1287/moor.2.2.103), [paper](https://web.ist.utl.pt/mcasquilho/acad/or/ftp/1977MathOR_Bland.pdf).
3. Jack Edmonds and Richard M. Karp, **Theoretical Improvements in Algorithmic Efficiency for Network Flow Problems**, Journal of the ACM 19(2) (1972), 248–264. [Paper](https://web.eecs.umich.edu/~pettie/matching/Edmonds-Karp-network-flow.pdf).
4. Francesco Ranzato and Francesco Tapparo, **Generalized Strong Preservation by Abstract Interpretation**, 2004, revised 2006. [Paper](https://arxiv.org/abs/cs/0401016).
5. Vladimir Kolmogorov and Ramin Zabih, **What Energy Functions Can Be Minimized via Graph Cuts?**, IEEE TPAMI 26(2) (2004), 147–159. [Author page and prior-work note](https://pub.ista.ac.at/~vnk/papers/WHAT_ENERGIES.html), [paper](https://www.robots.ox.ac.uk/~cvrg/trinity2005/kolmogorov_zabih_pami04.pdf). The reference already gives graph-cut characterizations and constructions; those facts are not claimed as new here.
6. Project result **Q32: Deriving a strict junction geometry**, at supplied revision `e466b5a`. [Source](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/e466b5a/archive/docs/research/addressed/Q32.md).
7. Project result **Q119: Discovering task displays across presentations**, at supplied revision `e466b5a`. [Source](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/e466b5a/archive/docs/research/addressed/Q119.md).
8. Project result **Q158: Recovering selections across independently described views**, at supplied revision `e466b5a`. [Source](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/e466b5a/archive/docs/research/addressed/Q158.md).
9. A. M. Turing, **On Computable Numbers, with an Application to the Entscheidungsproblem**, received 1936, published 1937. [Publisher](https://academic.oup.com/plms/article-abstract/s2-42/1/230/1491926), [paper](https://theory.stanford.edu/~trevisan/cs172-07/turing36.pdf).
