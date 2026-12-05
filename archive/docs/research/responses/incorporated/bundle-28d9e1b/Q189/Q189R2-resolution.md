# Q189, request 02 · Discovering reusable parts and their exposed meaning

## Result

The missing step in the first response was a procedure that finds alternative units before deciding how to draw them. A decomposition theorem for one subject did not supply that general design step.

This response supplies an effective discovery method for finite affine state relations over prime fields, together with a complete finite projection search for arbitrary finite relations. The affine method receives native state tables, native composition operations and the promised uses. It computes candidate factors, every competing circuit-basis decomposition, public local drawing rules, and the information required when an assembly becomes one reusable part. It does not receive a proposed factor library, a decomposition oracle, a graphical boundary, or an input/output orientation.

The worked source has seven irreducible projection factors and 28 irredundant basis decompositions. The method discovers triangular and quadrilateral parity parts. Promotion discovers a new outer parity relation and a hidden degree of freedom. Depending on the native promise, a reusable part exposes its feasible assignments, a multiplicity, or a phase value with exact readback. These are three completed languages with different guarantees, not three names for one unspecified interface.

A fixed public procedure was also given to a separate designer process with a previously unworked 27-row source over the three-element field. It recovered its own weighted parts, 29 decompositions, and a minimal phase interface. Independently authored constructions and their native readback are recorded separately. These are reproducible agent/process tests, not claims about human learning performance.

## 1. Native input, actual resources and the promised range

### 1.1 The input class

The structural method takes:

1. A prime field \(\mathbb F_p\), with its specified scalar values and arithmetic.
2. A finite nonempty stock \(\Gamma\) of finite relations \(R\subseteq\mathbb F_p^V\), given as allowed native assignments. The same method accepts equivalent affine equations or an affine basis after verifying the same denotation.
3. Native operations that include renaming observations, taking independent copies, requiring named observations to agree, identifying observations, and existentially hiding them. These are applicability conditions, not operations added by the renderer. Supplied fixed-value operations are listed separately. A subject lacking one of these constructors needs a different discovery proof; the present program does not silently grant it.
4. The uses of a completed part: which identities may be attached later, whether only feasibility matters, whether hidden assignments are counted, and which old observations may later be queried.
5. Ordinary editable drawing materials: finite marks, readable labels, curves and explicit matching of identities. No subject-specific palette or port geometry is supplied.

A relation is affine if it is \(a+U\), where \(U\) is a linear subspace. This condition is checked from the native table. An empty relation arising from composition denotes contradiction; a requested feasible state then fails. The main factor-discovery theorem assumes nonempty supplied relations. A supplied empty relation can instead be retained as an explicitly typed contradiction, without pretending to discover useful circuits in it.

Unconstrained scalar observations are available only if the native source supplies them or constructs them. For a nonconstant affine coordinate, its projection is all of \(\mathbb F_p\), which supplies a free scalar. A stock consisting only of fixed observations does not thereby acquire free observations. The implementation records and checks this resource distinction.

### 1.2 The range is specified before the graphics

Let \(\mathcal N_\Gamma\) be the least collection of native relations generated from \(\Gamma\) and its stated resources by its stated native operations. This is a mathematical construction class, defined without reference to a renderer.

The discovery result will satisfy

\[
\mathcal N_{\text{discovered parts}}=\mathcal N_\Gamma.
\]

The left-to-right inclusion is important. Factors that reproduce one source after recombination are not automatically authorized as public parts: arbitrary new assemblies of those factors could enlarge the native range. Each discovered factor needs a native construction certificate.

The examples below also identify these closures directly: the main binary source with supplied value pins generates all affine binary relations; the unpinned four-variable parity source generates precisely the linear relations admitting the all-ones assignment; the held-out ternary-field source derives addition and all scalar pins and therefore generates all affine relations over \(\mathbb F_3\).

### 1.3 Equality and identities

For a part whose only public identities are \(B\), feasibility equality means equality of its relation on assignments to those named observations. This is not equality of original hidden state records. If counts or old named probes matter, their preservation is an additional native promise, handled in §6.

Each new instance of a public part has fresh private identities. Identifications between instances are explicit. A private identity used elsewhere in the same native construction must remain exposed at that cut; it cannot be independently hidden in both fragments and then treated as two fresh independent choices.

## 2. A finite discovery procedure, rather than a condition on a proposed language

### 2.1 General finite relations: search exact projection factors

For a finite native relation \(R\subseteq D^V\), enumerate every coordinate projection \(\pi_S R\). A family of scopes \(\mathcal S\) is a lossless decomposition precisely when

\[
R=\{x\in D^V:\forall S\in\mathcal S,\ x|_S\in\pi_SR\}.
\tag{1}
\]

This can be decided from the table. More explicitly, for each forbidden assignment \(x\notin R\), record all scopes whose projection excludes \(x|_S\). A family satisfies (1) exactly when its scopes cover every forbidden assignment in this sense. Enumerate the inclusion-minimal covers, not only binary splits. All projections and their public tuple rules are computed, not supplied.

For example,

\[
R=\{000,100,010,001\}
\]

is the agreement of its three two-coordinate projections, each excluding \(11\). Any two of those projections miss one forbidden pair. A binary-only decomposition search would miss this particular three-factor decomposition. The projection/join literature explicitly distinguishes multiway decompositions from cascades of binary projection decompositions. [Fagin, *Normal forms and relational database operators* (1979)](https://s3.us.cloud-object-storage.appdomain.cloud/res-files/500-sigmod79.pdf).

The complete program `projection_search.py` performs this search and independently checks each returned cover by direct native agreement. It also checks that ternary parity has no nontrivial proper projection factors. The latter result is limited to that search class: it is not an impossibility theorem for helper variables or other native constructions.

For arbitrary finite relations this search can still leave large local tuple tables. That is an honestly charged fallback. The affine method below discovers compact equations and their physical use instead of publishing those tables.

### 2.2 Recognize the affine structure from the native table

Choose any \(a\in R\), and compute

\[
U=\operatorname{span}\{x-a:x\in R\}.
\]

Every supplied row belongs to \(a+U\). Check \(|R|=p^{\dim U}\), after eliminating duplicate rows. Equality of these finite sets then follows. On failure, return an assignment in \(a+U\setminus R\) as a witness that this affine specialization does not apply.

The result does not depend on which \(a\in R\) was chosen. A different choice differs from it by a vector in \(U\).

Compute the annihilator

\[
W=U^\perp=\{h\in\mathbb F_p^V:\forall u\in U,\ h\cdot u=0\}.
\]

Each \(h\in W\) gives the native equation

\[
h\cdot x=h\cdot a.
\tag{2}
\]

Thus the input rows determine all linear restrictions on their observations. No input equation or token is privileged.

### 2.3 Discover irreducible local factors

Enumerate the nonzero vectors of \(W\) modulo multiplication by a nonzero scalar. Retain those with inclusion-minimal nonempty support. Call such an equation a **circuit equation**; here “circuit” is a linear-dependence term, not an assumed electrical or graphical part.

For a circuit \(h\) with support \(S\), the relation

\[
F_h=\{y\in\mathbb F_p^S:h|_S\cdot y=h\cdot a\}
\tag{3}
\]

is exactly \(\pi_S R\). This is a native certificate for treating the factor as independently usable.

**Proof.** Equations on \(\pi_SR\) are exactly the vectors of \(W\) supported in \(S\). That subspace is one-dimensional. Otherwise two independent vectors supported in \(S\) could be combined to cancel a nonzero coordinate, leaving a nonzero vector with support properly smaller than \(S\), contradicting minimality. Therefore (3) gives all equations of the projection. ∎

The linear identity used here is
\[
(\pi_SU)^\perp
=\{h|_S:h\in U^\perp,\ h|_{V\setminus S}=0\}.
\]
A circuit equation has a nonzero coefficient on every coordinate of \(S\). Given any assignment on a proper subset of \(S\), choose an omitted coordinate to solve the equation. Hence every proper projection of \(F_h\) is full. The factor cannot be reconstructed as an agreement of proper projections on its existing coordinates; this is the precise irreducibility asserted here.

### 2.4 Discover every competing circuit-basis decomposition

Circuit vectors span \(W\). To prove this, take a nonzero vector \(h\) of nonminimal support. Choose a nonzero \(g\in W\) with smaller support contained in that of \(h\). Cancel one coordinate of \(h\) using a scalar multiple of \(g\). Both terms in the resulting expression for \(h\) have smaller support. Induction reaches circuit vectors.

Enumerate every independent subset of circuit vectors of size \(r=\dim W\). Each is a basis \(h_1,\ldots,h_r\), and

\[
R=\Join_{i=1}^r F_{h_i},
\tag{4}
\]

with every original observation retained, including any unconstrained observation. The choices can differ in arity, in which observations one part relates, and in the patterns of overlap between parts.

The method reports all choices and their exact finite costs. Under the particular objective “minimize the total number of nonzero scalar incidences in independent equation parts,” minimize

\[
\sum_{i=1}^r |\operatorname{supp}(h_i)|.
\tag{5}
\]

This is not an invented cognitive score. It is a count of contact-value incidences that an author must specify in this convention. Return all ties.

Restricting to circuits does not miss a minimum for (5). If a basis vector is nonminimal, express it as a combination of smaller-support vectors. At least one lies outside the span of the other basis vectors and can replace it with lower incidence cost. Repeating this reaches a circuit basis. This argument does not claim optimality over factors with new hidden variables, arbitrary whole-system macros, or every graphical language.

For a second exact dictionary count, the implementation identifies one-equation rules up to contact permutation and uniform nonzero rescaling of the entire equation. It reports the number of distinct resulting types. That count is not an empirical measure of how hard a person finds the rule. Without a supplied preference between incidences, dictionary size and later uses, the result remains the explicit set of alternatives.

### 2.5 Coverage of the independently defined native range

Each circuit factor is a native projection of a source relation. Equation (4) reconstructs that source by native agreement. These two translations extend through all native constructors, giving

\[
\mathcal N_{\{F_h\}}=\mathcal N_\Gamma.
\]

Here the discovered stock retains the stated native resources and any free scalar derived from a source coordinate. This includes the full-relation case \(W=0\), where there are no circuit equations and independently free coordinates reconstruct the source.

This proves both directions for arbitrarily large future assemblies. It is not a statement merely about the original finite table.

The certificate is about relation semantics. If a circuit factor was discovered by existentially projecting a source relation, the hypothetical witnesses of that discovery are not automatically counted as private states of each later factor instance. The factor's native states are its tuples in (3). Section 6 counts the actual private variables of an authored assembly, with those identities kept explicit. Confusing these two counts would invalidate the weighted comparison.

For example, each triangular projection in §4 has two lifts into the six-coordinate source. Assigning each triangle a weight of two merely because of that proof would incorrectly give the three-triangle reconstruction weight eight for each six-coordinate assignment. Discovery witnesses are not authored private states. A native brief that instead counts derivation histories would need those histories or weights retained and a separate weighted factorization proof; it is outside the set-relation discovery theorem.

## 3. Deriving a public spatial convention from the factors

### 3.1 Contacts, local states and agreement

An equation (3) with \(s\) nonzero coefficients yields an \(s\)-contact relation cell. Each contact refers to a named scalar observation and displays its coefficient. The cell displays the right-hand scalar. Its local state rule is:

> The weighted sum of the contact values equals the displayed scalar in the given native field.

This is an operational rule requiring \(O(s)\) field operations to check a marked state; it is not a code for a concealed \(p^{s-1}\)-row table. The contact count, coefficients, right-hand scalar and permissible argument symmetries are discovered from the native relation.

For the binary homogeneous factors in §4, every nonzero coefficient is one. The rule becomes “an even number of contact values are one.” Draw the contacts on the sides of a polygon. Three contacts give a triangular parity patch; four give a quadrilateral parity patch. A bit is an unfilled or filled contact. These shapes are chosen after deriving the arities and permutation symmetries. No side is inherently an input or output.

The field's finite set of distinguishable values justifies the finite marking alphabet in this example. The method makes no general assumption that every mathematical subject must have a discrete alphabet.

### 3.2 What spatial assembly means

Sewing two explicitly matched side contacts means that they denote the same native scalar observation. In an ordinary sheet layout, the resulting side can carry a single value mark, so agreement follows from using one record. With separate sheets, use explicit identity references. Reusing a spelling from another author's namespace without a declared identification does not create agreement.

A native observation may participate in more than two cells. The complete convention therefore permits branching identity references. Intersections of strokes do not identify observations. A pure two-manifold sewing rule, where at most two faces use an edge, would restrict the native operations and is not silently substituted for them.

For a flat illustration, enumerate cyclic contact orders and side matchings, accepting only layouts with the declared native incidences. A particular drawing need not exist as a planar disk. The reference-cell convention always exists: put each finite cell on a separate region, label its contact references, and draw or list exactly the intended identifications. Its adjacency has native meaning; its distance, clockwise order and proximity do not acquire additional meaning without a stated policy.

Thus two physical styles are available under the same native semantics:

- **Sewn patches:** a public scalar can be one physical marking on an identified side; multiway use needs a branching seam or a change of layout.
- **Reference cells:** old placements can remain fixed; explicit names and matches carry identity, including arbitrary multiway agreement.

They have different physical assembly promises. The native relation does not select a unique font, polygon shape beyond the chosen contact convention, or page arrangement.

### 3.3 Assemblies, marked states and equality

An unmarked assembly denotes all simultaneous assignments satisfying its cells, after the declared identifications and hiding. Every construction therefore denotes the result of actual native operations. A marked full assignment is lawful exactly when every local cell rule holds. The small rules make that check visible.

If the author requires a nonempty unmarked result, solve the derived affine boundary equations. An inconsistent reduced row \(0=c\), \(c\ne0\), is a refusal certificate. Retaining the row operations supplies a linear-combination certificate for that contradiction. It is unnecessary to reconstruct the original source table.

For feasibility equality, reduce the equations on the same public identities to canonical affine relations. Row permutation, nonzero row scaling and addition of one row to another preserve the solution set; inserting or deleting a redundant equation does too. Gaussian elimination proves completeness of this equality procedure. When private coordinates are hidden, eliminate them before comparing. Empty relations have one explicit contradiction normal form for each public identity set.

Geometry alone enforces declared identification when two contacts literally use one scalar mark. Parity cancellation can explain an external law. It does not make every possible conjunction nonempty, select a preferred factorization, or preserve erased witnesses. The needed checks and annotations are explicit.

## 4. Fresh native source: the parts are not in the input

The source gives the following allowed assignments, in the order \(a,b,c,d,e,f\), native arithmetic modulo two, and the operations in §1. For this primary brief, fixed values zero and one are supplied native operations. They are listed in the input file; they are not silently inferred from a homogeneous relation.

\[
\begin{array}{cccccc}
a&b&c&d&e&f\\\hline
0&0&0&0&0&0\\
0&0&1&0&1&1\\
0&1&0&1&1&0\\
0&1&1&1&0&1\\
1&0&0&1&0&1\\
1&0&1&1&1&0\\
1&1&0&0&1&1\\
1&1&1&0&0&0
\end{array}
\]

There are no input equations, polygons, proposed groups or graphic boundaries.

### 4.1 What the algorithm finds

The direction space has dimension three. Its annihilator has dimension three and exactly seven nonzero vectors. Their supports are

\[
abd,\quad bce,\quad acf,\quad def,
\qquad
abef,\quad acde,\quad bcdf.
\]

Every one of the seven is support-minimal. In particular, the quadrilateral supports are not discarded as reducible simply because triangular supports also exist: no displayed triple is a subset of one of those quadruples.

Each triple projection has the four even-parity assignments \(000,011,101,110\). Each quadruple projection is four-variable even parity. The public library therefore has triangular and quadrilateral parity types, with their native projection certificates.

The independent circuit bases are exhaustively classified as follows:

| Basis arities | Number of bases | Incidences |
|---|---:|---:|
| \(3,3,3\) | 4 | 9 |
| \(3,3,4\) | 12 | 10 |
| \(3,4,4\) | 12 | 11 |
| **Total** | **28** | |

The three quadrilateral rows are dependent. Any three of the four triangular rows are independent. Hence the incidence objective has four tied minima; it does not privilege one triangle arrangement.

One discovered minimum is

\[
a+b+d=0,\qquad b+c+e=0,\qquad a+c+f=0.
\tag{6}
\]

This can be drawn as three triangular faces meeting at one geometric interior vertex: the spokes carry observations \(a,b,c\), and the outer sides carry \(d,e,f\). The geometric corner itself is not initially an additional native observation.

Every one-coordinate and two-coordinate projection of the source is full: its annihilator has no nonzero row of support smaller than three. Thus conjunctions of proper unary and binary projections on these original identities cannot recover the source. Three-contact parts are the first informative arity in this search, rather than an assumed preference for triangles.

### 4.2 The complete native range of this kit

Ternary parity realizes addition: \(x+y=z\). Repeated contacts give a zero constraint, for example \(x+x+z=0\). A free bit is a coordinate projection of a parity part. Chains of ternary additions implement an arbitrary finite parity equation, with uniquely determined partial sums. A supplied one pin supplies an affine right-hand side one. Conjoining equations gives every finite affine binary relation, including contradiction when requested equations conflict.

Conversely, native agreement, identification, renaming, value restriction and hiding preserve affine relations or produce the empty relation. Thus the exact native range is all affine relations over \(\mathbb F_2\), together with empty relations on declared public identities.

The theorem in §2.5 also works without the one-pin resource. In that case the range is homogeneous linear relations, and all-zero remains a feasible assignment. This resource distinction will matter again in §8.

## 5. Promotion discovers the interface of a larger part

### 5.1 The boundary is determined by the native cut

For a finite group of cells in a larger assembly, retain every observation used by a cell outside the group and every observation required by the promised public use. These identities form its attachment set \(B\). The other identities \(H\) may be hidden under the chosen contract. This derives a boundary from actual native incidence and intended observation, not from a preassigned drawn perimeter.

For a standalone completed assembly, an author may choose which native identities are to be available to future agreement. The procedure computes the consequences of that choice. It cannot recover an unstated intention about future private probes; §6 gives the completed alternatives.

### 5.2 Exact elimination, not column deletion

Write the assembly's equations as

\[
M_Hh+M_Bb=c.
\]

Use row operations to eliminate the hidden columns. The projected relation on \(B\) is defined by every resulting equation whose hidden coefficients are zero. Equivalently, retain the linear combinations of original equations in which all hidden coefficients cancel, then restrict to \(B\).

**Proof.** For a proposed \(b\), the hidden system is \(M_Hh=c-M_Bb\). It is solvable exactly when every row combination annihilating \(M_H\) also annihilates \(c-M_Bb\). Those are precisely the retained boundary equations. ∎

Deleting hidden columns from the original equations is wrong. Retaining only original equations already supported on the boundary is also wrong: new boundary equations can require cancellation between several rows.

Apply the same circuit and basis discovery to this projected affine relation. The resulting cells are new reusable parts. Their native certificate is the already verified assembly followed by hiding. They can themselves be assembled and promoted again. The exact native range does not grow.

### 5.3 The fresh source discovers a hidden phase

Expose \(B=\{d,e,f\}\) in (6). None of its three chosen equations is supported on \(B\). Their sum is

\[
d+e+f=0.
\tag{7}
\]

The exact lift is

\[
a=t,\qquad b=t+d,\qquad c=t+f,
\qquad t\in\mathbb F_2.
\tag{8}
\]

Equation (7) is necessary by cancellation. Formula (8) proves it is sufficient and that every permitted external assignment has exactly two original assignments.

For external values \(d=e=f=0\), the two native states are \(000000\) and \(111000\). Both are locally valid in the three triangular cells. Their outer markings agree; a later observation of \(a\) separates them.

The new part can therefore be:

| Native promise | Public reusable part |
|---|---|
| External feasibility only | One parity triangle on \(d,e,f\) |
| Number of original private assignments | That triangle with multiplicity \(2\), stored as exponent \(1\) |
| Later access to \(a,b,c\) | That triangle with phase \(t=a\) and the two decoder equations in (8) |

After the phase value is supplied, the remaining multiplicity is one; it is not still two. This distinction is displayed in the figure and recorded in the executable exports.

![Two native assignments with the same outer parity values, and the three alternative export policies.](Q189R2-evidence/parts-and-phases.png)

Three original private observations have become one field-valued phase handle with exact formulas. The solution therefore neither treats a large part as an unqualified stamp nor forces all its original events to remain separate drawable units.

## 6. The exact promotion and substitution theorem

### 6.1 What may be forgotten

Let a nonempty completed assembly have native relation \(R=a+U\) on its actual coordinates \(H\sqcup B\). Write

\[
T=\pi_BR,\qquad K=\ker(\pi_B|_U),\qquad \nu=\dim K.
\]

For every \(b\in T\), its lifts form an affine translate of \(K\). Therefore exactly \(p^\nu\) native assignments lift each permitted boundary assignment. This proves the feasibility and counting exports in §5.

An empty assembly relation has an explicitly false interface and count zero. There is no basepoint or nonempty fiber for which to infer a phase dimension.

Now let \(O=(f_1,\ldots,f_m)\) be the promised native linear probes. Coordinate queries are a special case. Affine probes are handled by separating their known constants from their linear parts. Compute the restrictions \(f_i|_K\), and let

\[
\rho=\dim\operatorname{span}\{f_1|_K,\ldots,f_m|_K\}.
\tag{9}
\]

Choose \(\rho\) of these restrictions as a basis. Expose the actual values of the corresponding probes as phase handles. No arbitrary invented hidden coordinate needs to be given native meaning.

For each other probe \(f\), compute coefficients \(\lambda_i\) such that
\(f|_K=\sum_i\lambda_i f_i|_K\). The linear functional
\(g=f-\sum_i\lambda_i f_i\) vanishes on \(K\), so it factors through the linear map \(U\to\pi_BU\). Extend that functional from \(\pi_BU\) to the full boundary vector space. Adding the offset determined by \(a\) gives an explicit affine decoder

\[
f(x)=\alpha_f\cdot b+\sum_{i=1}^{\rho}\lambda_i t_i+\beta_f.
\tag{10}
\]

Gaussian elimination computes all these coefficients. The augmented interface is the exact joint relation on \(B\) and the chosen handles, with these named decoders. Its remaining fiber has dimension \(\nu-\rho\).

### 6.2 Why this amount is necessary

Fix a feasible \(b\). The tuples of promised probe values range over an affine space of dimension \(\rho\), so there are \(p^\rho\) distinguishable tuples. Any exact interface using \(k\) additional \(\mathbb F_p\)-valued fields has at most \(p^k\) distinct values at that boundary. Consequently \(k\geq\rho\). The construction attains equality.

This lower bound is relative to the stated field-valued interface and the promise that these probes can be recovered. A single arbitrary-size text field is not counted as one scalar. If later contexts are intentionally forbidden to observe some probe distinctions, a smaller interface may be appropriate; recompute (9) for the actual promise.

Rank zero does not authorize deletion of a promised probe's meaning. It means that its value is already determined by the boundary, and the decoder in (10) must remain available. Two refinements can have different boundary-determined probes despite both needing zero extra phase values; §8.3 gives an explicit separation.

The implementation accepts arbitrary finite lists of coordinate probes and computes their rank-minimal interface. The theorem also covers supplied linear forms; a designer can compute their restrictions by the same stated matrix procedure. The delivered command-line input does not claim a general linear-form probe parser.

### 6.3 Substitution, including counts

Let \(C\) be any continuation whose native agreements use only the exported identities and whose private identities are fresh.

For **feasibility**, two parts with the same relation \(T\) are interchangeable: agreement with \(C\) and any subsequent projection give the same relation. Existential quantification over each part's private coordinates can be performed before or after agreement because \(C\) does not refer to those coordinates.

For **counts**, attach the function

\[
w(b)=
\begin{cases}
p^\nu,&b\in T,\\
0,&b\notin T.
\end{cases}
\]

Counted independent agreement multiplies the factors' weights, and hiding sums over the hidden public assignments. Equal exported weight functions therefore remain equal in every such continuation. In the affine case the feasible fibers have constant size, so a relation and one exponent suffice.

If previously promoted instances carry exponents \(\nu_1,\ldots,\nu_s\), and a new promotion hides \(\eta\) independent affine degrees of freedom from their current public assignments, the new exponent is

\[
\eta+\sum_{i=1}^s\nu_i.
\tag{11}
\]

This assumes that each instance's private identities are fresh. A native identity used across a cut must have been public. If one input deliberately erased its counts, the engine propagates an unknown count; it does not manufacture a multiplicity from feasibility.

For **named probes**, substitute the exact joint relation on attachment values and promised probe values, and its weights if counted. Equation (10) is a compressed exact description of that joint relation. Every permitted probe agreement or query can then be evaluated without reopening the original assembly. Equality of attachment relations alone is insufficient.

These are sufficient guarantees for all permitted continuations. When the brief supplies arbitrary value pins and observation of the public identities, a difference can also be separated by a concrete continuation that fixes a differing public tuple. The minimal-handle claim in §6.2 needs only the promised recovery of the differing probe tuples, not a claim that every possible restricted native stock has all such pins.

### 6.4 An actual separating continuation

Let \(C_0\) be the source of §4 restricted by the supplied pin \(a=0\), and \(C_1\) its restriction by \(a=1\). Both expose exactly \(d+e+f=0\), with exactly one private assignment per boundary assignment. Thus even external feasibility **and exact counts** do not distinguish them.

A continuation that requests the old named value \(a\) returns zero from \(C_0\) and one from \(C_1\). Equivalently, agreement of that preserved value with a zero pin is feasible only for \(C_0\). A feasibility or count-only export must refuse that later private query. A probe-preserving export permits it using its decoder.

The attainable clarification is precise: decide whether later authors may name \(a,b,c\), and whether they count the original assignments. If yes, publish the corresponding fields; if no, the smaller exports are correct for the restricted use. No unresolved choice remains within any of these three specified promises.

## 7. Independent authors actually built and reused a new construction

### 7.1 Protocol

The frozen PUBLIC-PARITY-KIT.md supplied only the public binary parity-cell rule, explicit identity agreement, projection/promotion, count and probe policies, and the exchange format. It did not supply the six-coordinate source table or the inventor's chosen assembly.

Author A ran in a new agent context and chose a construction from those conventions. Author B ran in another new context, receiving only the public kit and A's exported part. B did not receive A's private equations. The files, independent checking scripts and integration check are in the evidence bundle. This tests formal independent use and readback, not human usability.

### 7.2 A's five-cell assembly

Use public observations \(N,E,S,W,D\), and private observations \(u,v,w,z\). A chose the five triangles

\[
\begin{aligned}
N+u+v&=0,& E+v+w&=0,\\
S+w+z&=0,& W+z+u&=0,\\
D+u+w&=0.
\end{aligned}
\tag{12}
\]

These are A's choices, not a task specifying the desired answer. The source files retain A's descriptive observation names.

Eliminating the four private observations gives

\[
N+E+D=0,\qquad S+W+D=0.
\tag{13}
\]

There are eight public assignments. Given one, choose \(u=t\); then

\[
v=N+t,\quad w=D+t,\quad z=S+D+t.
\]

The other equations follow from (13). Thus there are two lifts per public assignment and 16 native assignments in total.

A exported **one five-contact part**, displaying the two equations (13) and the multiplicity exponent one. A's private identities and equations were absent from the file handed to B. A compound part need not be a single circuit equation or retain the arity of a primitive.

### 7.3 B's new continuation

B used A's export as one part and added three triangles:

\[
N+S+x=0,\qquad E+W+y=0,\qquad x+y+r=0.
\tag{14}
\]

B then exposed only \(x,y,r\). Equations (13) imply \(N+E=S+W\), so (14) gives

\[
x=y,\qquad r=0.
\tag{15}
\]

The actual public native results are precisely \(000\) and \(110\).

For either allowed output choose \(N,E\) freely. Then
\(S=N+x,\ W=E+x,\ D=N+E\), so four assignments to A's public contacts lift that output. Each has A's two private assignments. Thus each output has exactly eight original native assignments. The promoted exponent is \(2+1=3\), as in (11).

B obtained this result from the exported equations and multiplicity, without reopening A. The final integration audit additionally expanded A's four private names into a fresh namespace, enumerated all \(2^{12}=4096\) complete assignments, and found exactly 16 satisfying assignments: eight for each output in (15). This independently checks the claimed reuse against the original native state records.

## 8. Native changes that require different units or interfaces

### 8.1 Changing a native law

Replace the original source by its actual restriction \(a=0\). This is a change to the allowed native assignments, not a relabeling.

The new support-minimal equations have supports

\[
a,\quad bd,\quad cf,\quad bce,\quad bef,\quad cde,\quad def.
\]

There are 16 circuit bases. Four have minimum incidence count eight: the unary zero part on \(a\), the equality parts on \(b,d\) and \(c,f\), and one of the four triangular parts. The new part types therefore include one-contact and two-contact rules.

The external relation on \(d,e,f\) is still (7), but now
\(a=0,\ b=d,\ c=f\). Each boundary assignment has one lift. The old phase handle is unnecessary; all old coordinate probes have boundary decoders. The count changes from two to one. A procedure that inspected only the old outer triangle would miss both the new local units and the changed promotion guarantee.

### 8.2 Changing a real native resource

Take a separate raw native relation

\[
Q_4=\{(x_1,x_2,x_3,x_4):x_1+x_2+x_3+x_4=0\}
\]

over \(\mathbb F_2\), with the same native constructors but no fixed-value resource. Every proper projection is full. Projection discovery therefore returns a four-contact parity cell.

One can algebraically write

\[
Q_4(x_1,x_2,x_3,x_4)
\iff
\exists z\,[P_3(x_1,x_2,z)\land P_3(z,x_3,x_4)],
\tag{16}
\]

where \(P_3\) is ternary parity. Nevertheless this does **not** authorize \(P_3\) as an independent public primitive of the unpinned native subject.

**Native obstruction.** \(Q_4\) admits both the all-zero and all-one assignments. Independent products, identifications, agreement and hiding preserve both assignments on their remaining public coordinates. Consequently every generated relation is linear and admits the all-one assignment. \(P_3\) excludes \(111\), so it is outside that native range.

The exact range is all linear relations admitting the all-one assignment, equivalently all homogeneous equation systems whose rows have even support. For coverage, a two-variable equality is \(Q_4(x,y,z,z)\) with \(z\) hidden. An even equation of arity \(k\geq4\) can be split using \(Q_4(x_1,x_2,x_3,u)\) and the even equation on \(u,x_4,\ldots,x_k\), reducing the arity by two. Conjunction realizes every such system. A free scalar is already a projection of \(Q_4\).

Now supply the additional native zero pin. Then

\[
P_3(x,y,z)=Q_4(x,y,z,0)
\]

is natively constructible, and the three-contact kit has exactly the full homogeneous linear range. The two languages differ in what authors can construct: the authoring goal “make a three-contact even-parity relation” succeeds only after the extra resource. The actual native continuation fixes the fourth contact of \(Q_4\) to zero and hides it. Supplying that zero pin is an attainable change to the brief, with a precise native consequence. In (16), the helper \(z=x_1+x_2\) is uniquely determined, so this particular split also preserves counts.

### 8.3 Different decompositions can attach different meanings to a helper

A second two-triangle decomposition uses \(z'=x_1+x_3\), pairing \(x_1,x_3\) rather than \(x_1,x_2\). Both give exactly \(Q_4\) on the original four names. For the native assignment \(0011\), however, \(z=0\) and \(z'=1\). A later query of “the intermediate value” is ambiguous unless its actual native form is specified.

Both helpers have probe rank zero relative to the four exposed values. Keeping only that rank or only the exterior relation would therefore fail. The completed alternatives are:

- Hide the helper and prohibit later reference to it.
- Expose a named decoder \(z=x_1+x_2\).
- Expose a named decoder \(z'=x_1+x_3\).

If both uses are required, the public conversion is \(z'=z+x_2+x_3\). No extra phase value is needed; the distinction is in the native denotation of the requested probe.

## 9. A previously unworked source, with the method fixed first

### 9.1 What was withheld

DISCOVERY.md was fixed before the held-out source was generated. It states the native applicability conditions, affine recognition, circuit enumeration, basis comparison, contact-rule construction and projection/kernel method. It does not provide a target table, a selected factorization, a boundary or a separating continuation.

A separate source-generator context received neither this procedure nor the earlier source. It chose a 27-row affine relation over \(\mathbb F_3\) on six names: copper, willow, harbor, quartz, meadow and orbit. Its private generation equations were stored separately.

The first coordinating designer context noticed that an agent inventory exposed information about a prior example. That context did not serve as the blind designer. It delegated to a fresh context with only the frozen method and the raw held-out table, and no prior-agent listing. The fresh designer received no mathematical feedback before recording its derivation and its chosen handoff. The coordinating process and the main engine independently checked the result afterward. The generator file was inspected only after the design and checks were committed.

The reproducible input identifiers are:

| File | SHA-256 |
|---|---|
| DISCOVERY.md | aecf6c71f5ea53f6cbf8d084b580c8a99f2d03997161fa4af2dc784964acae05 |
| PUBLIC-PARITY-KIT.md | d14dbaf2fafaf24b14254da0aef12a0ba1ee5394e58baeb32ec87fe17d45cd60 |
| holdout-source.json | 4a6c1650313f1ddca8f68321b8b4c9a9e199542d75ac8bdf986233837a2f4c2e |

The hashes identify the exact recorded inputs. The separation of contexts is an execution protocol, not a cryptographic proof of human independence or evidence of human learnability.

### 9.2 What the independent designer recovered

Abbreviate the six names by \(c,w,h,q,m,o\), in that order. The source has affine dimension three. Its annihilator has 13 nonzero rays and seven support-minimal equations:

| Circuit | Equation modulo three | Arity |
|---|---|---:|
| \(C_1\) | \(c+w+2q=2\) | 3 |
| \(C_2\) | \(c+2h+2o=2\) | 3 |
| \(C_3\) | \(w+h+2m=0\) | 3 |
| \(C_4\) | \(q+2m+2o=0\) | 3 |
| \(C_5\) | \(c+w+2m+2o=2\) | 4 |
| \(C_6\) | \(c+2h+2q+m=2\) | 4 |
| \(C_7\) | \(w+h+2q+o=0\) | 4 |

There are 29 circuit bases, with incidence histogram

\[
9:4,\qquad 10:12,\qquad 11:12,\qquad 12:1.
\]

The final entry differs from the binary example: the three four-contact rows are independent over this field. All four triples chosen from \(C_1,C_2,C_3,C_4\) are minimum-incidence bases.

The designer chose three-contact weighted cells, values \(0,1,2\), printed coefficients and affine constants, explicit agreement identities, and no input/output orientation. A binary filled/unfilled parity picture would not express these local rules. The source therefore changed the actual marking alphabet and rule types, as well as the factorization count.

Under the declared concrete-rule count—equivalence by contact permutation and uniform nonzero scaling—the minimum bases \(123,124,134,234\) use respectively \(3,3,2,2\) rule types. If incidence count is the primary objective and that dictionary count breaks ties, \(134\) and \(234\) are the selected alternatives. If all weighted-sum equations are one parameterized public rule, the four remain tied. Neither convention licenses an empirical claim about which is easier to learn. Every listed alternative has its complete equations and can construct the same native closure.

No scalar pins were supplied. Identification derives them: use all three contacts of \(C_3\) for one value to obtain \(t=0\), of \(C_2\) to obtain \(2t=2\), and of \(C_1\) to obtain \(t=2\). Thus all three pins are native. \(C_3\) supplies addition \(m=w+h\), so the exact closure is all affine relations over \(\mathbb F_3\), including contradiction.

### 9.3 The independently chosen separating handoff

The designer chose to expose \(q,m,o\), hide \(c,w,h\), count lifts and preserve later access to copper. This choice was made from the fresh native source before external feedback, not supplied as the diagnostic.

The boundary law is

\[
q+2m+2o=0.
\tag{17}
\]

For the source basis \(C_1,C_2,C_3\), equation (17) is \(2C_1+C_2+C_3\). Its hidden kernel is generated by

\[
(1,2,1,0,0,0).
\]

There are nine boundary assignments and three lifts of each. The copper query has rank one on that kernel. Its minimal phase handle \(t=c\) gives the exact readback

\[
c=t,\qquad
w=q+2t+2,\qquad
h=t+2o+1,
\tag{18}
\]

with \(q,m,o\) unchanged. The independent program checked all \(9\cdot3=27\) readbacks against the raw source rows. The residual multiplicity is one.

For example, at \(q=m=o=0\), changing \(t\) from zero to one changes \((c,w,h)\) from \((0,2,1)\) to \((1,1,2)\). The boundary and count agree; a copper query separates the states. Thus the relevant hidden distinction was found from the new source rather than copied from the duration example.

### 9.4 Innocuous presentation changes and the common step

The implementation checks both reordering the native table rows and permuting/renaming the observation columns. Row order changes no span. A coordinate permutation carries annihilator supports and projected identities by the same permutation; the circuit factors, basis costs and readback commute with that transport. A chosen row-reduced basis or printed order can change, while the set of native alternatives does not.

The common mathematical step in factor discovery, promotion and transfer is computing **which linear restrictions survive a specified map**. At source discovery, annihilation of the direction space yields the equations and minimal supports. At a boundary, hidden coefficients must cancel, while the kernel records the distinctions that disappear. Under relabeling these spaces are transported bijectively. Under a genuine native restriction or added resource they change. This is why the same procedure accepts a presentation change but changes its units or interface after a native change.

## 10. The duration diagnostic, with complete alternative languages

Let the native histories be finite words over durations two and three, composed by concatenation.

For a duration-only promise, map a word to its total \(D\). The exact range is
\(\{0,2,3,4,\ldots\}\): zero is the empty history, every even duration at least two uses twos, and every odd duration at least three is three plus an even duration. A drawable part is one interval of its labeled length. Joining endpoints adds lengths. Any completed interval can become one part, and histories with the same \(D\) are interchangeable in all such continuations.

For a boundary-sensitive promise, export the pair \((D,S)\), where \(S\) is the set of cumulative event boundaries, including zero and the final boundary. Draw one interval with a tick at each member of \(S\). Its exact native range consists of these marked intervals whose successive tick differences are two or three. The inverse reads those differences as the native history.

Composition is

\[
(D,S)\star(E,T)=\bigl(D+E,\ S\cup\{D+t:t\in T\}\bigr).
\tag{19}
\]

A completed marked interval is one reusable part; its original events need not remain separate pieces.

The histories \(222\) and \(33\) give respectively

\[
(6,\{0,2,4,6\}),\qquad (6,\{0,3,6\}).
\]

The continuation asking whether there is a boundary at three succeeds only for the second. If the promise includes arbitrary boundary queries at positions relative to the part's start, equality of \(S\) is necessary: any point in the symmetric difference gives a separating query. Equation (19) proves sufficiency under concatenation and translation.

If only one specified test is ever allowed, a smaller interface may retain its answer, together with whatever translated tests that restricted context can induce. These translations must be checked for the actual native durations. For example, both duration-six histories have a boundary at six, but prefixing a duration-three event and then querying the composite boundary at six distinguishes them: it asks about their original boundary at three. Retaining only the original bit for six would fail. This argument does not assert that every fixed test requires every tick; the full marked-interval language is the completed answer when arbitrary boundary positions are observable.

The clarification that selects a language is whether original boundaries may be queried. The duration-only language and the marked-interval language are both sound, complete for their independently described ranges, and closed under promotion. The second requires more exposed evidence because it makes a stronger promise.

## 11. Costs, baseline comparisons and what is not established

### 11.1 What authors carry and what they can reuse

| Design | What a new author needs | What is checked or recovered |
|---|---|---|
| One stamp for each completed native relation | A dictionary entry and its exact semantics for each permitted result | A bare stamp must be resolved through its dictionary or native evaluator before new agreements and permitted old probes can be checked. A stamp supplied with the compact affine interface becomes a directly reusable macro of this language. |
| One unit for each input token or table row | The source presentation, including its arbitrary grouping | A table row is one alternative whole assignment; conjoining separate row-parts does not reconstruct their union. If the input is equations, keeping each input equation works but fixes a presentation-dependent decomposition. |
| Entire future-behavior tables | A distinction for every allowed context and observation | Exact in principle, but the context family is unbounded. Even the finite boundary table has \(p^{|B|}\) possible rows before its affine structure is used. |
| Discovered affine cells and promoted interfaces | Small weighted-sum rules, explicit identities, boundary equations, promised decoder names and optional multiplicity exponent | Local marked-state checks cost the incidences inspected. Promotion uses linear elimination. Later authors use the exported equations and decoders without reconstructing the source table or the original private arrangement. |

For the primary source, the raw eight-row table has 48 scalar entries. The selected basis has nine nonzero scalar incidences, with three zero right-hand values. These are structural counts excluding argument indices, name encodings, layout and codebook bytes; they are neither a complete encoded-size comparison nor a human time measurement. A's later exported part uses two equations on five contacts plus one exponent, instead of the nine-coordinate assembly. B needs neither A's four private names nor A's five original cells.

There is a real cost to a larger boundary. A canonical affine relation on \(b\) scalar identities may require quadratically many field coefficients. This cannot be eliminated uniformly by clever labels. For \(b=2m\), the graphs

\[
\{(x,Ax):x\in\mathbb F_p^m\},
\qquad A\in\mathbb F_p^{m\times m},
\]

are \(p^{m^2}\) distinct public relations on fixed named coordinates. A uniquely decodable interface capable of all of them requires at least \(m^2\) base-\(p\) digits in the worst case, apart from fixed encoding overhead. A finite repertoire with external dictionary lookup moves that cost into the dictionary. Likewise, (9) gives the exact additional information required for promised probes.

The engine's relation operations are direct linear algebra. Its certificate and demonstration exports additionally enumerate all native assignments so their readback can be independently checked. Those exported tables can be exponential; they are audit data, not the interface that a subsequent author must read.

### 11.2 Discovery cost is charged

The exact reference search enumerates at most
\((p^r-1)/(p-1)\) nonzero annihilator rays when \(r=\dim W\), then subsets of the circuit set of size \(r\). Its explicit rule-symmetry search can inspect every permutation of a factor's contacts. The general relation fallback enumerates coordinate scopes, native assignments and minimal covers. These are finite, potentially exponential or factorial searches.

This is a complete small-instance construction, not a polynomial-time method for globally optimal notation. The proved optimum concerns (5) among independent equation bases. It does not rank every latent refinement, every possible macro inventory or every physical layout. Those broader optima were not assumed in the native brief.

The reusable-part method still handles a supplied or discovered completed assembly of any finite size: choose its actual cut, perform elimination, compute probe rank and publish the complete resulting part. It does not require an irreducible factorization to be unique, or even to produce a useful proper factor. The generic finite method can report only the full relation when proper projection factors are unavailable; the \(Q_4\) case shows how a separately justified native resource can enable a different decomposition.

### 11.3 Comparison with prepared mathematical notations

Affine equation systems already provide the same exact denotation and elimination procedure. Graphical presentations of linear relations are established, for example in [Bonchi, Sobociński and Zanasi, *Interacting Hopf Algebras*](https://arxiv.org/abs/1403.7048) and [Baez and Erbele, *Categories in Control*](https://arxiv.org/abs/1405.6881). This answer does not claim to invent linear-relation diagrams or to outperform a prepared equation editor.

The added result for this request is the explicit route from a native relation table and actual constructors to alternative certified part types, a derived public contact convention, a closed promotion operation, and minimum information for the stated continuation promise. The independent source/author exercises test that route.

The linked project engines address adjacent steps: [public_notations](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/ed06eeb/tools/engines/public_notations/README.md) searches public codes within supplied physical pages/actions, while [replacement_diagrams](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/ed06eeb/tools/engines/replacement_diagrams/README.md) searches replacements and refinements with supplied structural constraints. The present construction makes the native factor equations, their arities, their boundary relations and their exposed phases computed outputs. It does not count a previously supplied graphical grammar as a discovery.

## 12. Executable evidence and closure of the request

### 12.1 Reproduction

The evidence directory is self-contained. All mathematical checking programs use only the Python standard library. Run from that directory:

~~~sh
python3 q189_discovery.py selftest
python3 projection_search.py selftest
python3 author-a-check.py
python3 author-b-check.py
python3 holdout_designer_check.py
python3 integration_check.py
python3 diagnostics_check.py
~~~

To construct the examples and recover a kit directly from its raw native table:

~~~sh
python3 q189_discovery.py demo --out-dir demo
python3 q189_discovery.py discover holdout-source.json --out-dir recovered-holdout
python3 q189_discovery.py assemble demo/six-observation-source/public-kit.json demo/six-observation-source/minimum-assembly.json --out-dir recovered-assembly
~~~

The recorded self-test covers all 593 affine relations over \(\mathbb F_2\) through four coordinates and \(\mathbb F_3\) through three coordinates, including empty relations and zero-coordinate cases. It checks 6,986 projection/fiber cases, 6,986 probe interfaces and 1,367 discovered circuit projections, plus the named basis, alias, resource, presentation-change, native-change and macro-probe-reuse controls. These finite checks audit the implementation; the proofs in §§2, 5 and 6 establish the unbounded claims.

The independent author integration checks the original native states, not merely agreement between two exports. The held-out checker uses its own direct finite arithmetic and records every circuit projection, basis reconstruction and phase readback. The diagnostic checker verifies the duration distinction, the equal-boundary/equal-count probe separation, the different latent-helper meanings, and the sealed source generator after unsealing.

### 12.2 Every requested obligation has a concrete result

| Obligation | Resolution |
|---|---|
| Find parts without a supplied library or decomposition | Finite projection-cover search; affine circuit discovery and exhaustive competing circuit bases |
| Derive spatial meaning | Computed arities and coefficients give weighted contact cells; declared reference identity gives agreement; binary parity admits sewn triangles |
| Allow completed assemblies to become parts | Exact projection, re-factorization if useful, and complete reusable macro exports |
| Decide what may disappear | Boundary relation, optional multiplicity, minimal probe handles and retained named decoders |
| Demonstrate a consequential hidden distinction | The binary source's invisible phase; the independent ternary source's copper phase; the latent-helper decoder separation |
| Independent authoring and native readback | A's chosen five-cell system; B's continuation; exact outputs \(000,110\), each with eight original assignments |
| Soundness, native coverage and substitution | Native projection certificates, reconstruction in both directions, and the three substitution theorems |
| Transfer with method fixed first | Fresh 27-row source, independent design, 29 bases and a minimal one-value phase |
| Presentation and native changes | Row/column transport, the \(a=0\) restriction, and the added zero resource for \(Q_4\) |
| Resolve underdetermined promises | Fully specified feasibility, count and probe languages; explicit separating continuations and obtainable extra information/resources |
| Compare required baselines | Charged dictionary, incidence, boundary, discovery and lookup costs; no unsupported human-performance advantage |

The remaining bounds are the declared mathematical domain and the absence of a human usability experiment, not missing steps in the construction. The response supplies a complete method, public languages, actual independent uses, proofs, code and finite evidence for the stated native class. It makes no universal optimal-language claim outside that class.
