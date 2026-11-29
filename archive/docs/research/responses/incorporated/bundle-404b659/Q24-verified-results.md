# Q24: verified results and the remaining decision problem

## Status

The general decision problem in Q24-request-01.md is **not resolved by this report**. No total procedure for arbitrary finite domains, and no undecidability reduction for that problem, has been established here.

The following restricted results are proved below.

| Scope | Result |
|---|---|
| One-element domain | The property holds vacuously, with bound zero. |
| Boolean domain | A finite table test decides the problem and returns the sharp bound. Every negative input has unbounded minimal conflicts on trees. |
| Any finite domain, proposed bound two | The bound holds exactly when a ternary near-unanimity polymorphism exists. |
| Any finite domain, proposed bound three | The bound holds exactly when a quaternary near-unanimity polymorphism exists. |
| Any finite domain, an NU polymorphism exists | A constructive positive certificate and bound are available. Existence of such a polymorphism is decidable. |
| Any finite domain, the planar bound is finite | Its sharp value is at most \(H=(r-1)^{3^{|D|}}\), with \(r=\max(3,\text{largest basic arity})\). Negative instances are therefore semidecidable. |
| Any specified bound on diagram treewidth | Boundedness is decidable by finite weighted tree automata. |
| Trees versus all disk diagrams | They are different: a five-element library has sharp forest bound two and unbounded minimal conflicts on legal cyclic disk diagrams. |

These statements retain the rules in the request: only exterior terminals are pinned, all internal constraints remain present when pins are deleted, rotations are permitted, and reflected relation tables are not assumed available.

## 1. Reformulation by terminal relations

Write \(\mathcal P(\Gamma)\) for the terminal relations realized by the allowed disk diagrams over a library \(\Gamma\). Each relation retains a witness diagram and its actual cyclic order of terminal positions. Renaming coordinates does not assert that any physical permutation or reflection is available.

For \(R\subseteq D^n\), say that \(R\) is \(k\)-decomposable when

\[
R=\left\{a\in D^n:
 a|_I\in\pi_I R
 \text{ for every }I\subseteq[n]\text{ with }|I|\le k
 \right\}.
\tag{1}
\]

Empty relations can be handled separately, or by including the empty-coordinate projection.

**Lemma 1.** The disk pin bound \(k\) holds if and only if every relation in \(\mathcal P(\Gamma)\) is \(k\)-decomposable.

**Proof.** Suppose the pin bound holds. For nonempty \(R\in\mathcal P(\Gamma)\) and \(a\notin R\), pin every terminal to its coordinate of \(a\). Some subset \(I\) of at most \(k\) pins is incompatible. Thus \(a|_I\notin\pi_I R\), proving (1).

Conversely, let a partial assignment pin exactly the coordinate set \(S\). Terminate the other terminal wires. This gives a disk diagram for \(\pi_S R\). If the partial assignment is incompatible, (1) applied to this projection gives an incompatible subset of at most \(k\) pins. Those pins are incompatible on the original, unchanged diagram as well. Empty relations do not create an exception. \(\square\)

Call \(R\subseteq D^n\) essential if there is a tuple \(a\notin R\) such that, for every coordinate \(i\), changing just that coordinate to some \(b_i\) gives a tuple in \(R\). Equivalently, the \(n\) pins of \(a\) form a minimal conflict for \(R\).

Consequently, Q24 asks whether the essential relations obtained by projecting disk terminal relations have bounded arity. This is an exact reformulation, not a decision test.

## 2. Complete decision procedure on the Boolean domain

Assume \(D=\{0,1\}\). Ignore empty basic relations: an initially satisfiable diagram cannot use one.

For each nonempty table \(R\subseteq\{0,1\}^r\), enumerate pairs \((I,a)\), with \(I\subseteq[r]\) and \(a\in\{0,1\}^I\), satisfying

\[
\begin{aligned}
&\text{No row of }R\text{ extends }a;\\
&\text{For every }i\in I,\text{ some row of }R
 \text{ extends }a|_{I\setminus\{i\}}.
\end{aligned}
\tag{2}
\]

These are the minimal forbidden partial assignments. All checks are finite.

Across the tables, define

\[
\begin{aligned}
P&=\max\{|I|:(I,0^I)\text{ satisfies (2)}\},\\
N&=\max\{|I|:(I,1^I)\text{ satisfies (2)}\}.
\end{aligned}
\]

Use zero when the relevant set is empty. Let \(M\) be true exactly when an assignment satisfying (2) uses both values and has at least three coordinates.

**Theorem 2.** The Boolean library is unbounded exactly when

\[
\boxed{M\ \lor\ (P\ge3\land N\ge2)\
 \lor\ (N\ge3\land P\ge2).}
\tag{3}
\]

Otherwise its sharp bound is

\[
\boxed{k=\max\{2,P,N\}.}
\tag{4}
\]

### 2.1 Forcing gadgets

Take \((I,a)\) satisfying (2), and terminate the ports outside \(I\). The resulting star has relation \(A=\pi_I R\). It excludes \(a\). Since the domain is Boolean, it admits every tuple obtained by flipping exactly one coordinate of \(a\).

Choose coordinate \(i\) as an output. Pin every other coordinate \(j\) to \(a_j\). These premise pins force the output to \(1-a_i\). Deleting any premise pin permits output \(a_i\), by the corresponding one-coordinate-flipped tuple.

These minimal forcing gadgets compose. If a premise of a parent gadget is pinned to \(b\), replace that pin by a child gadget forcing \(b\). Keep the other premise pins.

The composite still forces the parent's output. Deleting a surviving parent premise uses its deletion witness and a child assignment with output \(b\). Deleting a child premise lets the child output \(1-b\); the parent's witness for deletion of its replaced premise then supplies a compatible assignment. Thus the composite retains the deletion property.

Pin the final output to the contrary value. The resulting pins form a minimal conflict. The unpinned diagram is satisfiable because the premise assignment extends with the forced output.

### 2.2 Every negative pattern pumps conflicts

If \(a\) is mixed and has size \(r\ge3\), choose \(i,j\) with \(a_j=1-a_i\). The gadget forcing output \(1-a_i\) has a premise of that same value at \(j\), plus \(r-2\) other premises.

Start with one pinned equality wire and repeatedly replace this matching premise by the gadget. After \(n\) replacements there are \(1+n(r-2)\) premise pins. Adding the contrary output pin gives a minimal conflict of size

\[
2+n(r-2).
\]

If an all-zero forbidden assignment has size \(r\ge3\) and an all-one forbidden assignment has size \(s\ge2\), their gadgets respectively force

\[
0,\ldots,0\longmapsto1,
\qquad
1,\ldots,1\longmapsto0.
\]

Alternate these replacements. Each pair increases the premise count by \(r+s-4\ge1\), giving minimal conflicts of size \(2+n(r+s-4)\). Exchanging zero and one proves the third case of (3).

Each construction has a tree as its underlying graph, with unused ports terminated. A tree admits a disk embedding respecting any prescribed cyclic orders at its vertices, with its selected terminal leaves on the exterior. No reflected relation is required.

### 2.3 Explicit operations prove the positive cases

Every minimal forbidden assignment gives a clause

\[
C_{I,a}=\bigvee_{i\in I}(x_i\ne a_i).
\]

Each relation equals the conjunction of these clauses: every tuple outside the relation extends an inclusion-minimal forbidden partial assignment, and every tuple in the relation satisfies every clause.

If (3) is false, the possibilities are:

| Case | Allowed clauses | Preserving NU operation |
|---|---|---|
| \(P,N\le2\) | Clauses of size at most two | Ternary majority |
| \(P\ge3,\ N\le1\) | Positive clauses of size at most \(P\), implications, unary clauses | \(\operatorname{th}^{P+1}_2\) |
| \(N\ge3,\ P\le1\) | Negative clauses of size at most \(N\), implications, unary clauses | \(\operatorname{th}^{N+1}_N\) |

Here

\[
\operatorname{th}^{m}_q(x_1,\ldots,x_m)=
 \begin{cases}1&\sum_i x_i\ge q,\\0&\sum_i x_i<q.\end{cases}
\]

Majority preserves every Boolean binary relation. If its output were a forbidden pair, at least two input rows would agree with each output coordinate. Those sets of row indices intersect, so one input row would equal the forbidden pair. Unary relations are preserved as well.

For the second case, \(P+1\) rows satisfying a positive clause on \(\ell\le P\) variables supply at least \(P+1\) ones across \(\ell\) columns. Some column has at least two ones, so the threshold output satisfies the clause. Implications are preserved by monotonicity and unary relations by idempotence. The operation is NU: one exceptional one cannot change a repeated zero, while at least \(P\) ones force output one. The third case is dual.

Section 4's preservation proof now gives (4). A projected single box attains each minimal forbidden-assignment size \(P\) or \(N\); contradictory endpoint pins on an equality wire attain two. The bound is therefore sharp.

These three operation classes agree with the Boolean NU classification recorded in DeHaan–Huang–Lee, Remark 40 [3]. The tree pumping proof above establishes the planar negative direction directly, without a complexity assumption.

### 2.4 Examples

| Boolean library | Table-test outcome | Result |
|---|---|---|
| Equality only | \(M\) false; \(P=N=0\) | Sharp bound two |
| Positive clause \(x_1\lor\cdots\lor x_r\), \(r\ge2\) | \(P=r,\ N=0,\ M\) false | Sharp bound \(r\) |
| Functional OR, \(z=x\lor y\) | Mixed forbidden assignment \((0,0,1)\) | Unbounded tree conflicts |
| Ternary parity | Mixed forbidden assignments of size three | Unbounded tree conflicts |

The positive clause relation and the graph of the OR function are different relations.

## 3. Exact tests for bounds two and three on any finite domain

**Theorem 3.** For \(k=2\) or \(k=3\), the following are equivalent:

1. The disk pin bound \(k\) holds.
2. The unrestricted-wiring pin bound \(k\) holds.
3. The library admits a \((k+1)\)-ary NU polymorphism.

The implication from 3 to 1 is Section 4. We prove 1 to 2 next.

### 3.1 Identification through arity three

If a disk relation has at most three terminals, identifying any selection of its coordinates produces another disk relation.

For one pair among three terminals, use the boundary arc between that pair which avoids the third terminal. An equality junction joins the pair and exposes a terminal for their common value. Identifying all three uses an equality tree. The unary and binary cases are immediate. These constructions use the actual cyclic order and do not reflect a relation vertex.

### 3.2 Eliminate quantified variables

Assume the disk pin bound \(k\in\{2,3\}\). Take any unrestricted primitive-positive formula over the library and equality.

Each basic relation is a disk relation. By Lemma 1, replace it exactly by the conjunction of its projections onto at most \(k\) coordinates. Each projection is disk-realizable. If an atom repeats a variable, use Section 3.1 to replace it by an identification minor with distinct argument variables.

Eliminate one quantified variable \(y\). Gather its incident atoms \(A_j\). Now \(y\) appears exactly once in each. Rename every other argument position to its own fresh variable \(z_{j,\ell}\), even when different positions originally used the same variable. Define

\[
S(\bar z)=\exists y\;\bigwedge_j
 A_j(\ldots,y,\ldots,z_{j,\ell},\ldots).
\tag{5}
\]

Relation \(S\) is disk-realizable: attach disjoint witness disks for the \(A_j\) to one equality tree at their designated \(y\)-ports. Each disk has one attachment, so all its other ports remain on the exterior.

If there are no incident atoms, the quantified variable can be removed because the domain is nonempty. If every incident atom is unary, \(S\) has no free variables: evaluate it as true or false, remove it in the first case, and declare the formula false in the second.

Replace \(S\) by the conjunction of its at-most-\(k\)-coordinate projections. Substitute the original variable names back for the fresh variables. Repetitions within a factor can again be removed by Section 3.1.

This exactly eliminates \(y\) while retaining a conjunction of disk-realizable factors of arity at most \(k\). An empty factor means the formula is false and is handled immediately. Repeat for every quantified variable.

The resulting unrestricted relation \(R\) is a conjunction of factors on at most \(k\) distinct free variables each. It is \(k\)-decomposable: for every conjunct \(B(x_I)\), one has \(\pi_I R\subseteq B\). A tuple satisfying all at-most-\(k\)-coordinate projections of \(R\) therefore satisfies every conjunct.

Thus the unrestricted pin bound holds.

### 3.3 The operation indicator

Put \(m=k+1\). Make one variable \(v_t\) for each \(t\in D^m\). For every basic \(r\)-ary table and every list of \(m\) rows of that table, impose the same relation on variables indexed by the \(r\) column tuples.

A solution assigns an output \(f(t)\) to every \(t\); the constraints say exactly that \(f\) preserves the library. Every coordinate projection is a solution before pins.

Pin each tuple having at most one exceptional entry to its required NU output. Any at most \(m-1\) of these pins are satisfied by a projection: choose a coordinate outside their exceptional-coordinate sets. Constant tuples exclude no coordinate.

The unrestricted bound \(m-1\) forces all NU pins to extend, giving the required operation.

For \(k=2,3\), enumerate all functions \(D^{k+1}\to D\), retain those satisfying the NU identities, and check preservation against every list of relation rows. This is a total finite test for that particular bound.

### 3.4 The four-port obstacle

The proof cannot simply be repeated for \(k\ge4\). For four cyclic terminal positions, the direct construction of

\[
T(x,y)=R(x,y,x,y)
\tag{6}
\]

joins alternating pairs. Those equality connections cannot both be drawn without crossing.

This is a failure of the elimination construction. It does not prove that (6) lacks another planar realization, and does not disprove a general planar-to-NU converse.

Bounds at least four occur: the Boolean positive four-variable clause has sharp bound four by Theorem 2.

## 4. Decidable NU certificates on any finite domain

If an \(m\)-ary NU operation preserves every relation table, every allowed diagram has pin bound \(m-1\).

Indeed, suppose a minimal incompatible assignment had at least \(m\) pins. Choose \(m\) different pins and, for each, a solution satisfying all the others. Apply the operation separately at every wire to these \(m\) solutions.

All relation constraints remain satisfied by preservation. Equality junctions remain satisfied automatically. Every pin is satisfied in at least \(m-1\) input solutions, so the NU identities make the combined solution satisfy every pin, a contradiction.

Existence of some NU polymorphism of a finite table library is decidable, by Barto [1] and independently Zhuk [2]. For an explicit finite search bound, include free equality of arity three, let \(d=|D|\ge2\), put \(r=\max(3,\max_{R\in\Gamma}\operatorname{arity}(R))\), and use Zhuk's Theorem 1:

\[
L=(dr)^{\,2^{2d^2}+2}.
\tag{7}
\]

An NU exists if and only if one exists of arity \(L\). Enumerating these operation tables and checking preservation is a finite positive-certificate test; a found operation gives bound \(L-1\). Searching smaller arities first can improve the certificate.

If the test finds no NU, it establishes only that absence. Outside the cases proved here, absence of an NU has not been shown to imply a negative answer to Q24.

If \(d=1\), every initially satisfiable diagram admits its only possible terminal assignment. Bound zero is valid.

## 5. A five-element separation between forests and cyclic disks

Let \(D=\{a,b,c,0,1\}\). Use the ordered binary graphs of four unary functions:

| Input | \(f_a\) | \(f_b\) | \(f_c\) | \(p\) |
|---|---|---|---|---|
| \(a\) | \(1\) | \(0\) | \(0\) | \(a\) |
| \(b\) | \(0\) | \(1\) | \(0\) | \(b\) |
| \(c\) | \(0\) | \(0\) | \(1\) | \(c\) |
| \(0\) | \(0\) | \(0\) | \(0\) | \(1\) |
| \(1\) | \(0\) | \(0\) | \(0\) | \(0\) |

### 5.1 Sharp forest bound two

Define the nonempty set-valued map

\[
q(x,y,z)=
\begin{cases}
\{u\}&u\text{ is an entry at least twice},\\
\{0,1\}&x,y,z\text{ are pairwise distinct}.
\end{cases}
\tag{8}
\]

For each of the four functions \(g\),

\[
g[q(x,y,z)]=q(g(x),g(y),g(z)).
\tag{9}
\]

For a repeated input, both sides are the singleton of its image. For distinct inputs, each \(f_i\) produces at most one one, hence output majority zero, and \(f_i[\{0,1\}]=\{0\}\). The permutation \(p\) preserves distinctness and maps \(\{0,1\}\) onto itself.

Suppose a forest had a minimal conflict of size at least three. Choose three solutions, each omitting a different pin. Apply \(q\) to the three values at each wire, obtaining a nonempty allowed set.

Each pinned terminal now has exactly its prescribed singleton set. Across a function graph, (9) gives support both ways: every allowed input has an allowed image, and every allowed output has an allowed preimage. At an equality junction, all incident allowed sets agree and every allowed value extends.

Root each tree, choose a root value, and extend along its edges. No variable is revisited by another path, so these choices give a simultaneous solution satisfying every pin, a contradiction.

Equality gives the matching lower bound two. The map \(q\) is set-valued; it is not claimed to be an ordinary polymorphism.

### 5.2 A cyclic partial-addition gadget

Equating the input and output of \(p\) gives

\[
p(t)=t\quad\Longleftrightarrow\quad t\in\{a,b,c\}.
\]

A ternary equality junction joined by two wires to the binary \(p\) vertex realizes this cycle, with its third wire exposing \(t\).

Branch \(t\) to the three indicator functions. Their outputs are exactly

\[
\{(f_a(t),f_b(t),f_c(t)):p(t)=t\}
=\{(1,0,0),(0,1,0),(0,0,1)\}.
\]

Pass the third output through \(p\), which complements a Boolean input. The resulting disk relation is

\[
\begin{aligned}
A(u,v,z)
&\Longleftrightarrow
\exists t\,[p(t)=t\land f_a(t)=u
 \land f_b(t)=v\land p(f_c(t))=z]\\
&=\{(0,0,0),(1,0,1),(0,1,1)\}.
\end{aligned}
\tag{10}
\]

It enforces \(z=u+v\), with all three values Boolean.

Only degree-three equality junctions are needed. The graph has one cycle with the output branches attached outside it. All relation vertices are binary, so rotations suffice for their port orders. The verifier also checks an explicit rotation system with 11 vertices, 11 wires, two faces, and all three terminal leaves on one face.

### 5.3 Unbounded minimal conflicts

Compose (10) along a plane binary tree with \(m\ge2\) input terminals and one output. Its boundary relation is

\[
\left\{(x_1,\ldots,x_m,z)\in\{0,1\}^{m+1}:
 x_1+\cdots+x_m=z\right\}.
\tag{11}
\]

This follows inductively from partial addition.

Pin every input to zero and the output to one. The \(m+1\) pins are incompatible. Deleting the output pin permits the all-zero solution. Deleting input pin \(i\) permits \(x_i=1\), all other inputs zero, and output one.

The unpinned diagram is satisfiable, and every internal constraint remains present in every deletion witness. Substituting the disk gadget into a plane tree gives a legal disk diagram with every named terminal on its boundary.

Thus this library has no finite planar bound despite sharp forest bound two. Section 4 also implies it has no NU polymorphism of any arity.

## 6. Additional restricted reductions

### 6.1 A fixed number of cuts

Suppose cutting \(c\) selected wires gives a legal disk diagram with all original terminals and all \(2c\) cut ends on its boundary. A disk bound \(k\) implies bound

\[
k|D|^c
\tag{12}
\]

for the original network.

Start with incompatible original pins. For every \(b\in D^c\), pin both cut ends of wire \(i\) to \(b_i\). These pins together with the original pins are incompatible in the cut diagram, whose unpinned version is satisfiable. Choose an explanation of at most \(k\) pins and retain just its original pins.

Union the retained sets over all \(|D|^c\) choices. Any original-network solution extending that union would determine a choice \(b\). It would satisfy the explanation chosen for that \(b\), including its selected cut pins, a contradiction.

There is no uniform bound here on the required number of cuts, so (12) does not prove the general unrestricted converse.

### 6.2 A fixed treewidth

For each specified treewidth bound \(t\), the restricted problem is decidable and its maximum pin bound is computable when finite.

It suffices to consider connected diagrams. All pins of a minimal conflict belong to one connected component: otherwise a component whose pins are incompatible would give a smaller conflict. The other components, already satisfiable before pins, can be removed.

Encode a diagram by darts, the involution pairing wire ends, the clockwise successor at vertices, and finite labels for relation types, ports, terminals, and pin values. The following are effectively MSO-definable: the prescribed planar rotation system; cofacial terminals; initial satisfiability; incompatibility of all designated pins; and satisfiability after each individual pin deletion. Value assignments use one monadic set per domain value and the finite relation tables. Courcelle–Dussaux provide effective MSO definitions for map genus and rotation systems [4].

Bounded degree and treewidth give bounded treewidth of the dart encoding. Compile the formula to a finite automaton on decomposition terms, counting each pin once when its terminal is forgotten. Productive repeatable contexts with positive added pin count characterize unbounded accepted weight. Otherwise finite-state dynamic programming computes the maximum.

This keeps \(t\) fixed. No sufficient uniform treewidth bound for general Q24 inputs is established here.

### 6.3 A computable upper bound for every finite planar width

There is a stronger general bound than the preceding restricted reductions:

\[
\boxed{\text{If the planar pin width is finite, it is at most }
H(d,r)=(r-1)^{3^d},}
\tag{13}
\]

where \(d=|D|\ge2\) and \(r=\max(3,\max_{R\in\Gamma}\operatorname{arity}(R))\).

The complete proof is in the accompanying Q24-planar-width-bound.md. Its main steps are these.

1. Let \(p\) be the maximum essential arity of disk relations. Choose an essential \(p\)-ary relation maximal by inclusion over all realizable boundary orders.
2. For a disk relation with two adjacent distinguished terminals, a failure of an appropriate loop-to-chain equation produces arbitrarily large conflicts. All repeated parameter blocks are separate exterior terminals, and every auxiliary constant is an exterior pin. Every repair changes just one principal block and preserves the helper pins.
3. Cut an outer-face cycle edge in a diagram for the chosen maximal relation. The two new terminals are adjacent. The loop equation constructs a serial chain with independent copies of the original terminal positions. By \(p\)-decomposability, a rejecting projection retains exactly one copy of each original coordinate. Inclusion maximality makes this projected relation equal to the original relation.
4. A lexicographic measure on equivalence classes of relation vertices strictly decreases under this expansion. The proof specifies all four coordinates and verifies descent. After collapsing subdiagrams attached through at most two relevant variables, the chosen relation has a tree formula over the original library enlarged by its planar unary and binary relations.
5. Minimal conflicts on such trees have a finite grammar with \(3^d\) states: each state is a pair \((S,C)\) of disjoint subsets of \(D\), recording feasible root values and the exterior compatibility set after one pin deletion. Each production has at most \(r-1\) children. In a maximum-weight derivation, a repeated state would either pump the pin count or permit removal of a zero-weight segment. Thus no state repeats along a branch, giving (13).

The finite enlargement in step 4 is used as an existence argument; the proof does not supply a stopping criterion for enumerating all its relation tables.

Nevertheless, (13) gives a general negative semidecision procedure. Enumerate legal finite disk diagrams and pin assignments, checking their finite solution sets. Halt with a negative answer when a minimal conflict with more than \(H(d,r)\) pins is found. Such a witness exists exactly on negative inputs.

This procedure terminates on every negative input. It does not certify positive inputs by terminating an unsuccessful search.

## 7. Remaining gap

The unresolved case in this work has an arbitrary finite domain of size at least three, no NU polymorphism, and neither fixed bound two nor fixed bound three. It has not been established whether such a library can nevertheless have a larger finite disk pin bound.

A proof of

\[
\text{some finite disk pin bound}
\ \Longrightarrow\
\text{some NU polymorphism}
\tag{14}
\]

would combine with the NU decision test to settle Q24. The unrestricted operation indicator is not necessarily planar, and Section 3's identification argument does not establish (14).

A different effective planar criterion could settle the problem without (14). An undecidability proof would need an explicit reduction controlling every allowed diagram on its positive inputs, including trees, malformed simulation gadgets, and arbitrary boundary pins.

Equation (13) reduces positive recognition to proving the absence of conflicts above one computable threshold. It does not make that absence decidable: the number and size of diagrams remain unbounded. No terminating positive test beyond the NU certificates and the other established special cases has been obtained here.

The five-element example rules out “finite tree pin bound” as a criterion. Results about deleting internal constraints, counting solutions, or tensor networks without free copying do not directly decide this pin-only Boolean-feasibility property.

Zhuk's unrestricted formula transformations [2] assume finiteness of the unrestricted essential closure and use pp-defined relations. They cannot simply be invoked from a hypothesis about disk diagrams alone. The companion proof supplies the additional planar arguments needed for (13), but does not establish the NU implication (14).

This report does not assert that Q24 is a previously recognized open problem in the literature. It identifies what has and has not been established in this work.

## 8. Executable checks

Both accompanying scripts use only the Python standard library.

### Boolean decision procedure

Run:

    python3 q24_boolean.py --self-test

For a Boolean library, pass a JSON file to the script. Its command-line help and module docstring specify the complete input format. Positive output gives the sharp bound and an explicit NU operation. Negative output gives table positions and forcing substitutions that generate unbounded tree conflicts.

The self-test enumerates all 273 nonempty Boolean relations of arities one through three and checks preservation by the returned positive NU operations.

The verified run classified 185 of these relations as bounded and 88 as unbounded. It checked 15,484 input-row matrices independently of the classifier's preservation routine and verified 265 constructed minimal conflicts, including a construction that alternates gadgets from two different relation tables.

Examples can be run directly:

    python3 q24_boolean.py --example C4_positive
    python3 q24_boolean.py --example OR_negative --pump 5

A complete input for the positive four-variable clause can be printed with:

    python3 q24_boolean.py --example-input C4_positive

### Five-element separation

Run:

    python3 q24_verify.py

It checks all 125 triples in (8), all 500 equalities (9), support at equality junctions of degrees one through three, table (10), and the explicit disk rotation system. For \(m=2,\ldots,8\), it enumerates every subset of the proposed pins and checks that exactly the full selected set is incompatible.

Section 5.3 proves unboundedness for every \(m\); the finite check independently verifies the tables, embedding, and small compositions.

## References

1. Libor Barto. *Finitely Related Algebras in Congruence Distributive Varieties Have Near Unanimity Terms*. Canadian Journal of Mathematics 65(1), 2013, 3–21. Corollary 7.1. [Author PDF](https://www.karlin.mff.cuni.cz/~barto/Articles/2011_CDNU.pdf). [DOI](https://doi.org/10.4153/CJM-2011-087-3).

2. Dmitriy N. Zhuk. *The existence of a near-unanimity function is decidable*. Algebra Universalis 71(1), 2014, 31–54. Theorem 1 of the cited preprint gives (7); Sections 6–7 state the unrestricted transformation hypotheses. [Author preprint](https://arxiv.org/pdf/1108.1671). [DOI](https://doi.org/10.1007/s00012-013-0259-7).

3. Ian DeHaan, Neng Huang, Euiwoong Lee. *On the Constant-Factor Approximability of Minimum Cost Constraint Satisfaction Problems*. APPROX/RANDOM 2025, article 19. Remark 40 records the Boolean NU classes and operations. The planar forcing proof above is separate from its approximation results. [Primary text](https://drops.dagstuhl.de/storage/00lipics/lipics-vol353-approx-random2025/html/LIPIcs.APPROX-RANDOM.2025.19/LIPIcs.APPROX-RANDOM.2025.19.html). [DOI](https://doi.org/10.4230/LIPIcs.APPROX/RANDOM.2025.19).

4. Bruno Courcelle and Valère Dussaux. *Map Genus, Forbidden Maps, and Monadic Second-Order Logic*. Electronic Journal of Combinatorics 9, 2002, R40. [Author PDF](https://www.labri.fr/perso/courcell/Textes/BC-Dussaux(2002).pdf). [DOI](https://doi.org/10.37236/1656).

5. Peter Fulla and Stanislav Živný. *On Planar Valued CSPs*. Journal of Computer and System Sciences 87, 2017. Definition 3 gives ordered outer-face planar expressibility. [Author preprint](https://www.cs.ox.ac.uk/standa.zivny/publications/fz17jcss-preprint.pdf).

