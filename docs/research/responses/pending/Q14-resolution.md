# Q14 resolved: finite directed coherence is undecidable under termination and confluence

## 1. Result

**There is no algorithm with the specification in Q14-request-01.**

More precisely, there is an effective construction sending a deterministic Turing machine \(M\), to be run on blank input, to a finite rooted port-graph rewriting system \(R_M\) such that

\[
M\text{ halts on blank input}
\quad\Longleftrightarrow\quad
R_M\text{ admits a finite basis of the requested forward-path equations}.
\tag{1}
\]

Every constructed system terminates and is confluent on **all** finite connected rooted graphs over its palette. These facts do not depend on whether \(M\) halts. In fact, if \(f(X)\) is the number of vertices of a specified fuel type in an initial graph \(X\), every rewrite history from \(X\) has at most \(f(X)+3\) steps.

The proof below establishes both implications in (1), gives the finite basis in the halting case, and excludes every possible finite basis in the nonhalting case. It uses no cancellation and no inverse rewrite steps. The parallel paths used for the obstruction end at reducible states.

### Root modes

Every rule in the construction has just the allowed root mode that places the distinguished root at its controller vertex. It has no exterior-root mode. This is a restriction in the finite rule list, not a restriction on the input states. It uses the explicit root-mode convention in §2.1 of the realization theorem linked in the request: the allowed root modes belong to the rule data. [R1]

Consequently, a controller-shaped vertex away from the distinguished root is inert. A graph with any other type at its distinguished root is also inert unless a rule below explicitly applies there. Arbitrary malformed graphs remain in the state space and are covered by the termination and confluence proofs.

## 2. What the cited Squier theorem establishes

Guiraud–Malbos distinguish the free 2-category \(\Sigma^*\), whose 2-cells are forward rewrite histories modulo exchange, from the free \((2,1)\)-category \(\Sigma^\top\), which also has inverses of rewrite cells. Their Theorem 4.3.2 constructs a homotopy basis of \(\Sigma^\top\). In Step 3 of its proof, an equation involving a normalization suffix is converted into an equation before that suffix by using its inverse. [R2, §§2.4.3–2.4.4 and 4.3]

Q14 permits equations to be used symmetrically, but does not invert the rewrite steps themselves. It therefore does not license that argument. The reduction below proves the required negative result directly, without transferring a theorem through a change of invertibility or a change of contexts.

## 3. A deterministic machine with a finite fuel supply

Fix a deterministic Turing machine

\[
M=(Q,\Gamma,q_0,q_h,\sqcup,\delta),
\]

where \(Q\) and \(\Gamma\) are finite, \(q_h\) is the halting state, \(\sqcup\) is blank, and

\[
\delta:(Q\setminus\{q_h\})\times\Gamma
\longrightarrow Q\times\Gamma\times\{\mathsf L,\mathsf R,\mathsf S\}
\]

is total. The direction \(\mathsf S\) means that the head stays at its current tape cell. Nothing depends on permitting this direction; it merely shortens some examples.

Store the currently scanned symbol in the finite control. Store the tape strictly to the left and right of the head as two finite stacks, with the nearest symbol at the head of each list. Symbols beyond either finite list are blank. The initial configuration is

\[
(q_0,\sqcup,[],[]).
\]

Here is the complete transition table for the stack data. In each row the indicated entry of \(\delta(q,a)\) supplies \(q'\) and \(b\).

| Machine direction | Stack condition | New configuration |
|---|---|---|
| \(\mathsf R\) | \(R=x::R'\) | \((q',x,b::L,R')\) |
| \(\mathsf R\) | \(R=[]\) | \((q',\sqcup,b::L,[])\) |
| \(\mathsf L\) | \(L=x::L'\) | \((q',x,L',b::R)\) |
| \(\mathsf L\) | \(L=[]\) | \((q',\sqcup,[],b::R)\) |
| \(\mathsf S\) | any \(L,R\) | \((q',b,L,R)\) |

Each row writes the old current cell and then chooses the new current cell, so induction on the number of transitions proves that this is exactly the tape computation of \(M\).

One fuel vertex will be consumed for every transition in this table. Success will mean that the fuel supply ends while the machine state is still nonhalting. Success does **not** mean that \(M\) halts.

## 4. The finite port-graph presentation

### 4.1 Vertex types

Use the following finite palette. Every listed port has capacity one. The tag \(d\) means the failed simulation copy; it is not a root-mode symbol.

| Vertex type | Parameters | Named ports |
|---|---|---|
| \(S\) | none | \(f\) |
| \(F\) | none | \(\mathrm{in},\mathrm{out}\) |
| \(E\) | none | \(\mathrm{in}\) |
| \(L_b,R_b\) | \(b\in\Gamma\) | \(\mathrm{in},\mathrm{out}\) |
| \(Z_L,Z_R\) | none | \(\mathrm{in}\) |
| \(C^c_{q,a}\) | \(q\in Q,a\in\Gamma,c\in\{0,1,d\}\) | \(f,\ell,r\) |
| \(G_{q,a},D_{q,a}\) | \(q\ne q_h,a\in\Gamma\) | \(f,\ell,r\) |

The type \(S\) starts a computation. Vertices \(F\) supply fuel, and \(E\) ends the fuel list. The types \(L_b,R_b\) store stack symbols; \(Z_L,Z_R\) end the respective stacks. The types \(C^0,C^1\) are two distinct colored simulations. The type \(C^d\) is the failed copy. The types \(G,D\) are distinct final controller types.

Every matched fragment below includes its controller at the distinguished root, and the replacement controller is the distinguished root afterward. No rule acts in a root mode other than this one.

### 4.2 Initialization

For each \(c\in\{0,1,d\}\), include one named rule \(i_c\):

- Its source is the root vertex \(S\), with attachment name \(u\) at port \(f\).
- Its target has a root \(C^c_{q_0,\sqcup}\), a fresh \(Z_L\), and a fresh \(Z_R\).
- The target internal wires join the controller's \(\ell\) port to \(Z_L.\mathrm{in}\), and its \(r\) port to \(Z_R.\mathrm{in}\).
- The attachment named \(u\) is at the target controller's \(f\) port.

Thus the exterior fuel wire is retained, and both work stacks are freshly initialized. No pre-existing work data can affect a computation started by \(i_c\).

### 4.3 Simulation rules

For every transition-table row and every \(c\in\{0,1,d\}\), include the indicated local rule. Its source requires a wire from the controller's \(f\) port to \(F.\mathrm{in}\). It deletes this \(F\) vertex, and moves the attachment formerly at \(F.\mathrm{out}\) to the replacement controller's \(f\) port.

The stack part of the rule is exactly the table in §3. To specify the attachment bijections completely, the five cases are as follows. Each attachment name refers to the same retained exterior wire on both sides; an unoccupied attachment remains unoccupied.

**Right move with a nonempty right stack.** Suppose \(\delta(q,a)=(q',b,\mathsf R)\), and the popped right symbol is \(x\).

The source vertices are a root \(C^c_{q,a}\), an \(F\), and an \(R_x\). Its internal wires are

\[
C.f-F.\mathrm{in},\qquad C.r-R_x.\mathrm{in}.
\]

The target vertices are a root \(C^c_{q',x}\) and a fresh \(L_b\), with internal wire

\[
C'.\ell-L_b.\mathrm{in}.
\]

The boundary table is

| Attachment | Source port | Target port |
|---|---|---|
| \(u\) | \(F.\mathrm{out}\) | \(C'.f\) |
| \(v\) | \(C.\ell\) | \(L_b.\mathrm{out}\) |
| \(w\) | \(R_x.\mathrm{out}\) | \(C'.r\) |

**Right move with an empty right stack.** The source vertices are \(C^c_{q,a},F,Z_R\), with internal wires \(C.f-F.\mathrm{in}\) and \(C.r-Z_R.\mathrm{in}\). The target vertices are \(C^c_{q',\sqcup},L_b,Z_R\), with internal wires \(C'.\ell-L_b.\mathrm{in}\) and \(C'.r-Z_R.\mathrm{in}\). The two boundary names are

\[
u:F.\mathrm{out}\mapsto C'.f,
\qquad
v:C.\ell\mapsto L_b.\mathrm{out}.
\]

**Left move with a nonempty left stack.** Suppose \(\delta(q,a)=(q',b,\mathsf L)\), and the popped left symbol is \(x\). The source vertices are \(C^c_{q,a},F,L_x\), with internal wires \(C.f-F.\mathrm{in}\) and \(C.\ell-L_x.\mathrm{in}\). The target vertices are \(C^c_{q',x},R_b\), with internal wire \(C'.r-R_b.\mathrm{in}\). The boundary names are

\[
u:F.\mathrm{out}\mapsto C'.f,
\qquad
v:C.r\mapsto R_b.\mathrm{out},
\qquad
w:L_x.\mathrm{out}\mapsto C'.\ell.
\]

**Left move with an empty left stack.** The source vertices are \(C^c_{q,a},F,Z_L\), with internal wires \(C.f-F.\mathrm{in}\) and \(C.\ell-Z_L.\mathrm{in}\). The target vertices are \(C^c_{q',\sqcup},R_b,Z_L\), with internal wires \(C'.r-R_b.\mathrm{in}\) and \(C'.\ell-Z_L.\mathrm{in}\). The boundary names are

\[
u:F.\mathrm{out}\mapsto C'.f,
\qquad
v:C.r\mapsto R_b.\mathrm{out}.
\]

**Stay transition.** If \(\delta(q,a)=(q',b,\mathsf S)\), the source is \(C^c_{q,a},F\), with internal wire \(C.f-F.\mathrm{in}\), and the target is \(C^c_{q',b}\). The boundary names are

\[
u:F.\mathrm{out}\mapsto C'.f,
\qquad
v:C.\ell\mapsto C'.\ell,
\qquad
w:C.r\mapsto C'.r.
\]

There are no simulation rules with machine state \(q_h\). Every simulation source and target is nonempty and connected and has at most three vertices.

### 4.4 Exhausted fuel

For \(q\ne q_h\), include the rules

\[
a_c:C^c_{q,a}\longrightarrow G_{q,a}\quad(c=0,1),
\qquad
a_d:C^d_{q,a}\longrightarrow D_{q,a}.
\tag{2}
\]

Their source and target patches also have the vertex \(E\) and the internal wire from the controller's \(f\) port to \(E.\mathrm{in}\). The attachments at \(\ell,r\) are retained by name. Only the controller type changes.

There is no exhausted-fuel rule at machine state \(q_h\). In particular, running out of fuel exactly when \(M\) first halts does not give a \(G\)-state.

### 4.5 Passing to the failed copy

At every colored controller include a root recoloring

\[
e:C^c_{q,a}\longrightarrow C^d_{q,a}
\qquad(c=0,1).
\tag{3}
\]

At every \(G\)-controller include

\[
e_G:G_{q,a}\longrightarrow D_{q,a}.
\tag{4}
\]

These rules preserve every wire and every unoccupied port. There is no rule that changes a failed controller back to a colored controller or to a \(G\)-controller. There is no rule at a \(D\)-controller.

To make (3)–(4) total on arbitrary graphs under exact internal matching, include a separate singleton-root template for each possible internal loop pattern at the three named ports. Such a pattern is either no loop or one of the three pairs of distinct ports. Keep those internal wires and use all remaining ports as named attachment slots. If the input format also splits occupied from unoccupied slots, enumerate those subsets as well. There are at most fourteen variants per recoloring. An actual graph determines exactly one variant, so this expansion creates no parallel duplicate recoloring arrows.

This is a finite, effective enumeration. It avoids assuming that malformed controller vertices have no self-loops.

### 4.6 Compliance with the input format

All rules have finite, nonempty, connected source and target fragments. Their matching is injective with exact internal incidence. The tables give a fixed bijection of attachment names and retain every exterior wire. The designated root position is explicit.

Extra internal wires or incorrectly oriented data wires may block a simulation or an exhausted-fuel rule. No repair rule is assumed. The corresponding colored and failed copies have literally the same incidence and attachment conditions, so such a match is enabled in one copy exactly when it is enabled in the other.

If an input syntax requires occupied and unoccupied attachment slots to be listed separately, apply that finite splitting to every rule and to the equations in §6, consistently on their two branches. Each actual match determines its variant uniquely. This is a finite enumeration of the same rules and equations with their admissibility conditions made explicit.

Replacing a connected matched fragment with a connected target and retaining its exterior attachments preserves connectedness: every part of the exterior that met the old fragment still meets the new one. Thus the rules act on the required state space.

The construction of this finite list from \(\delta\) is effective and does not run \(M\).

## 5. The promise holds for every \(M\)

### 5.1 Determinism apart from the specified choices

At a root of type \(C^c_{q,a}\), there is at most one applicable simulation-or-exhausted-fuel step. The root type determines \(q,a,c\), determinism of \(\delta\) determines the transition, the unique wire at \(f\) determines the candidate fuel vertex, and the unique relevant stack wire determines the candidate stack vertex. The nonempty and empty stack cases have different types. The fuel type \(F\) and end type \(E\) are different.

All vertices in a proposed match are therefore determined, and exact incidence either admits that match or rejects it. This reasoning applies equally to malformed graphs.

At a colored controller, the only other step is its unique recoloring (3). At a failed controller there is at most one step. At a \(G\)-controller there is only (4). At an \(S\)-root the only possible steps are the three initializations, with identical applicability conditions.

There is also no ambiguity from graph automorphisms. A rooted, port-name-preserving automorphism fixes the root and each of its ports. It consequently fixes the vertex at the other end of each occupied port. Induction along graph paths fixes every vertex of a connected graph. Thus all such automorphisms are identities.

### 5.2 Termination on all states

Let \(f(X)\) count **all** \(F\)-vertices of \(X\), including vertices not reachable by a valid data list from the root. Give the root types the phases

\[
\phi(S)=4,\quad
\phi(C^0)=\phi(C^1)=3,\quad
\phi(G)=2,\quad
\phi(C^d)=1,\quad
\phi(D)=0,
\]

and give other root types phase zero.

Every simulation deletes one \(F\)-vertex and creates none. Every other rule preserves \(f(X)\) and strictly decreases the root phase. Hence

\[
\bigl(f(X),\phi(\operatorname{root}(X))\bigr)
\tag{5}
\]

strictly decreases in the lexicographic order on \(\mathbb N^2\) at every step. This proves termination on every permitted finite graph.

More explicitly, a history has at most \(f(X)\) simulation steps, at most one initialization, at most one exhausted-fuel step, and at most one recoloring. Its length is therefore at most \(f(X)+3\).

### 5.3 Confluence on all states

Define \(\pi(X)\) by changing the root type \(C^0\) or \(C^1\) to \(C^d\), or changing \(G\) to \(D\), and otherwise leaving \(X\) unchanged. In particular, \(\pi\) leaves an \(S\)-root unchanged. This map changes no wire and no non-root vertex.

Every graph \(X\) rewrites to \(\pi(X)\) in zero or one recoloring steps. Every rewrite edge projects to either an identity or a step of the following deterministic subsystem:

- at an \(S\)-root, use only \(i_d\);
- at a \(C^d\)-root, use the failed simulation or exhausted-fuel rule;
- at other root types, do nothing.

Specifically, \(i_0,i_1,i_d\) all project to \(i_d\); the colored and failed copies of a simulation project to the same failed simulation; all exhausted-fuel steps project to \(a_d\); and recolorings project to identities.

Suppose \(X\to^*Y\) and \(X\to^*Z\). Their projected paths are prefixes of the unique deterministic trajectory from \(\pi(X)\). Thus \(\pi(Y)\) and \(\pi(Z)\) are comparable along that trajectory. Recolor \(Y\) and \(Z\), when needed, and continue from the earlier projected state to the later one. This produces a common descendant of \(Y\) and \(Z\).

This establishes the promised confluence on all states. No condition on \(M\)'s eventual behavior was used.

## 6. A finite set of local equations handles failed targets

Write \(p;q\) for “first \(p\), then \(q\).” Define a finite family \(\mathcal A_M\) of concrete contextual equations as follows.

For each \(c\in\{0,1\}\), include the initialization equation

\[
i_c;e=i_d.
\tag{6}
\]

For every simulation template \(r\) and each \(c\in\{0,1\}\), include

\[
r_c;e_{\mathrm{target}}
=
e_{\mathrm{source}};r_d.
\tag{7}
\]

For every exhausted-fuel template and each \(c\in\{0,1\}\), include

\[
a_c;e_G=e_{\mathrm{source}};a_d.
\tag{8}
\]

The subscripts on \(e\) select the appropriate already-defined recoloring rules. They are not variables ranging over paths. Equations (6)–(8) denote finite lists indexed by the finite machine states, symbols, directions, and local cases in §4.

Each equation is a pair of concrete parallel forward paths on a finite patch. For (7), use the source patch of the simulation rule and carry out its indicated recolorings. Both branches end with the same failed controller, stack data, and boundary table. For (8), use the controller-and-\(E\) patch. For (6), use the one-vertex \(S\) patch and its fuel attachment. Thus all equations hold in exactly the admissible exteriors of those patches; none treats an exterior path as a substitution variable.

**Lemma 1.** The equations \(\mathcal A_M\) identify every pair of parallel paths whose target has a \(C^d\)- or \(D\)-root.

**Proof.** A path from a colored root to a failed target must pass through a recoloring. Equation (7) moves that recoloring left across each preceding simulation. If it initially follows an exhausted-fuel step, first use (8). If the source is \(S\), equation (6) replaces colored initialization followed by recoloring with \(i_d\).

Consequently, every such path becomes the failed path that recolors immediately, or initializes directly using \(i_d\), and then follows the deterministic failed simulation. Sources already failed require no transformation; a \(G\)-source has just its one step to \(D\).

The failed subsystem is deterministic and terminating. A trajectory cannot revisit a state, so it has at most one prefix ending at any specified target. The normalized parallel paths are therefore the same path. Every transformation used an equation between forward paths in a prefix/suffix context; no prefix or suffix was cancelled. ∎

**Lemma 2.** Except for pairs from an \(S\)-root to a \(G\)-root, all remaining parallel paths are already unique.

**Proof.** A path ending at a colored controller cannot have passed to the failed copy or through \(G\). Its final color determines its initialization color, if an initialization occurred. Thereafter it follows a deterministic simulation, whose trajectory has no repetitions.

A path from a colored source to a \(G\)-target also follows that one deterministic simulation and then its exhausted-fuel step. A failed source cannot reach \(G\), and a \(G\)-source has no nonempty path to a \(G\)-target. Other inert sources have only identity paths. Only an \(S\)-source has the initial choice between the two colors that can later be forgotten at \(G\). ∎

## 7. Exactly which initializations can reach \(G\)?

Let \(A_n\) be the rooted graph consisting of a root \(S\), a list of \(n\) vertices of type \(F\), and a final \(E\). Its wires are

\[
S.f-F_1.\mathrm{in},\quad
F_j.\mathrm{out}-F_{j+1}.\mathrm{in},\quad
F_n.\mathrm{out}-E.\mathrm{in}.
\tag{9}
\]

For \(n=0\), its sole wire is \(S.f-E.\mathrm{in}\).

**Lemma 3.** If a graph with root \(S\) has a path to a \(G\)-root, it is exactly \(A_n\), up to the prescribed isomorphism, for some \(n\).

**Proof.** Such a path uses a colored initialization, never recolors, consumes some number \(n\) of \(F\)-vertices, and then sees \(E\) at the fuel port. Initialization does not alter the fuel wire, simulation only removes the next fuel vertex, and no rule creates an \(F\) or an \(E\). Reconstructing these retained wires identifies an original path from \(S\) through those \(n\) fuel vertices to \(E\), in the orientation (9).

No fuel vertex on that path can be visited twice. Its \(\mathrm{in}\) port is already incident to the unique incoming wire from its predecessor, so a later return would violate capacity one. The root has only its \(f\) port, each \(F\) has only \(\mathrm{in},\mathrm{out}\), and \(E\) has only \(\mathrm{in}\). All these ports are used by the reconstructed path. No additional initial vertex can be joined to it. Connectedness therefore makes that path the entire initial graph.

This argument excludes malformed fuel lists, cycles, extra work data, and extra controllers from every successful \(S\)-originating computation. It does not exclude them from the state space. ∎

On \(A_n\), initialization creates fresh empty stacks. Until fuel exhaustion, the simulation is exactly the blank-input computation of \(M\), by the transition table in §3. Hence a path \(A_n\to^*G\) exists precisely when \(M\) has not halted after its first \(n\) transitions.

Whenever this condition holds, there are exactly two paths to its resulting \(G\)-state \(B_n\):

\[
p_n^c
=
i_c;r_{1,c};\cdots;r_{n,c};a_c
:
A_n\longrightarrow B_n,
\qquad c\in\{0,1\}.
\tag{10}
\]

They have exactly \(n+2\) nonidentity steps. Their final graphs agree because the two colors have the same stack evolution and the exhausted-fuel step changes both root types to the same \(G_{q_n,a_n}\).

The target \(B_n\) is reducible: it has the step \(e_G:B_n\to D_n\).

**Lemma 4.** Every proper contiguous subpath of either path in (10) is the unique forward path between its endpoints.

**Proof.** An empty subpath has no nonempty parallel path, by termination. A nonempty proper subpath omits initialization or omits the final step to \(G\). If it omits initialization, its source already fixes the color, and every path that can reach the stated colored or \(G\)-target follows the deterministic colored simulation. If it includes initialization but omits the final merge, its colored target fixes which initialization was used. Failed paths cannot reach either kind of target. Termination excludes a second path arising by an extra traversal of a cycle. ∎

## 8. The finite-basis equivalence

### 8.1 Halting implies a finite basis

Suppose \(M\) first reaches \(q_h\) after \(H\in\mathbb N\) transitions. The successful fuel lengths are exactly

\[
0\le n<H.
\]

For \(H=0\), there are none. Define

\[
\mathcal B_M
=
\mathcal A_M
\;\cup\;
\{\,p_n^0=p_n^1:0\le n<H\,\}.
\tag{11}
\]

This is a finite list of allowed equations. Each additional equation is on the concrete closed graph \(A_n\), with empty exterior interface and root at \(S\). It uses only the fixed rules of \(R_M\).

Lemma 1 handles all targets with failed root types. Lemma 2 handles every other parallel pair except the \(S\to G\) pairs. Lemma 3 identifies their sources, and (11) lists all of them. Therefore \(\mathcal B_M\) identifies every pair of parallel paths, including paths ending at reducible states.

The reduction \(M\mapsto R_M\) does not need to know \(H\). This implication proves existence of a finite basis. If \(M\)'s halting computation is supplied, (11) is also an explicit effective construction of that basis.

### 8.2 Nonhalting excludes every finite basis

Suppose \(M\) never halts. Then (10) exists for every \(n\ge0\).

Let \(\mathcal B\) be any finite list of allowed concrete path equations, and let

\[
K
=
\max\bigl(\{0\}\cup
\{\,|u|,|v|:(u=v)\in\mathcal B\,\}\bigr),
\tag{12}
\]

where \(|u|\) counts named rewrite steps and ignores categorical identities. Choose \(n\) with \(n+2>K\).

Under the least categorical congruence in the question, an elementary use of \(\mathcal B\) replaces a contiguous subpath by the parallel other side of one equation, after placing that equation in an admissible static exterior, and with a prefix and suffix attached. Exterior substitution preserves the number of named rewrite steps: the equations are concrete and have no path metavariables.

There are no nontrivial disjoint-step exchanges in \(R_M\). Every pair of coinitial matched fragments includes the distinguished root, so the two fragments cannot be vertex-disjoint.

Consider the first nontrivial change in any proposed equational derivation starting at \(p_n^0\). By Lemma 4, replacing a proper subpath cannot change it: every forward alternative with those endpoints is that same subpath. Thus the first nontrivial substitution must replace the **whole** path \(p_n^0\).

But that would require an exterior instance of one side of a generator to have \(n+2\) steps, contradicting (12). Inserting identities does not change this count or create a nonempty loop, and symmetry of equations merely chooses the other generator side.

Therefore \(p_n^0\) cannot be identified with \(p_n^1\) by \(\mathcal B\). Since \(\mathcal B\) was arbitrary, no finite basis exists. This proves the reverse implication in (1).

## 9. Undecidability

Suppose an algorithm halted on every promised input and returned either a finite complete basis or a correct verdict that no finite basis exists.

Given \(M\), construct \(R_M\). Sections 4–5 show that this is an effective construction of a promised input, regardless of \(M\)'s behavior. Apply the proposed algorithm. By §8, a basis means that \(M\) halts, and a negative verdict means that \(M\) does not halt. This decides blank-input halting, which is impossible.

For completeness, the exact undecidability fact required here follows from the usual diagonal argument. A blank-input halting decider would decide whether any machine \(P\) halts on a supplied word \(w\): compile a machine that first writes \(w\) on its blank tape and then simulates \(P\). From such a general decider construct a machine \(D\) which, on code \(x\), loops if the decider says that the machine coded by \(x\) halts on \(x\), and halts otherwise. Running \(D\) on its own code contradicts the decider's answer in either case. The underlying undecidability method originates in Turing's analysis. [R3]

Thus even the yes/no existence problem is undecidable. Requiring the positive answer to include an actual basis does not weaken the obstruction.

## 10. Why this resolves the normalization issue

For every successful \(n\), equations (6)–(8) already imply

\[
p_n^0;e_G=p_n^1;e_G.
\tag{13}
\]

Both sides can be changed to the same failed computation by moving the recoloring to the start. When \(M\) never halts, however, no finite family identifies all the pairs \(p_n^0,p_n^1\) before \(e_G\).

Thus the construction proves exactly the distinction raised in the request: a fixed finite family resolves the local branching comparisons and all paths to failed normal forms, while directed coherence before a common continuation can require infinitely many independent equations. Inverting \(e_G\), or allowing right cancellation by it, would remove this obstruction; neither operation is used or allowed here.

As a concrete specialization, choose a machine with one nonhalting state and an unreachable halting state, whose only visited transition writes blank and stays at the current cell. Its system \(R_M\) is a fixed finite terminating confluent example with no finite directed basis. The general machine-dependent construction is what makes finite-basis existence undecidable.

## References

**[R1]** *Q12-request-04 resolved: local PL realization of finite presentations on rooted port graphs*, pinned commit `75f854ca5107816a36b5dbac256cf57648591471`, especially §§2.1–2.4. [Pinned source](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/75f854ca5107816a36b5dbac256cf57648591471/docs/research/responses/pending/Q12-port-graph-realization.md).

**[R2]** Yves Guiraud and Philippe Malbos, *Polygraphs of finite derivation type*, arXiv:1402.2587v2; *Mathematical Structures in Computer Science* 28 (2018), 155–201. The relevant definitions and theorem are §§2.4.3–2.4.4, 4.1.2–4.1.3, and Theorem 4.3.2, including Step 3 of its proof. [Full text](https://arxiv.org/html/1402.2587v2).

**[R3]** A. M. Turing, *On Computable Numbers, with an Application to the Entscheidungsproblem*, *Proceedings of the London Mathematical Society*, series 2, 42 (1936–1937), 230–265. The particular blank-input halting fact used here is also proved by the diagonal argument in §9 above. [Paper](https://www.cs.virginia.edu/~robins/Turing_Paper_1936.pdf).
