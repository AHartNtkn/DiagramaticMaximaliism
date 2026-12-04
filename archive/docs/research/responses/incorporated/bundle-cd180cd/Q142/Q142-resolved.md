# Q142 resolved: discover and transfer a proof of a diagrammatic move

## Result

There is a complete finite construction for the requested mixing problem, and a sharp criterion for transporting the whole-region lesson. The construction below discovers bindings of a fixed proof vocabulary to native facts. It does not require a supplied correspondence, cycle decomposition, placement pairing, run labels, or a subject-specific renderer.

The decisive condition is this. Let \(S\subseteq\{0,1\}^{D}\) be the legal switches between the two supplied interpretations. Define

\[
i\sim j\quad\Longleftrightarrow\quad
\forall h\in S\;h_i=h_j.
\]

Arbitrary independent switching of regions describes **exactly** all legal mixtures if and only if \(S\), considered as a family of subsets of \(D\), is closed under intersection and complement. When it does, its unique smallest nonempty regions are the \(\sim\)-classes. Bijections and exact covers satisfy this condition. The four-arc conservation example does not.

Failure of the whole-region conclusion does not erase the entire proof. Equality propagation remains valid on every certified equality path. A residual constraint states exactly which propagated selections can be combined. At an interface, retaining the possible boundary assignments, or their equivalence classes under the admitted contexts, is necessary and sufficient for exact composition. A concrete connected example below shows a false completion caused by erasing one boundary distinction.

These are mathematical capability claims. The files demonstrate a specified reader applying a frozen proof to fresh instances and requests; they do not measure whether a person learned the instruction.

## 1. Native inputs, costs, and exact mixing semantics

### 1.1 A common finite language

Each sort has a finite list of distinct names. Different sorts are tagged, so coinciding strings do not identify individuals of different sorts. A relation declaration gives its ordered argument sorts. A mutable relation interpretation assigns a bit to every well-typed ground atom. Rigid incidence data can instead be given once and expanded into the coefficients of laws. All such data and their expansion costs count as input.

The effective language consists of ground sorted relation atoms, equality of names of the same sort, Boolean connectives, integer constants, finite integer linear combinations of Boolean indicators, and equality or order comparisons of integer terms. Boolean indicators may refer to formulas, so the language is not restricted to affine systems. A law is a Boolean expression in this language. Finite quantification, if used as a front-end abbreviation, means explicit expansion over the declared lists; the executable input uses the resulting ground expressions. This convention does not hide grounding costs.

For an expression with \(L\) explicitly written nodes and coefficients of at most \(B\) bits, direct evaluation visits its nodes and performs the indicated exact integer operations. Intermediate integer lengths are bounded by the size of the written arithmetic expression; for a flat sum of \(t\) signed indicators with \(B\)-bit coefficients they are at most \(B+\lceil\log_2(t+1)\rceil+O(1)\). Thus that sum takes \(O(t(B+\log t))\) bit operations with elementary integer arithmetic. The general evaluator charges actual expression size and integer lengths, rather than treating large integers as unit-cost values. Expanding an arity-\(r\) relation over sorts of sizes \(n_1,\ldots,n_r\) introduces \(\prod_i n_i\) ground atoms. Expanding a quantifier has the corresponding product cost.

A native function \(f:A_1\times\cdots\times A_r\to B\) is translated to graph atoms \(G_f(a_1,\ldots,a_r,b)\), with

\[
\sum_{b\in B}[G_f(a_1,\ldots,a_r,b)]=1
\]

for every input tuple. This single equation enforces both totality and single-valuedness because the summands are bits. A bijection additionally has one exactly-one equation per output. No choice is made directly on an entire function value before these graph-atom laws are enforced. Declaring the graph relation and writing the same laws explicitly yields the same problem.

A variable collection is a unary membership relation over a fixed finite list of candidate individuals. For varying active domains, give each sort an activity predicate and add the required guards: a true relation atom requires active arguments, and function totality is conditional on active input tuples. The built-in function flag means totality on the fixed declared domain; an active-domain function instead uses an ordinary graph relation with its guarded laws explicitly written. Both interpretations must use one declared finite envelope. New individuals outside that envelope are outside this input contract; an enlarged envelope is a new input.

Auxiliary Boolean gates may abbreviate formulas, but their truth values are defined by those formulas. They are not extra native choices. An implementation that adds an auxiliary variable must retain its defining law and project it away when reading back the native interpretation.

### 1.2 A bijection between switches and native mixtures

Let \(u,v\) be legal interpretations, and let \(D\) index exactly the native ground atoms on which they differ. For \(i\in D\), put \(\delta_i=v_i-u_i\in\{-1,1\}\). Define

\[
\mu(h)_a=
\begin{cases}
u_a,&u_a=v_a,\\
u_i+\delta_i h_i,&a=i\in D,
\end{cases}
\qquad h\in\{0,1\}^{D}.
\tag{1}
\]

The bit \(h_i=0\) means choose \(u\)'s value at this fact; \(h_i=1\) means choose \(v\)'s value. It does **not** mean that the native fact is true: when \(u_i=1,v_i=0\), a switch bit of one makes the native fact false. Each displayed port therefore has a native-fact legend recording its atom and both endpoint values. The complete legend is printed in the proof atlas; the compact SVG summaries refer to the same fact IDs in the adjacent input and certificate.

If \(\Phi\) is the conjunction of native laws, set

\[
S=\{h\in\{0,1\}^{D}:\Phi(\mu(h))\}.
\tag{2}
\]

Equation (1) is injective: a changed coordinate has two distinct values. It is surjective onto all interpretations using only the two permitted values and retaining every agreed fact. Consequently (2) gives exactly the legal native mixtures, with no quotient ambiguity. In particular \(0,1\in S\).

A request to use one endpoint at a disputed fact is a pin \(h_i=0\) or \(h_i=1\). A requested native truth value is translated through (1). Requiring a different value at an agreed fact is immediately inconsistent. Required and forbidden choices may both be listed; conflicting pins yield an immediate certificate. A compatible completion is \(\mu(h)\) for a legal pinned \(h\). If no such \(h\) exists, a complete finite enumeration with an offending law for every candidate is a terminating, independently checkable certificate. Its size is charged.

### 1.3 Affine specialization

For integer equations \(Ax=b\), substitute (1). Since \(Au=b\), the restricted equations are

\[
Mh=0,\qquad M=A_D\operatorname{diag}(v_D-u_D).
\tag{3}
\]

The agreed coordinates have already been substituted. Since \(Av=b\), \(M\mathbf1=0\). This is precisely the symbolic baseline allowed in the request; it is not a new solving advantage. We use it to produce inspectable premises and to locate the roles of a proof.

## 2. The primitive device and the learned proof

### 2.1 What the device author supplies

The primitive device has bit ports, native-fact legends, signed integer rows, a gesture setting a port to zero or one, and a verifier for the declared logic. A row is satisfied exactly when its written integer expression evaluates as indicated. A port can be referenced by several rows; those references denote the **same bit**, not copies independently selectable by the reader. A visible equality link has a checkable warrant. A boundary contact denotes the same named port in both adjoining deductions.

The author also supplies a proof kernel: substitution into native laws, exact arithmetic, equality symmetry and transitivity, checking a finite inference against all assignments, and decoding (1). A uniform renderer draws these primitives. Choosing atomic facts, the two-endpoint question, this kernel, and this rendering grammar is substantive prior design. The construction does not claim to infer the meaning of an arbitrary picture from pixels or discover every possible mathematical analogy.

The derived vocabulary adds equality paths, groups of provably equal ports, and residual balance rows. Those are computed from native laws; they are not fields that the recipient must provide. A separate hand-written renderer for exact covers or flows is not used to determine the binding.

### 2.2 The source proof as data

The source lesson is a typed inference scheme with four stages:

1. **Premise.** A native exactly-one law, after the endpoint substitution, is \(1-p+q=1\), or a certified consequence has the form \(p-q=0\).
2. **Visible action.** Set one marked port to \(b\in\{0,1\}\).
3. **Intermediate selection.** Traverse marked equality links; at every link the same algebra proves that the next port also equals \(b\). Conflicting pins on one path have no completion.
4. **Conclusion, with an additional premise.** For affine equality laws, if the total coefficient of this whole equal group in every remaining row is zero, setting or flipping that entire group preserves every law. Several such independent groups may be selected together. For general Boolean laws, the corresponding premise is exact invariance of the residual predicate under the proposed selections; zero coefficients alone do not express that premise.

The nontrivial step transported literally is

\[
p_0=p_1,\ p_1=p_2,\ldots,p_{r-1}=p_r,\ p_0=b
\quad\Longrightarrow\quad p_0=\cdots=p_r=b.
\tag{4}
\]

The conclusion of step 4 must not be inferred from (4) alone. Its cancellation premise is visible and separately checked. A balance row touching several groups is an explicit reason to withhold that conclusion while continuing to use (4).

An interpreted lesson records the native atom bound to each port, both endpoint values, the native law or certified combination bound to each equality link, the selected path, the intermediate bit assignment, and the decoded conclusion. One role may denote many native facts: a group bit expands to every fact in its certified equality class, with their potentially different endpoint polarities.

This scheme is frozen from the bijection lesson before recipient instances and partial requests are selected. Freezing a finite example alone would be inadequate; what is reused is the scheme, including its cancellation condition and its path induction, not a list of answers from that example.

## 3. Exact characterization of independent regions

**Theorem 1 (complete region criterion).** Suppose \(S\subseteq\{0,1\}^{D}\) contains \(0\) and \(1\). Let \(P=D/{\sim}\), where \(i\sim j\) means that all \(h\in S\) agree at \(i,j\). Let \(E:\{0,1\}^{P}\to\{0,1\}^{D}\) repeat a group bit on its entire class. The following are equivalent:

1. Some partition of \(D\) has exactly \(S\) as its family of unions.
2. \(S=\{Ez:z\in\{0,1\}^{P}\}\).
3. \(S\) is closed under coordinatewise intersection and complement.

When these hold, the partition is unique and equals \(P\).

**Proof.** The unions of a partition are closed under intersection and complement. Conversely, assume closure. For any \(i\in D\), intersect every legal selection that includes \(i\) and the complements of every legal selection that excludes \(i\). The intersection is finite, legal, and consists exactly of the coordinates whose membership profile over \(S\) equals that of \(i\). It is therefore \([i]_{\sim}\). These classes partition \(D\). Closure under complements and intersections implies closure under unions, so every union of classes is legal. Every legal selection is already constant on each class by definition. This proves equality in statement 2. Finally, in any partition with all unions available, different classes can be separated by selecting one of them; hence its membership-profile classes are exactly its original classes. ∎

The case \(D=\varnothing\) gives one switch vector and an empty partition; the theorem still holds.

The theorem is a decision procedure. Enumerate \(S\), group coordinate membership profiles, and test whether all assignments constant on the resulting classes are legal. A negative result can be explained by a failed complement or intersection operation, with legal native premise interpretations and an illegal native conclusion. Existence of such an operation follows from the equivalence, so the diagnostic search terminates.

For (3), complement closure is automatic:

\[
M(\mathbf1-h)=M\mathbf1-Mh=0.
\]

Thus intersection closure alone characterizes region behavior for affine equalities. This simplification is not valid for arbitrary Boolean laws. For example \(h_1\le h_2\) admits \(00,01,11\), is intersection-closed, and fails complement closure.

**Theorem 2 (residual test and free groups).** Suppose every legal switch is constant on a certified partition \(P\), and put \(N=ME\). Then

\[
S=\{Ez:z\in\{0,1\}^{P},\ Nz=0\}.
\tag{5}
\]

The currently certified groups are all independently selectable exactly when \(N=0\). A particular group can be flipped independently in every legal state exactly when its column of \(N\) is zero.

**Proof.** Every legal \(h\) equals one unique \(Ez\); substitution into (3) gives (5). If \(N=0\), every \(z\) works. If all \(z\) work, apply \(N\) to each unit vector to see that every column is zero. A zero column permits a group bit to change without changing any row. Conversely, an independently flippable group can be flipped from the all-zero legal state, forcing that column to vanish. ∎

For general laws the exact replacement for \(Nz=0\) is \(\Phi(\mu(Ez))\). Retaining this residual formula gives exact composition even when it is not a linear balance. A nonzero residual for a **nonmaximal** certified partition only shows that those particular groups are not freely selectable. It does not prove that a different, coarser independent partition is impossible.

Writing this residual predicate as \(\rho(z)\), a particular group \(j\) can flip freely exactly when \(\rho(z)=\rho(z\mathbin\oplus e_j)\) for every Boolean \(z\). Necessity follows by applying the claimed operation to each legal \(z\); applying the same involution in the other direction gives equality of the predicates. Sufficiency is immediate. This supplies the exact partial-reuse test beyond affine laws.

## 4. Learning the instruction on native bijections

Let the two supplied bijections be \(f,g:X\to X\). Their graph atoms satisfy

\[
\sum_y F(x,y)=1\quad\text{for each }x,
\qquad
\sum_x F(x,y)=1\quad\text{for each }y.
\tag{6}
\]

At an input with \(f(x)\ne g(x)\), precisely two facts are disputed: the old graph fact is \(1-p\), and the new one is \(q\). The input row becomes \(1-p+q=1\), hence \(p=q\). At an output where the preimages differ, the output row has the same form. Rows where the interpretations agree impose no switch condition.

Create a graph whose vertices are the disputed **graph facts** and whose edges are these derived equality premises. Every changed graph fact is referenced by its input row and output row. Connectedness is now a fact computed from native laws. The builder was not given cycles. At every derived equality edge, (4) licenses propagation. Every original row is either unchanged or an equality between ports in one connected class. Its coefficient sum on that class is zero. Theorem 2 therefore licenses arbitrary choices of entire classes and proves that every legal mixture arises this way.

A source lesson can ask the reader to pin one disputed graph fact, follow its marked equality path, and decode the resulting function. A third bijection obtained by selecting some but not all classes is certified without enumerating permutations. The two graph facts belonging to one input must be switched together because the input row proves their equality; this is derived, not an assumption that a function value is an indivisible choice.

The literal transferable proof is the exactly-one cancellation followed by equality-path propagation and the checked zero-boundary conclusion. It refers only to the primitive ports and equations. It does not refer to the word “permutation,” a cycle name, or a drawing orientation.

## 5. Discovering the interpretation on arbitrary exact covers

Let \(V\) be the site names and \(\mathcal P\) the candidate placement names. A rigid relation \(I\subseteq V\times\mathcal P\) states incidence. A native collection is the unary selection predicate \(X(p)\), subject to

\[
\sum_{p:(s,p)\in I}X(p)=1\qquad(s\in V).
\tag{7}
\]

There is no order on either sort. Placement size is its number of incident sites; the proof imposes no uniform-size bound. Different candidate names remain distinct native choices even when their incidence sets coincide. If the intended subject identifies equal site subsets, normalize those duplicate names in the native input before running the construction and charge that normalization. Empty placements, if admitted, give independently selectable isolated facts; excluding them is an additional native law or an input restriction.

Supply two covers \(U,W\). A placement selected by neither is fixed at zero; one selected by both is fixed at one. Only \(U\mathbin\triangle W\) may change. In particular, unused candidates cannot be recruited to repair a mixture.

At a site covered by one common selected placement, all relevant choices are fixed. At any other site, exactly one \(p\in U\setminus W\) and one \(q\in W\setminus U\) cover it. Restricting (7) yields

\[
(1-h_p)+h_q=1,\quad\text{so}\quad h_p=h_q.
\tag{8}
\]

Equation (8) is the same premise as in the bijection lesson. The discovered binding is: placement membership facts realize ports, a site's exactly-one law realizes the local equality premise, and a path of such premises realizes the source path induction (4). A placement incident to several sites denotes one port referenced by several rows. It is not split into independently selectable site-placement copies.

Every site row is now fixed or an equality edge. The same proof as in Section 4 shows that connected classes of the derived graph give **all** legal exchanges. This covers arbitrarily large finite site and placement lists, unequal placement sizes, and sites incident to arbitrarily many candidates. Extra candidates increase input and indexing cost but do not change (8).

For a fresh pin, propagate its switch value over the discovered class. Opposite pins on one class are impossible, witnessed by a path. Consistent pins leave every other class free. Thus the reader knows an entire family of completions before any source solver is called. Choose values for the free classes and read back

\[
(U\cap W)
\;\cup\;\{p\in U\setminus W:h_p=0\}
\;\cup\;\{q\in W\setminus U:h_q=1\}.
\tag{9}
\]

The result is the requested native unordered collection.

Reversing the order of declarations or rows changes an enumeration, not (2), (8), or (9). Renaming individuals induces a bijection of native facts and carries the proof with it. Function syntax and its explicitly constrained graph give the same equations (6). These statements concern semantic invariance; arbitrary numeric mark IDs and a chosen equality spanning tree need not be identical in two printed presentations.

## 6. The broken transfer: four distinguishable arcs

Let \(a,b\) be unit arcs from \(s\) to \(t\), and \(c,d\) unit arcs from \(t\) to \(s\). The native laws are conservation at both junctions. The supplied interpretations occupy no arcs and all arcs, so the native occupancy bits equal the switch bits. The two rows reduce to one equation and its negative:

\[
a+b=c+d.
\tag{10}
\]

The legal sets are exactly

\[
\varnothing,\ \{a,c\},\ \{a,d\},\ \{b,c\},\ \{b,d\},\ \{a,b,c,d\}.
\]

To verify completeness, the two sides of (10) have the same value 0, 1, or 2. Value 0 gives the empty set, value 2 gives the full set, and value 1 gives one choice from each pair, hence four more sets.

Both \(\{a,c\}\) and \(\{a,d\}\) are legal, but their intersection \(\{a\}\) violates (10). Theorem 1 proves that **no partition** into independently switchable regions describes all legal combinations. This is stronger than finding one unsuccessful partition.

The failed proof step is the whole-region inference without its zero-boundary premise, or equivalently the assertion that legal selections remain legal under intersection. The figure must show (10), not replace all four ports by one unconstrained region or draw overlapping exchanges as if they were independent partition classes.

Two fresh predictions are available directly:

| Request in native occupancies | Visible inference | Outcome |
|---|---|---|
| \(a=1,b=0,c=0\) | (10) reads \(1=d\). | Set \(d=1\); the third state is \(\{a,d\}\). |
| \(a=1,c=0,d=0\) | (10) reads \(1+b=0\), impossible for a bit. | Every completion fails. |

Cancellation of one outward and one return contribution is still valid. Equality propagation remains valid wherever an equality has actually been proved. What fails is an unjustified global closure rule, not integer arithmetic or the entire source lesson.

## 7. Discovering the surviving proof on a connected unbounded family

Take directed paths \(A,B:s\to t\), \(C,D:t\to s\), and a directed cycle \(Z\) through \(s\), with all other path vertices distinct. The four paths may have arbitrary positive lengths and the cycle any length at least two. For an explicit unbounded sequence, take \(A,C\) of length \(\ell\), \(B,D\) of length \(\ell+1\), and the cycle of length \(\ell+1\), for every \(\ell\ge2\). These are the lengths used by the executable generator. The native input consists of separately named vertices, arcs, incidence, Boolean occupancies, and conservation equations. It gives no path identifiers or junction-type labels to the constructor. Random renaming may obscure all construction names. All-zero and all-one states are legal: internal vertices have one entering and one leaving arc, and each of \(s,t\) has equal entering and leaving counts.

Internal conservation proves equality of adjacent arc bits, including all the bits along the cycle. Discovery therefore yields five groups. Denote their bits, only in this explanatory proof, by \(A,B,C,D,Z\), where \(Z\) denotes the entire cycle. Substitution reduces all laws to

\[
A+B=C+D,
\qquad Z\in\{0,1\}\text{ unrestricted}.
\tag{11}
\]

Thus there are twelve legal group assignments: the six choices from Section 6, each with either value of \(Z\). The native graph is connected, and the independent cycle meets the coupled choices at \(s\). Longer paths increase the number of native facts while preserving this quotient. Further independent petals can be added at \(s\) if a growing number of independent groups is desired.

The four path groups are freely selectable under the equality premises alone; under all laws they are coupled by (11). The \(Z\) group is independently switchable under **all** laws, since its entering and leaving coefficients cancel at \(s\). This distinction is visible in the residual row.

A positive request may pin an interior arc of \(A\) to one, an interior arc of \(B\) and one of \(C\) to zero, and an interior arc of \(Z\) to one. Apply the original path proof to those four pins. The residual balance forces \(D=1\). Propagate that value along \(D\). The recovered native state selects every arc of \(A,D,Z\) and no other arc. The independent cycle's cancellation and the branch's balance are both checked at the actual native junction.

For a negative request, pin an interior arc of \(A\) to one and an interior arc of each of \(C,D\) to zero. Equality propagation makes (11) read \(1+B=0\). No value of the unpinned \(B\) or \(Z\) can repair it. This derivation needs the equality proof to carry an interior commitment to the junction and then needs the different balance instruction at that junction. Showing unrelated examples side by side would not prove this request impossible.

### 7.1 One selected boundary distinction changes the move

Cut the proof between a marked internal arc \(x\) on \(A\) and its final arc \(p\) entering \(t\). The path deduction gives the local relation \(x=p\). The junction deduction gives \(p+B=C+D\). Under the request \(x=1,C=D=0\), the local relation permits only \(p=1\), while the junction relation permits only \(p=0,B=0\). Keeping the common boundary mark \(p\) therefore proves incompatibility.

If \(p\) is existentially removed **separately** on the two sides, both sides appear satisfiable: the left uses witness \(p=1\), and the right uses witness \(p=0\). Those are unequal assignments to the same native arc. They cannot be glued. This erased distinction changes an actual purported completion from impossible to spuriously allowed. Restoring the boundary mark fixes the inference. With the neighboring request \(x=1,B=0,C=0,D=1\), both sides use \(p=1\), so the combined move is valid.

## 8. Exact discovery, its efficient subroutine, and its scope

### 8.1 Finite complete discovery

For every finite well-formed input in Section 1, enumerate (2). Group coordinates by their columns over the enumerated legal assignments. This computes the full semantic relation \(\sim\). Equalities receive an exhaustive entailment certificate; every nonequal pair has an explicitly legal switch assignment separating it. Retain \(\Phi(\mu(Ez))\), or its exact finite table, after grouping. Theorem 1 decides whether the whole-region proof applies. Theorem 2 gives its affine form.

Bind proof ports to native disputed facts, equality roles to proved equalities, path roles to sequences of these links, and the free-choice conclusion to a verified residual tautology or zero column. The bindings include the action and the intermediate selection, not only the final feasible vectors. Given a proposed path equality that fails, return a legal native state separating its endpoints. Given an invalid closure inference, return its legal premise selections and decoded illegal conclusion with an offending native law.

This mechanism is complete for the declared **switch-bundle interpretations**: a proof port denotes one native switch or a nonempty set of switches required to take the same value; equality steps mean actual equality of those switches; free choices mean arbitrary assignments to the resulting groups; interface composition means equality of retained boundary values. Every such valid bundle is a subset of one semantic class, every valid equality is recorded, and every claimed conclusion is checked on all relevant Boolean assignments. Enumerating alternative role bindings within these finite classes is terminating if all alternatives are requested. There need not be a unique binding; symmetries can exchange equally valid choices.

This is not completeness for arbitrary interpretations in which a proof port denotes an unconstrained Boolean formula, a newly invented mathematical structure, or a new proof calculus. Those are not the chosen interpretation language. If there is no nontrivial equality/path realization, the procedure says so, provides separating states for the proposed equalities, and retains only the sound primitive checks. The original finite mixing problem is still decided. A resource-limited run must say “not completed” when it exhausts a budget; lack of a certificate is not a mathematical nonexistence result.

### 8.2 Presentation-independent affine discovery

For an affine system, first test

\[
e_i-e_j\in\operatorname{rowspan}_{\mathbb Q}(M).
\tag{12}
\]

An affirmative result supplies rational coefficients \(\lambda\) with \(\lambda^{\mathsf T}M=e_i-e_j\). Multiplying \(Mh=0\) by \(\lambda^{\mathsf T}\) proves the equality. A checker verifies the multiplication against the original rows. Equivalently, construct a rational nullspace basis and group coordinates with identical evaluations on that basis. The method examines the row space, not just rows that happened to be printed with two nonzero entries. It therefore preserves its equality consequences under row permutation, nonzero row scaling, dependent added equations, and replacement by another basis for the same row space. Native renamings merely permute columns.

For bijections and exact covers, the restricted rows are equality edges, so their row space yields precisely the connected classes described above. For the subdivided-flow family, internal equalities yield path groups, the cycle's internal equalities yield the cycle group, and the remaining rational kernel permits distinct values on each pair among \(A,B,C,D,Z\), so no extra equality is inferred. The reduced relation is exactly (11).

**Necessary qualification.** Rational row-space equality discovery is sound but not complete for arbitrary binary integer systems. For example,

\[
h_1+2h_2-3h_3=0
\tag{13}
\]

has binary solutions only \(000,111\): if \(h_3=0\), nonnegativity forces the first two bits to zero; if \(h_3=1\), attaining three forces both to one. All three bits are semantically equal. But the one-dimensional row space spanned by \((1,2,-3)\) includes none of the differences \(e_i-e_j\). A fast result with singleton groups and a residual row therefore does not disprove an independent-region interpretation. Exact finite discovery finds the single region. The complete algorithm uses the finite fallback whenever semantic completeness is required.

The efficient path is sufficient for the unbounded controls. General residual Boolean completion may still require enumeration; one may substitute a certified constraint solver. For network conservation one may use the allowed circulation, residual-path, or cut methods. The construction makes no claim that its solver is faster than those baselines.

## 9. What a visible boundary must preserve

Let a local deduction have feasible relation \(L\subseteq X\times B\), where \(X\) records the local choices retained for the task and \(B\) records boundary assignments. Let its context have feasible relation \(R\subseteq B\times Y\). Exact composition is

\[
G(x,y)\quad\Longleftrightarrow\quad
\exists b\;L(x,b)\land R(b,y).
\tag{14}
\]

If a display replaces \(b\) by a mark \(q(b)\), its proposed composition is

\[
G_q(x,y)\quad\Longleftrightarrow\quad
\exists b,b'\;L(x,b)\land R(b',y)\land q(b)=q(b').
\tag{15}
\]

**Theorem 3 (exact interface criterion).** For fixed \(L,R\), the coarsening is sound and complete exactly when \(G_q\subseteq G\). Equivalently, for every externally retained pair \((x,y)\) produced using matched coarse marks, the two exact feasible-boundary sets have nonempty intersection.

**Proof.** Always \(G\subseteq G_q\), by taking \(b'=b\). Thus equality holds exactly when the reverse inclusion holds. Unfolding (14) gives the intersection formulation. ∎

This is a finite decidable structural condition on unlabelled input constraints and a proposed separator. A decomposition must first be justified. One method enumerates splits of the native laws, retaining every variable referenced on both sides as an initial boundary; conjunction of the two subtheories then gives (14) exactly. Another method projects the full legal relation onto candidate coordinate sets and first checks that every fixed-boundary fiber is the Cartesian product of its left and right projections. Without that lossless-factorization check, projections can already admit false native states before any boundary mark is erased. After this prerequisite, the constructor enumerates retained boundary subsets or finite boundary quotients and checks (14)–(15). Keeping all boundary bits always attains exact composition. A proposal to drop a bit either receives a certificate or a separating \((x,y)\) with explicit inconsistent local witnesses. Section 7.1 supplies such a witness.

For a sharp lower bound, fix a class \(\mathcal C\) of allowed external contexts and fresh requests. For a local choice \(x\), define its acceptance signature

\[
K(x)=\{(R,y):R\in\mathcal C,\ \exists b\ L(x,b)\land R(b,y)\}.
\tag{16}
\]

For the effective construction, the context class is either an explicitly listed finite family of boundary relations, or the unrestricted finite language of Section 1. In the latter case every boundary subset is definable by a finite disjunction of complete pins, and the residual-set characterization below computes the signatures without an oracle for an arbitrary context class. The theorem itself is a statement about a fixed class; it does not decide membership in an unspecified class of mathematical contexts.

**Theorem 4 (necessary visible distinctions, with attainment).** In a deterministic interface protocol in which the local side sends one fixed-width mark, the other side knows the public laws and its own context/request, and no further query of hidden local facts is allowed, an exact protocol must distinguish all distinct signatures (16). If there are \(H\) signatures, exactly \(\lceil\log_2 H\rceil\) bits suffice and are necessary.

**Proof.** If two distinct signatures receive the same mark, choose a context/request in their symmetric difference. The receiving side has identical visible information in the two cases and must return the same answer, which is wrong in one case. Conversely, give one code to each distinct signature and test membership of the received code's signature. ∎

If every full boundary assignment can be required by a fresh pin request, equality of signatures is exactly equality of the residual sets

\[
L_x=\{b:L(x,b)\}.
\]

Indeed a singleton context \(\{b\}\) separates any two distinct residual sets; equal sets give the same result for every context. If a local choice fixes its boundary completely, these residual sets are singletons and all distinct feasible boundary strings must remain distinguishable. If a local choice leaves the boundary open, injectivity on individual strings is not the right lower bound: the required datum is its feasible-boundary set. A local deduction accepting every boundary assignment need not transmit a chosen string just to decide existence.

To construct a native completion, store or recompute a witness \(b\) in the intersection and local extensions realizing it. A yes/no signature alone does not supply a recovered native object. Witness recovery and its cost are separate obligations.

The same partner-set argument appears in the supplied shared-command baseline; the claim here is its application to the boundaries of the discovered proof, together with the exact composition criterion and the concrete erased-boundary failure. It is not presented as a new general communication lower-bound technique.

## 10. Costs and comparison on identical input

Write \(G\) for ground input length, \(d=|D|\), \(T(G)\) for direct evaluation cost of all laws, \(m\) for affine row count, and \(k\) for the number of displayed groups.

| Work charged | Complete finite construction | Structural affine construction |
|---|---|---|
| Native translation | Enumerate typed atoms, function graph laws, and any finite macros; count the resulting \(G\). | Same input and translation. |
| Endpoint checking and restriction | Evaluate both endpoints; build the explicit native-to-switch index. | Same, then construct \(M\). |
| Find proof-role bindings | Up to \(2^d T(G)\) for \(S\); grouping coordinate profiles takes \(O(d|S|)\) bit entries, plus certificate output. | Exact rational elimination and coordinate-signature comparison; polynomial in matrix dimensions and coefficient bit size. |
| Check independent regions | Enumerate assignments to semantic groups, or test closure. A direct pairwise intersection test costs \(O(|S|^2d)\). | Form \(ME\) and test its columns, with the qualification in Section 8.2. |
| Draw and maintain the figure | At least proportional to emitted marks, native legends, and evidence. Full truth tables can be exponential. | Ports, equality spanning trees, residual incidences, and row witnesses; polynomial output for the control families. |
| Locate evidence | Charge the actual path length, inspected row incidences, and native-law witness length. | A long equality path is not a constant-time inference merely because it is drawn as one line. |
| Fresh partial request | Propagate pins; solve the residual relation if needed. Worst case remains exponential. | Exact covers need class pin consistency; the mixed family needs run propagation and the four-bit balance. |
| Recover and check native result | Apply (1), emit the actual relation/function/collection, and evaluate all native laws and requests. | Same; output size is unavoidable. |

Rational operation counts are not bit-complexity claims. A fraction implementation must account for numerator/denominator growth and exact reductions. The structural theorem promises polynomial bit complexity using exact linear algebra, not constant-cost arithmetic or a particular wall-clock improvement by the supplied demonstration implementation.

For justification of that polynomial bound, a rank-\(r\) integer matrix with \(B\)-bit entries has every \(r\)-minor bounded in absolute value by \(r!2^{rB}\), directly from the determinant expansion. Its bit length is \(O(r(B+\log r))\). Elimination can use these integer minors, and the resulting basis coordinates and row witnesses are ratios of such minors. Their lengths and the number of arithmetic operations are polynomial in the explicit matrix dimensions and coefficient lengths. The demonstration uses reduced Python fractions; it does not claim the best possible elimination implementation.

Additional exhaustive outputs have additional costs. Searching coordinate interfaces may examine \(3^d\) assignments of coordinates to left, right, and boundary, followed by finite relation joins. Searching all partitions of a boundary-value set has the corresponding finite partition-enumeration cost. For a lesson with \(r\) fixed port roles, listing all nonempty native-fact bundle assignments can require \((2^d-1)^r\) candidates. The implementation normally emits the maximal equality classes and their explicit binding rather than listing all their sub-bundles. Its optional exact product-factor search also tests coordinate bipartitions; these tasks are not included in the near-linear equality-path reading cost.

Both competitors start from the same native laws and the same pair of legal interpretations. Both may preprocess, cache, rename, use (3), identify exact-cover exchange classes, or run circulation and cut algorithms. There is no established runtime or succinctness separation. The additional deliverable is an explicit, checkable binding of a source proof's premise, gesture, intermediate selection, and conclusion to recipient native facts, with a sharp condition for the stronger inference and a counterexample when it fails.

The linked prior tools already support related but different tasks:

| Pinned source | What it is given | What Q142 must additionally discover |
|---|---|---|
| [Shared command views](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b5f85c170c7ab5ab0d6c2110e97ed5f501675bb6/tools/engines/shared_command_views/README.md) | The same named command alphabet and agreement via a common quotient. | Bind an equality/cancellation proof to unrelated native predicates and laws. |
| [Lattice languages](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b5f85c170c7ab5ab0d6c2110e97ed5f501675bb6/tools/engines/lattice_languages/README.md) | Finite lattice orders and, for transport, a supplied bounded lattice homomorphism. | Recover the role binding instead of receiving a structural map. |
| [Translation exercises](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b5f85c170c7ab5ab0d6c2110e97ed5f501675bb6/docs/domain-problems/translation-exercises.md) | A known history-to-permutation dictionary and specified competing readings. | Locate a realization of an intermediate proof before choosing separating requests. |

The construction supplies those missing bindings within its declared finite proof vocabulary. Its limits are explicit: unsupported interpretations are not silently treated as false, a failed fast recognizer is not a semantic impossibility certificate, and scripted successful readings are not evidence of human learning.

## 11. Executable deliverables, figures, and fresh readings

The package includes the full Python implementation, native inputs, source proof, target bindings, native decisions, reader traces, and figures. The producer and checker use Python 3.10 or later and the standard library. The optional PNG exporter uses matplotlib. The offline [proof atlas](proof-atlas.html) prints the native legends and every equality/gate warrant; its controls check a chosen complete selection and recover its actual native tuples. It does not mislabel failure of one complete selection as impossibility of a partial request.

| File or entry point | Obligation implemented |
|---|---|
| `code/q142.py`, `produce` / `check` | Native validation, switch restriction, equality discovery, residual certificate, and independent proof checking. |
| `lesson` and `produce --lesson` | Freeze the source inference scheme and bind its roles to newly discovered native facts. |
| `read-pins` / `check-reading` | Apply and replay the marked inference steps before completion search. |
| `solve` / `check --decision` | Return an actual native interpretation or check that every permitted completion fails. |
| `code/interfaces.py` | Exhaustively discover lossless coordinate separators and test whether deleting a boundary distinction changes composition. |
| `code/proof_atlas.py` | One renderer for all native sources, including full native legends, endpoint polarities, original-law evidence, and prior reader traces. |
| `code/audit.py` and `code/verify_package.py` | Independent small-instance differential audit and replay of the delivered evidence. |

Run from the extracted package directory:

```sh
python3 code/q142.py selftest
python3 code/audit.py
python3 code/interfaces.py selftest
python3 code/verify_package.py evidence
```

Generate another target and new partial requests after the same source lesson:

```sh
python3 code/q142.py demo --output fresh-evidence --seed 987654 --size 11
python3 code/proof_atlas.py fresh-evidence fresh-proof-atlas.html
```

The diagram reader and complete source solver are different functions. `read_from_marks` propagates certified equalities, applies interval bounds or a one-unknown calculation at a displayed residual row, proposes any remaining bits as zero, checks that one proposal, and decodes it when valid. It never searches alternative assignments. If its rules do not decide the request, it returns `undetermined`. The complete solver can then search the residual relation. `check_reading` replays every claimed intermediate step, rather than trusting the terminal prediction. Certificate validation is preprocessing; it can involve exhaustive evaluation in exact mode and is charged accordingly.

In the delivered run, the lesson was frozen before recipient generation with SHA-256

```text
3a540dcf9497d45f67e29d74dad850f87c6ebe15bb170b8da179ef3ceb04c14d
```

The generation seed is `1422026`, and the mixed-family size is `7`. The manifest records each prior reading's hash before the complete solver is invoked. Reproduction executes that ordering; the hashes identify the data, not a claim about a human experiment or a trusted external timestamp.

### 11.1 Source: a marked step and an actual third bijection

The source has seven individuals, 49 graph facts, and 14 disputed facts. The constructor finds three independent groups of sizes 4, 4, and 6. For example, mark **E1** binds these two distinct native graph facts:

| Port | Native graph atom | \(u\) | \(v\) |
|---|---|---:|---:|
| `f200609` | `R9c54e9(n4f6925, n4f6925)` | 1 | 0 |
| `f3d7199` | `R9c54e9(n931242, n4f6925)` | 0 | 1 |

The original output law `onto:n4f6925` proves `h(f200609) = h(f3d7199)`. It does not prove equality of the native truth values. The source reading selects **B1**, propagates through **E4, E5, E10**, and uses **Z** to keep the other two groups at zero. Native readback swaps `n1a4365` and `n1f3f6c` and fixes the other five individuals. This third bijection differs from both supplied endpoints. See `evidence/source-lesson.md`, `source-reader-prediction.json`, and `source-decision.json`.

![The bijection lesson, with three discovered independent groups.](evidence/source-connected.png)

### 11.2 Fresh exact-cover request

The target has 1,044 explicitly listed native facts, including fixed incidence, and 20 disputed membership facts. The constructor finds four independent groups of five facts each. This permits all \(2^4=16\) group assignments. No cover decomposition was given to the constructor.

The fresh native request is `f2936cd=1`, selecting placement `pba70cb`. It sets the switch of **B3** to one. The literal P2 step follows **E2, E6, E15, E16**. The native interpretation of that one group is:

| Native membership fact | Placement | \(u\to v\) | Result at \(h=1\) |
|---|---|---|---|
| `f2936cd` | `pba70cb` | \(0\to1\) | Select |
| `f293ce2` | `p9d5d24` | \(1\to0\) | Remove |
| `f546959` | `pcc2ad4` | \(0\to1\) | Select |
| `fcbfd60` | `p7d8cdc` | \(0\to1\) | Select |
| `ffb20de` | `p6d21d1` | \(1\to0\) | Remove |

**Z** certifies that the other three groups remain freely selectable. Choosing them as zero returns a cover with thirteen selected placements. The reader constructs that cover before the source solver verifies it. The fresh conflicting request also requires `ffb20de=1`, which would set its switch to zero. The same equality path now demands both zero and one for **B3**, proving that every completion fails. These are the first two entries of `evidence/transcripts.md`, with full native outputs in the adjacent JSON.

![Transfer of the source lesson to four discovered exact-cover exchanges.](evidence/cover-connected.png)

### 11.3 Fresh connected mixed request

The target has 38 disputed occupancy facts, 2,698 total native facts after expanding fixed incidence, and five discovered groups. Its displayed gate is

\[
\boxed{\text{J1}:\quad B_1+B_2-B_3-B_5=0.}
\]

**B4** has zero coefficient and is independently switchable. This does not arise by drawing disconnected examples. The *same original native row* `balance:v97f550` is

\[
\begin{aligned}
&h(\texttt{f317daa})-h(\texttt{f6238cd})
+h(\texttt{f8876d5})+h(\texttt{f90e43e})\\
&\qquad-h(\texttt{f933506})-h(\texttt{fb6bb19})=0.
\end{aligned}
\]

P2 and P3 identify these terms as

\[
B_2-B_4+B_1+B_4-B_3-B_5=0.
\]

Thus the independent group's cancellation and the coupled path choices meet at an actual native conservation law. The atlas displays this row before and after substitution.

For the positive request, **P2** yields

\[
B_1=0,\quad B_2=1,\quad B_3=0,\quad B_4=1.
\]

Reading **J1** gives \(1-B_5=0\), so set \(B_5=1\). The reader propagates this value through **E15, E16, E20, E25, E27, E32** and decodes a native state selecting 22 arcs. Its complete selection is \((0,1,0,1,1)\), displayed below. The solver is consulted only after this reading and construction.

For the negative request, **P2** yields \(B_1=B_2=B_5=1\) and \(B_3=0\). The same gate reads \(1=0\), regardless of **B4**. The reader records a lower and upper bound both equal to one for a row that must equal zero, so every completion fails. These traces appear in `mixed-reader-1.json` and `mixed-reader-2.json`; they are not retrospective paraphrases of solver answers.

![The mixed figure: four groups meet a balance gate, and B4 has a certified zero residual column.](evidence/mixed-connected.png)

### 11.4 Verification results and their limits

The eight built-in test groups passed. They check function-versus-graph equivalence, presentation reversal, unequal placement sizes and unused candidates, the four-arc failed intersection, the connected family at path sizes 2, 5, 11 and 23, the rational/binary equality distinction, general Boolean syntax, and rejection of altered premises, intermediate steps, or native readback. These finite tests supplement the unbounded-family proof; they do not establish it by sampling.

An independent deterministic audit generated 864 partial requests over small integer systems with one through six disputed bits. It evaluated the original native laws on every binary assignment and compared the result with the producer/checker. All 864 solver decisions agreed. The prior reader returned 587 correct positive predictions, 205 correct negative predictions, and 72 explicit `undetermined` results. The latter are outside that local reader's decision rules, not unresolved cases of the finite mixing problem. The complete solver decided them. The audit also rejected altered displayed-gate coefficients and an altered reader conclusion. The code and exact counts are in `code/audit.py` and `evidence/differential-check.json`.

The interface test discovers fifteen lossless coordinate separators of a five-bit native instance, finds the path/branch separator without supplied labels, and rejects erasing its boundary. It also rejects an unjustified projection of a parity relation, checking the prerequisite from Section 9. The recorded result is `evidence/interface-check.json`.

The offline atlas's arithmetic and control logic were checked against its four supplied native states, a forbidden coupled flip, and an allowed independent flip. Its exported PNG layout was inspected separately. This is an artifact check, not an experiment on human reading or a browser-performance measurement.

## 12. Resolution of the requested obligations

| Requested issue | Resolution |
|---|---|
| Common native language, functions, changing collections, evaluation costs | Section 1 and executable typed JSON grammar. |
| Find an actual compatible mixture or prove none exists | Bijection (1) and complete finite decision/checking procedure. |
| Derive safe groups and explain the primitive device's prior design | Sections 2–3; exact semantic classes and explicit author choices. |
| Learn on bijections without supplied cycles | Section 4 and the frozen source proof with a third native bijection. |
| Transfer to unordered, heterogeneous exact covers without a supplied pairing | Section 5, equation (8), and the fresh cover traces. |
| Preserve inference under reordered presentations and function graph syntax | Semantic invariance proof and executable checks. |
| Refute the region rule for the four-arc control; make positive and negative predictions | Section 6, the intersection witness, and native decisions. |
| Find reusable proof fragments in connected growing mixed inputs | Sections 7–8, row-space witnesses, equality propagation, and retained balance. |
| Distinguish an actual combined move when a boundary is kept or erased | Section 7.1 and checked boundary evidence. |
| Discover native bindings of premises, gesture, intermediate selection, and conclusion | Inspectable P1–P5 scheme, target transports, and prior reader traces. |
| Give a sharp structural and visibility condition with an attaining construction | Theorems 1–4, exact residual interfaces, and the signature quotient. |
| State coverage and unsupported outcomes | Complete finite switch-bundle discovery; sound rational subroutine; explicit local-reader `undetermined`. |
| Allow the symbolic baseline and charge all work | Section 10; no claimed speed separation. |
| Supply runnable producer/checker, figures and marked fresh decisions | Section 11 and the complete accompanying files. |

All mathematical assertions used to license the demonstrated moves have proofs above and executable checks in the package. The remaining limits are declared coverage boundaries: unrestricted invention of arbitrary proof languages, a polynomial algorithm for every finite constraint source, and measured human learning are not claimed.
