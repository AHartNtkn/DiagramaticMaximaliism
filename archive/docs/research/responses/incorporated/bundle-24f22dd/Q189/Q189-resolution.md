# Q189 · Deriving a graphical construction language from a native subject

## Resolution

The request has a constructive answer under explicit native hypotheses, and an obstruction to an unrestricted answer. The construction below derives a language for every finite distributive lattice, together with a specified operation of agreement between Boolean observations. It discovers the mathematical pieces before choosing their graphic marks. It derives the information needed at an unfinished boundary, proves completeness and substitution, and supplies two authoring conventions with different physical promises.

The resulting language is a prerequisite diagram. This is an established kind of notation, not a claim to have invented Hasse diagrams. The contribution to this question is the complete derivation and the accounting of choices: why these vertices, why these relations, why this boundary information, which joins are lawful, which equalities the drawing realizes, and which authoring promises cannot coexist. A prepared prerequisite notation with the same conventions and caches matches the construction's benefits.

Three distinctions are essential throughout:

1. **Legal joining is not equality of the joined mathematical systems.** An interface sufficient to decide a join need not preserve hidden state counts.
2. **Every system having a drawing is weaker than arbitrary existing drawings being physically joinable.** An upward layout can enforce acyclicity but may need to be rearranged at a join.
3. **The native mathematics can force semantic distinctions without selecting a unique glyph or layout policy.** Those residual choices must be declared, not attributed to a theorem.

The accompanying complete program constructs diagrams from native feasible-state families, draws new diagrams, checks composition, and exercises the stated finite controls. The unbounded results rest on the proofs here.

## 1. Method, stated before the fresh brief

### 1.1 Input and scope

A native brief specifies a class of mathematical systems, their intended equality, their actual operations, and their intended observations. Definedness of an operation counts as an observation. If identities or proof witnesses matter, they belong to this specification. Available physical resources are stated separately: for example, a finite drawing surface with distinguishable labelled marks, curves, erasure and relocation. This does not yet select vertices, edges, regions, ports, or their meanings.

The method is a sequence of mathematical tasks, not an algorithm that solves arbitrary specifications:

1. **Derive decompositions in the native subject.** Look for independently characterized indecomposables, separating observations, factorization theorems, or finite local relations from which the native operations recover every intended system. A decomposition is useful only with a proof of reconstruction and a range theorem. Do not choose a picture and call its image the range.
2. **Derive legal cuts from those decompositions.** Identify exactly which native identities or observations two factors agree on. A cut is justified by a native factorization or assembly equation. It need not be a geometric perimeter.
3. **Derive the information crossing each cut.** Quantify over the admitted native contexts. Separate the data needed for legality, observable behavior, full equality, and witnesses. Prove which data can be forgotten and give a context distinguishing each proposed omission.
4. **Choose a physical realization.** Assign marks and manipulations to the derived factors and agreements. Prove both readback and closure under assembly, including assembly of independently prepared, nonpreferred drawings. Test whether placement itself enforces a law, or whether a guard or certificate remains necessary.
5. **Charge and compare.** Account for discovering the decomposition, learning the conventions, authoring, exporting summaries, composing, and testing equality. Compare with a prepared notation using the same physical operations and the same semantic preprocessing.

These stages are dependencies, not interchangeable descriptions. A contextual quotient in stage 3 cannot discover the decompositions required by stage 1. A drawing codec in stage 4 cannot establish a native range theorem. The relation between native operations and recognizable congruences is established algebraic language theory; it does not select the operations or medium for a designer. [Courcelle, “Basic notions of universal algebra for language theory and graph grammars.”](https://www.labri.fr/perso/courcell/BasicNotions.html)

### 1.2 The exact interface theorem

Once a cut family has been derived, let \(\mathcal C_B\) be its admitted contexts at a named boundary \(B\). For a fragment \(p\), define

\[
p\sim_B q\quad\Longleftrightarrow\quad
\forall C\in\mathcal C_B,
\quad \operatorname{Obs}(C[p])=\operatorname{Obs}(C[q]).
\]

Use a distinguished result for an undefined join. If a witness is promised, `Obs` records the specified witness identity or equivalence, not merely its existence.

Assume the contexts are closed under the admitted composition. Then \(\sim_B\) is a congruence: if a larger context distinguished two substitutions, composing it with the smaller surrounding construction would already distinguish the two fragments. Consequently substitution of equivalent fragments preserves every observation in the promise.

For any exact public summary \(s\),

\[
s(p)=s(q)\;\Longrightarrow\;p\sim_B q.
\]

Otherwise a separating context would require different results from the same exposed summary. Conversely, a name for each equivalence class is mathematically sufficient. This converse alone gives neither an effective encoder, a finite description, useful parts, nor an authoring language. Those require the other stages.

This theorem applies to boundaries of any form. A boundary can be a set of identities, a partial relation, a geometric cut, or another native unfinished state. No wire alphabet is assumed.

### 1.3 Native applicability conditions for the constructive result

The synthesis proved below applies when:

- the intended state systems are finite bounded distributive lattices;
- their Boolean observations are bounded lattice homomorphisms to \(\mathbf 2=\{0<1\}\);
- the native authoring operation is product followed by agreement of selected Boolean observations;
- finite systems can be supplied by their native operation tables, rather than access being restricted to an unspecified stock of systems;
- the promised identity policy says whether two previously distinct observations may become equal after agreement;
- available resources provide an ordinary drawing surface with distinguishable marks, labels, curves, explicit crossing conventions and arbitrary finite size, and either relocation or explicit semantic guards.

All conditions refer to native mathematics, identities, and physical capabilities. None specifies a graph, a boundary type, or a graphic dictionary. The algebraic conditions and proposed finite agreement instances are checkable from finite operation tables; identity and physical policies are declared. The proof will derive a generating pair of native factors, an exact geometric grammar, and its independently characterized range.

For a different subject, stages 1–5 remain a method, but these hypotheses do not establish success. The unrestricted inference claim is false for the reasons in §2. No claim of an effective universal notation inventor or a universally optimal medium is made.

## 2. What an exact specification cannot supply by itself

### 2.1 Effective obstruction, even with a composing operation

Let \(A\) be the set of program indices that do not halt on their own index. Take as native systems all finite words over \(A\), with ordinary concatenation and the empty word. This is an exact compositional specification.

Suppose it had an effectively enumerable, sound and complete set of finite licensed drawings, with a total computable interpretation as finite words. Enumerate the drawings, interpret them, and retain interpretations of length one. This enumerates exactly \(A\).

But the halting indices are enumerable by simulation. If both they and \(A\) were enumerable, dovetailing the two enumerations would decide halting on a given index. Such a decider is impossible: the program that loops when the decider predicts it halts and halts when the decider predicts it loops contradicts the prediction on its own index.

Thus an arbitrary exact native specification need not admit an effective complete authoring language at all. A complete-object stamp does not remove this obstruction; checking or generating the lawful stamps inherits it. The obstruction does not apply to the finite, decidable systems used below. The undecidability background is [Turing, *On Computable Numbers, with an Application to the Entscheidungsproblem*](https://theory.stanford.edu/~trevisan/cs172-07/turing36.pdf); the reduction to this authoring problem is the argument just given.

### 2.2 Native “atoms” need not exist

For the compositional subject \((\mathbb Q_{\ge 0},+)\), every positive rational splits into two positive rationals. There are no positive additive indecomposables. Nor can finitely many rational constants generate all nonnegative rationals by addition: their denominators divide one fixed least common multiple, whereas the subject has denominators with arbitrarily large prime factors.

A parameterized ruler language remains possible. This example rules out deriving every language by extracting finitely many native additive atoms; it does not rule out languages for the rationals.

### 2.3 Semantic data do not select a unique physical convention

If two available marks have exactly the same physical capabilities, swapping them changes a codebook without changing any native fact or capability. An interpretation can choose either codebook. A rule required to respect that resource symmetry cannot select one of two swapped codebooks uniquely.

More consequential ambiguity concerns the authoring contract. The same native systems can support either immutable drawings with checked joins or rearrangeable upward drawings. Section 7 gives an explicit pair of independently drawn fragments for which those promises differ. Section 12 likewise constructs the distinct-test and synchronized-test languages. These are attainable clarifications with completed alternatives, not unanswered questions to the user.

## 3. Fresh brief: finite systems of compatible states

Here is the new brief to which the method is applied. It is chosen independently of the four-ended loop control.

**Native specification.** A finite system \(L\) has a least state \(0\), a greatest state \(1\), and operations \(\wedge,\vee\). These obey the bounded distributive lattice laws. Within a system, state equality is literal equality. Between systems, the intended equality is lattice isomorphism preserving the named Boolean observations. Arbitrary source-table names for every state are not themselves invariant identities. A Boolean observation is a function \(h:L\to\mathbf2\) preserving \(0,1,\wedge,\vee\).

Authors want to construct new finite systems. They can form independent products. They can also require selected Boolean observations of different systems to agree. For selected pairs \((h_i,k_i)\), the native composite is

\[
L\Join M=\{(x,y)\in L\times M:\forall i,\ h_i(x)=k_i(y)\}.
\]

The selected pairs form an injective matching between subsets of the two systems' distinct observations. Coordinatewise meet and join preserve the displayed equations, so this is a bounded distributive sublattice. Its all-zero and all-one states exist. Selected equalities identify named observations. Other named observations must remain distinct in the primary edition of the language. If they cease to be distinct as functions on the composite, that join is refused. Section 12 removes this last requirement and derives the different grammar.

At this stage there are no circles, arrows, wire types, spatial cuts or graphic primitives. Even the set of Boolean observations is determined by \(L\), rather than supplied as a graphic signature.

## 4. Deriving the mathematical pieces

### 4.1 Join-irreducible states determine every state

Define

\[
J(L)=\{j\ne0:\ j=a\vee b\Rightarrow(j=a\text{ or }j=b)\}.
\]

Every state is a join of members of \(J(L)\) below it. Proof: use induction in the finite order. The assertion is true at \(0\). A nonzero state is either join-irreducible or is a join of two strictly smaller states, to which the induction applies.

A join-irreducible is join-prime in a distributive lattice. If \(j\le a\vee b\), then

\[
j=j\wedge(a\vee b)=(j\wedge a)\vee(j\wedge b),
\]

so \(j\le a\) or \(j\le b\). Define

\[
\eta_L(x)=\{j\in J(L):j\le x\}.
\]

This is a downward-closed subset of \(J(L)\). It preserves meet as intersection and join as union. It is injective by the preceding join decomposition. For any downward-closed \(D\subseteq J(L)\), put \(x=\bigvee D\). Join-primality implies that every \(j\le x\) lies below a member of \(D\), hence belongs to \(D\). Thus \(\eta_L(x)=D\).

Consequently

\[
L\cong \operatorname{Idl}(J(L)),
\]

where `Idl` means **all downward-closed subsets, including the empty subset**, not only nonempty directed ideals. This is the finite distributive-lattice theorem of Birkhoff. A primary machine-checked formalization is [Matthew Doty, *Birkhoff’s Representation Theorem for Finite Distributive Lattices*](https://isa-afp.org/entries/Birkhoff_Finite_Distributive_Lattices.html). The elementary proof above supplies the reconstruction needed here.

### 4.2 The Boolean observations are discovered, not guessed

Each \(j\in J(L)\) gives the Boolean observation

\[
\chi_j(x)=1\quad\Longleftrightarrow\quad j\le x.
\]

Conversely, for any bounded lattice homomorphism \(h:L\to\mathbf2\), let \(j\) be the meet of the states where \(h=1\). This set is nonempty, is closed under meet, and excludes \(0\). Therefore \(h(j)=1\), and monotonicity gives

\[
h(x)=1\quad\Longleftrightarrow\quad j\le x.
\]

Preservation of join makes \(j\) join-prime, hence join-irreducible. So every Boolean observation is exactly one \(\chi_j\).

There is a precise minimality statement. Let \(j_*\) be the join of all states strictly below a fixed \(j\in J(L)\). Then \(j_*<j\). Every Boolean observation except \(\chi_j\) has the same value at \(j_*\) and \(j\): if \(i<j\), then \(i\le j_*\); if \(i\not\le j\), both values are zero. Therefore any collection of Boolean lattice observations that distinguishes every pair of states must include every \(\chi_j\).

This forces one independently readable Boolean position per member of \(J(L)\) **under the promise that state readback uses such observations**. It is not a lower bound for arbitrary numerical encodings or for every possible visual medium.

### 4.3 The relation between pieces is also determined

For derived observations \(a,b\), define

\[
a\le b\quad\Longleftrightarrow\quad
\forall x\in L,\ \chi_b(x)=1\Rightarrow\chi_a(x)=1.
\]

Thus “\(a\) is a prerequisite for \(b\)” is a native universal implication. The only relation needed to reconstruct the system is this order. Its cover relations suffice because a finite order is the transitive closure of its covers.

Two native factors generate all such systems:

- \(\mathbf2\) supplies one Boolean observation with two possible values.
- The three-state chain supplies two observations whose possible value pairs are \((0,0),(1,0),(1,1)\). It therefore supplies one prerequisite relation \(a\le b\).

Start with one \(\mathbf2\) per derived observation. For each cover \(a<b\), agree those two observations with the observations of a three-state chain. A composite state is exactly an assignment satisfying every prerequisite. This recovers \(\operatorname{Idl}(J(L))\), hence \(L\).

No native factor has been assigned fixed incoming or outgoing ports. An observation can agree with arbitrarily many factors. Repeating a prerequisite does not change the admissible states. These native facts will determine unrestricted incidence and idempotent relation marks in the drawing.

### 4.4 An equivalent input format independent of lattice tables

The same compiler can start with a finite set \(E\) of named yes/no observations and a family \(F\subseteq\mathcal P(E)\) of allowed assignments. The exact native conditions are:

\[
\varnothing,E\in F;\qquad X,Y\in F\Rightarrow X\cap Y,X\cup Y\in F;
\]

and, for distinct \(a,b\in E\), some \(X\in F\) assigns them different truth values. The last condition says that their native observation functions are distinct.

Derive

\[
a\le_F b\quad\Longleftrightarrow\quad
\forall X\in F,\ b\in X\Rightarrow a\in X.
\]

This is a preorder; distinction of observation functions makes it antisymmetric. For each \(b\), the intersection \(D_b\) of all assignments containing \(b\) belongs to \(F\). It equals \(\{a:a\le_F b\}\). Every ideal \(U\) is \(\bigcup_{b\in U}D_b\), which belongs to \(F\). Conversely every member of \(F\) is an ideal. Therefore

\[
F=\operatorname{Idl}(E,\le_F).
\]

This gives an exact native membership test and extraction algorithm. The target range is specified by closure and separation before any renderer is run.

## 5. The graphical language derived from these facts

### 5.1 Public conventions

Draw one labelled vertex for each distinct Boolean observation. A directed stroke \(a\to b\) means that truth of \(b\) requires truth of \(a\). A crossing away from a vertex does not identify observations. Stroke shape, length, and multiplicity have no semantic effect. Labels express identity; equal positions do not.

A state is a selection of vertices such that selecting a vertex also selects every vertex from which a directed path reaches it. The selection can be shown by filling its vertices. Reading the selected labels recovers the native assignment. All permitted selections, ordered by inclusion, recover the native lattice. Meet is intersection of selections; join is union.

A whole diagram denotes that state system. It does not denote one chosen state unless a selection is marked.

In particular, the vertex indexed by \(j\) denotes the observation \(\chi_j\), not the native state \(j\). That native state selects the entire principal ideal below \(j\). For a supplied lattice table the compiler returns \(\eta_L\), so each selected ideal can also be translated back to the original state. Preserving arbitrary original state names across later edits would require retaining that table or another explicit inverse map and charging its size.

The primary grammar permits finite acyclic directed graphs. The empty graph denotes the one-state lattice. A new isolated vertex is a fresh free Boolean choice. A new arrow adds a prerequisite. Join two diagrams by explicitly identifying selected equally named observations, after making all other identities distinct. The legality guard is derived in §8.

### 5.2 Why these graphic decisions follow, and which do not

| Decision | Native reason or explicit convention |
|---|---|
| One vertex per observation | The discovered \(\chi_j\) separate states; omitting any one loses a state distinction under Boolean readback. |
| Directed relation | The implication \(b\Rightarrow a\) is asymmetric. A directionless link loses which of \(\{a\},\{b\}\) is allowed. |
| Arbitrary finite numbers of incident strokes | A single Boolean observation can participate in any number of native agreements. There is no conservation or wire-usage law. |
| Paths imply prerequisites | Native implication is transitive. |
| Duplicate strokes have no effect | Repeating an identical restriction does not change its solution family. |
| Crossing is not joining | Native orders are not restricted to planar incidence. For example, three incomparable lower observations may each precede three incomparable upper observations. The rule imposes no additional identity at a drawn crossing. |
| No obligatory enclosure tree | A single observation may have two incomparable prerequisites. An enclosure convention that gives each mark only one chain of ancestors cannot express that relation without duplication or an extra relation notation. |
| Names on an exported cut | Native agreement is agreement of specified observations, not accidental geometric proximity. |
| Circles, page orientation, fonts | Chosen conventions; the native specification does not uniquely select them. |

The crossing rule has a precise planar consequence. The six-observation order just described has cover graph \(K_{3,3}\). A simple connected bipartite plane graph with \(v\ge3\) has \(e\le2v-4\), by Euler's formula and face lengths at least four; here \(9>8\). Thus a convention demanding planar cover strokes with no crossings would exclude a native system. Allowing nonincident crossings, extra routing structure, or a different medium is consequential. The chosen language permits crossings.

The enclosure claim is likewise conditional on its stated physical semantics: in a laminar containment forest, the ancestors of a mark form a chain. It rules out that particular one-mark/ancestor-only convention, not every region-based language. A region language with unrestricted overlap is another possible realization and must pay for its overlaps and incidence information.

Within the chosen one-vertex-per-test, path-readback convention, the cover drawing also minimizes the number of prerequisite strokes. If \(a<b\) is a cover, a path from \(a\) to \(b\) cannot pass through a third vertex: that would give an intermediate native test, contradicting the cover property. Therefore every such drawing needs the direct stroke for every cover. The cover graph attains this bound. This is a conditional minimum, not an optimum over every visual language.

### 5.3 Soundness and completeness

**Soundness.** Reachability in a finite acyclic directed graph is a partial order. Its downward-closed subsets are closed under union and intersection and include the extremes. Different vertices are distinct observations: if \(a\not\le b\), the principal ideal below \(b\) selects \(b\) without \(a\); antisymmetry guarantees such a distinction in at least one direction for each pair. Thus every licensed graph denotes a lawful native system with all promised observation identities distinct.

**Completeness.** Given any native \(L\), construct \(J(L)\), retain its cover relations, and draw them. Section 4 proves readback is isomorphic to \(L\). Conversely, the join-irreducible ideals of a finite poset are precisely its principal ideals: every ideal is the union of its principal ideals, and an irreducible finite union must equal one member. Hence readback and extraction also recover the drawn order. No extra native systems enter the range.

The promised range is therefore **all finite bounded distributive lattices**, with the specified named Boolean observations and the identity-preserving partial agreement operation. It is not “whatever graphs the renderer accepts.”

## 6. Equality and evidence

For fixed event names, two drawings denote the same complete native system exactly when their reflexive transitive closures agree. Necessity follows by recovering each implication from the set of allowed assignments. Sufficiency follows because the allowed assignments are exactly the ideals of that closure.

The finite labelled cover graph is a unique normal form for that equality. There is also a complete visible move system:

1. Move marks and strokes without changing directed incidence or labels.
2. Add or remove a duplicate stroke.
3. In the presence of \(a\to b\) and \(b\to c\), add or remove \(a\to c\).

Every move preserves reachability. Repeated application of the third move inserts every transitive edge, so every presentation reaches its strict transitive closure; the diagonal is implicit. Presentations with equal closure are therefore connected by these moves. This proves completeness of the moves without appealing to an oracle for native lattice equality.

Different relations are not equal merely because the drawings are homeomorphic as unlabelled strokes. A label-preserving order comparison is necessary. If the declared equality forgets names, use poset isomorphism instead; the theorem provides no polynomial-time bound for that problem. For full replacement with private renaming, supply the explicit isomorphism described in §9.

| Property | What establishes it |
|---|---|
| Commutativity and associativity of union/intersection of states | Set operations on selected vertices. |
| Reflexivity and transitivity of prerequisites | Reachability semantics. |
| Irrelevance of drawing order, stroke curvature, and duplicate constraints | Directed incidence and idempotent restriction; the stated visual moves. |
| Antisymmetry in an upward drawing | Strict increase in height along every arrow. |
| Antisymmetry in arbitrary placement or after independent gluing | The reachability guard. |
| Equality of two redundant presentations | Transitive closure, cover normalization, or a replayable sequence of triangle moves. |
| Equality preserving private native identities | Equality of the full named order, not only the boundary table. |
| Preservation of proofs or assembly histories | Additional native records; the lattice brief does not promise these. |

The drawing does not make every mathematical assertion true by arrangement. It realizes some equations by set selection and incidence, realizes others by explicit moves, and exposes the remaining guard and evidence obligations.

## 7. The consequential choice of physical authoring policy

### 7.1 Upward edition: placement witnesses acyclicity

Require every prerequisite stroke to increase strictly in page height. Then a directed cycle is physically impossible. Every finite partial order has such a drawing: repeatedly remove a minimal remaining vertex to obtain a linear order, assign strictly increasing heights, and draw its arrows upward. Horizontal positions and routes can be chosen to avoid unrelated vertex marks; nonincident stroke crossings are permitted.

This proves completeness for finished systems. It does not yet prove closure under joining already drawn systems.

Consider these stronger physical promises together:

1. one physical mark per observation after joining;
2. joining identifies matching marks by coincidence, retaining the page's upward direction;
3. previous mark positions are immutable, except for translation and positive scaling of a page;
4. every lawful native join of arbitrary accepted drawings is supported.

They are incompatible. Draw a fragment with incomparable exposed observations \(a,b\) at heights \(0,1\). Draw a second fragment requiring \(b<a\), at heights \(y(b)=0,y(a)=1\). Their native join is lawful: it imposes only \(b<a\). But translation and positive scaling cannot make both pairs of marks coincide, because their height differences have opposite signs.

**Completed upward policy.** Permit relocation and rerouting at a join. First run the exact interface guard of §8. On success, topologically arrange the combined order. The new arrangement witnesses acyclicity. On failure, report a dependency cycle. This supplies complete authoring operations for all accepted initial layouts, including layouts that must change. The guard remains useful before performing the rearrangement; acyclicity is then readable from the finished arrangement.

### 7.2 Fixed-page edition: explicit references and a derived guard

To preserve existing pages, retain their marks as distinct physical records. A mark refers to a native observation using its page namespace and local name. Native agreement is drawn as an explicit identity link between selected marks on different pages; use a dashed undirected stroke labelled `=`. These links state identity, whereas directed strokes state prerequisite. A matching is injective on the distinct native observations of each joined fragment.

Interpret the document by first identifying exactly the native references declared equal, then taking reachability of the prerequisite arrows on those identities. Several physical marks may now refer to one native observation. They are references, not copied Boolean choices. Names that merely happen to have the same spelling on different unjoined pages do not identify anything.

Arrow direction is explicit and need not agree with height. The guard rejects exactly the identifications and constraints that would make two remaining distinct observations semantically equal. Joining adds the identity links and updates the exposed summary; it need not relocate any old mark. If desired, quotient the reference records and redraw the resulting canonical graph later.

Equality in this edition is also decidable: compute the declared identity equivalence of reference records, take the directed quotient, and then apply the reachability comparison of §6. The triangle moves in §6 apply to this quotient graph. Identity-link normalization is an additional explicit step, not a claim that every reference diagram is already a one-vertex-per-test drawing.

This is a complete physical implementation of the same native agreement operation. It uses more identity notation than the upward edition. It does not claim that literal rigid coincidence of arbitrary pages is always possible.

### 7.3 The attainable clarification

The designer must decide: **may joining rearrange the page, or must existing placements survive?** The two completed editions above answer the alternatives. Native mathematics determines the prerequisite order and the needed identity distinctions. It does not decide that editing policy. Treating this decision as a source consequence would be an error.

## 8. Deriving what must be exposed

Let a verified fragment have native test order \(P\). Let \(B\) be precisely the tests a future native agreement may identify with another fragment. Other tests are private to that fragment. The boundary is this choice of future identifications; it need not lie on a drawn outline.

### 8.1 What boundary states are possible?

Derive the trace family

\[
T_B(P)=\{I\cap B:I\in\operatorname{Idl}(P)\}.
\]

It is exactly

\[
T_B(P)=\operatorname{Idl}(P|_B),
\]

where \(P|_B\) is the induced order, including comparisons witnessed by paths through private tests.

Restriction of an ideal proves one inclusion. For the other, extend an ideal \(U\) of \(P|_B\) to its downward closure in \(P\). No extra member of \(B\) is added, because \(U\) was already downward closed under the induced boundary order.

Thus the exact feasibility summary is

\[
R_P=\{(a,b)\in B^2:a<_P b\}.
\]

Exposing only the arrows whose endpoints happen to lie on \(B\) is insufficient: a private path may imply an additional comparison.

### 8.2 Exact joining guard

Suppose \(P,Q\) have exactly the named tests \(B\) in common, with all other identities disjoint. The native assignment family of their join is

\[
F_P\Join F_Q=
\{X\subseteq E_P\cup E_Q:
X\cap E_P\in F_P,\ X\cap E_Q\in F_Q\}.
\]

These are exactly the ideals of the reflexive transitive closure of the union of the two orders. The primary identity policy is preserved exactly when that closure is antisymmetric.

**Boundary guard theorem.** The full union is acyclic if and only if the directed relation \(R_P\cup R_Q\) on \(B\) is acyclic.

Proof: each individual fragment is already acyclic. Any new cycle must use both fragments, changing from one to the other only at a named test in \(B\). Replace its maximal segments in each fragment by their boundary reachability pairs. This gives a closed directed walk on \(B\). Conversely, expand a boundary closed walk into the paths that justify its summary edges. A closed walk contains a directed cycle. The guards reject strict cycles, not reflexive identity pairs.

Equal interface orders are not required to join: different orders can add mutually consistent restrictions. The test is acyclicity of their union. Equal interface orders instead support the substitution theorem in §9.

### 8.3 A separating context with identical exposed names and types

Take exposed tests \(B=\{a,b\}\).

- Fragment \(P\) has \(a<p<b\), with \(p\) private.
- Fragment \(P'\) has only \(a<p\), with \(b\) independent.
- The fresh context \(C\) has \(b<q<a\), with \(q\) private.

Both fragments expose exactly the same two named Boolean tests. Joining \(P\) with \(C\) yields

\[
a<p<b<q<a,
\]

which makes all four observation functions equal. The assignment family is still nonempty; the failure is loss of required distinctions. Joining \(P'\) with \(C\) yields the lawful chain \(b<q<a<p\).

The missing distinction is \(a<_P b\), which must survive exposure even though its witnessing path goes through a private test. This discovers an interface relation in the new subject; it does not reuse the loop pairing as its input.

### 8.4 How much information is necessary?

Every difference between two orders on a fixed named boundary is distinguishable. If \(a<b\) holds in one order and not the other, attach a context imposing \(b<a\). The first join is refused and the second is lawful.

For \(k\) boundary names, split them into sets of sizes \(\lfloor k/2\rfloor\) and \(\lceil k/2\rceil\). Each subset of the possible relations from the first set to the second defines a different height-two order. There are

\[
2^{\lfloor k^2/4\rfloor}
\]

pairwise distinguishable summaries. Any fixed-length binary summary, or finite-resolution physical encoding with the same number of distinguishable states, therefore needs at least \(\lfloor k^2/4\rfloor\) bits. A reachability matrix uses \(k(k-1)\) bits, within a constant factor of this lower bound.

This is a bound on relational information, not a claim that a literal square table is the best picture. One bounded state per test cannot carry the required distinctions for unbounded \(k\). Exact real coordinates with unlimited readable precision are outside this bit model; treating their precision as free would change the resource assumption.

### 8.5 Incremental authoring and certificates

In this paragraph let \(R\) denote reflexive reachability; the program stores its strict part with reflexivity implicit. Adding \(u\to v\) is allowed exactly when \(u\ne v\) and \((v,u)\notin R\). On success the new closure is

\[
R'=R\cup\bigl(\operatorname{Pred}_R(u)\times
\operatorname{Succ}_R(v)\bigr),
\]

where the predecessor and successor sets include \(u,v\) themselves. Any new path uses the added edge once; otherwise a cycle would already have been created. This proves the formula. On failure, the existing path \(v\leadsto u\) plus the new edge is an explicit explanation.

For two exported fragments, the authoring experience is: choose the matching native tests; read their declared identities and boundary orders; run the boundary guard; accept the join or display the compressed cycle. To display its private detail, expand the path witnesses retained at export. It is unnecessary to enumerate all native states or inspect every private arrow again merely to decide compatibility.

The summary must be tied to the actual verified fragment. It can be computed once from that fragment, or maintained by the proved update rules during construction. For untrusted imported data, recompute it or check a certificate. A label saying “checked” without a binding to the fragment is not evidence. The certificate/export work is charged in §14.

## 9. Exactly what substitution preserves

### 9.1 Hidden interiors: equality of boundary behavior

Suppose a module exposes \(B\), hides all its other tests, and promises only possible assignments to exposed and surrounding tests, together with legality of future joins. Contexts can identify tests only in \(B\).

If \(P|_B=Q|_B\), replacing \(P\) by \(Q\) preserves every such use. For each assignment of a context \(C\), an extension into \(P\) exists precisely when its restriction to \(B\) belongs to \(T_B(P)\). Section 8.1 identifies that family from the summary. Section 8.2 identifies join legality from the same summary. Both are unchanged for \(Q\). Subsequent hiding and joining preserve the result by composing contexts.

If a context matches only \(B_0\subseteq B\), use the restricted summary and trace on \(B_0\). Equality on \(B\) implies equality there. To observe the unused exports as well, adjoin their names as unconstrained Boolean choices in the context and use the full boundary; those independent factors impose no additional restriction and are available in the native class.

The separating contexts of §8.4 prove the converse. Hence equality of induced boundary orders is exactly contextual equivalence for this promise.

### 9.2 Full native equality: retain the full order

Compare a direct prerequisite \(a<b\) with \(a<h<b\), where \(h\) is private. Both expose the order \(a<b\) on \(\{a,b\}\). The first has three complete states; the second has four. Their full lattices are not isomorphic.

For replacement preserving the entire native lattice, provide an order isomorphism \(f:P\to Q\) that fixes each boundary identity. Extend it by the identity on the surrounding tests. This extended bijection preserves the generated union order, so it gives an isomorphism of the joined systems and their ideal lattices. If private names themselves must persist, require the corresponding named-order equality instead of permitting private renaming.

This is a complete criterion when the promised observation includes the full native system and the named boundary observations: the empty surrounding context already demands that equality, and reconstructing the test order as \(J(\operatorname{Idl}(P))\) converts it to a boundary-fixing order isomorphism. Boundary-order equality alone authorizes the weaker hidden-interior substitution, not this one.

### 9.3 Counting hidden completions: derive a stronger interface

If authors need the number of hidden assignments compatible with an exposed assignment, retain

\[
m_P(U)=\#\{I\in\operatorname{Idl}(P):I\cap B=U\},
\qquad U\subseteq B.
\]

For two fragments joined on \(B\),

\[
\#(F_P\Join F_Q)=\sum_{U\subseteq B}m_P(U)m_Q(U).
\]

The reason is a bijection between complete assignments and pairs of fragment assignments that agree on \(B\). The formula also gives the counts for each fixed surrounding assignment. The support of \(m_P\) gives the boundary trace family, from which the boundary order is recovered; no separate feasibility information is lost.

For the direct and subdivided prerequisites above, the values at \(\varnothing,\{a\},\{a,b\}\) are respectively \((1,1,1)\) and \((1,2,1)\). This larger interface preserves count-sensitive uses. It still does not determine the entire internal lattice. Its table can require up to \(2^{|B|}\) integers, and computing it is additional work.

## 10. Independent authoring and a fresh construction

### 10.1 Native input, before drawing

The executable demonstration starts with four named observations and exactly these allowed assignments:

\[
\varnothing,\quad
\{\mathit{draft}\},\quad
\{\mathit{draft},\mathit{check}\},\quad
\{\mathit{draft},\mathit{build}\},\quad
\{\mathit{draft},\mathit{check},\mathit{build}\},\quad
\{\mathit{draft},\mathit{check},\mathit{build},\mathit{release}\}.
\]

This input specifies no arrows or layout. The closure and separation checks pass. Taking the universal implications and then their covers derives

\[
\mathit{draft}<\mathit{check}<\mathit{release},
\qquad
\mathit{draft}<\mathit{build}<\mathit{release}.
\]

The demonstration SVG displays exactly those four cover strokes. The two middle observations are incomparable because each has an allowed assignment where it is true and the other is false.

```mermaid
flowchart BT
  d["draft"] --> c["check"]
  d --> b["build"]
  c --> r["release"]
  b --> r
```

### 10.2 Two authors build it without a complete-object stamp

Give each author only the public conventions of §§5 and 7 and the desired native agreements.

Author A constructs the three-test chain `draft → check → release`. Author B constructs `draft → build → release`. Each is a new assembly of free tests and prerequisites. They independently export the named boundary `{draft, release}` and its derived comparison `draft < release`.

The guard accepts their agreement on that boundary. Their private tests remain distinct. The resulting diagram has exactly the six native states listed above. Nothing in the primitive vocabulary names this six-state lattice. The same construction procedure works for every finite distributive lattice by the completeness proof.

A reader recovers a native state by selecting a downward-closed set. For example, selecting `build` forces `draft` but does not force `check`; selecting `release` forces all four. Intersection and union of two legal selections compute the lattice meet and join directly.

This is a formal independent-authoring test: the conventions determine readback for any new valid assembly. It is not a report of a human usability experiment.

## 11. Harmless re-description preserves the promised use

Let \(f:L\to L'\) be a lattice isomorphism, transporting each named observation by composition with \(f^{-1}\). It sends join-irreducibles bijectively to join-irreducibles and preserves their order. Moreover,

\[
\eta_{L'}(f(x))=f[\eta_L(x)].
\]

The extracted language therefore changes only by the induced renaming, redundant-edge moves, and layout choices. Agreement joins commute with this transport because the equations of Boolean values are unchanged. Permuting input-table rows or reordering a listed state family similarly changes no promised native use.

This statement does not require choosing a canonical horizontal order for anonymous tests. Such an order would break symmetries: an automorphism exchanging two independent tests cannot preserve two distinct fixed ordered positions. The guarantee is equivalence of the derived languages, not identical pixels.

Correctness invariance is separate from cost invariance. Expanding a compact input to its full state table can be expensive. Efficient preservation of cost requires efficient translations of the source descriptions.

## 12. Change the native brief, and the grammar changes

| Native change | Derived language and exact consequence |
|---|---|
| Permit only independent product, starting with a free Boolean choice | Only finite Boolean lattices are generated. Diagrams have isolated tests, with no prerequisite constructor. Product cannot silently acquire agreement. |
| Retain agreement and allow distinct names to become the same Boolean observation | Permit directed cycles. Quotient by mutual reachability to obtain a partial order; all tests in one equivalence class have the same truth value. Display a visible synchronization group or explicit equality relations. |
| Preserve distinct Boolean observations | Use the primary DAG language and reject precisely cycles that create undeclared equalities. |
| Compare whole systems while fixing all test names | Compare full reachability relations. Triangle moves are valid; deleting a private test is not. |
| Forget private identities but preserve the entire lattice and exposed tests | Permit boundary-fixing order isomorphisms, with an explicit bijection as a replacement witness. |
| Hide private tests and observe only external feasibility and join legality | Permit replacement by the induced boundary order. This adds a hiding equation absent from full-system equality. |
| Count hidden assignments | Export the multiplicity function of §9.3. A bare order summary no longer suffices. |
| Retain construction histories or proof identities | Store the corresponding native history/witness data and restrict moves accordingly. The plain lattice input cannot determine these missing distinctions. |

The synchronized edition has a complete proof. For any finite directed graph, reflexive transitive closure is a preorder. Its mutually reachable classes form a partial order. Downward-closed subsets of the preorder are exactly inverse images of ideals of that quotient. Thus they form a distributive lattice. Every finite preorder is drawable by its relation arrows, so this edition is sound and complete for finite union/intersection-closed assignment families without the separation condition. Equality of named families is equality of the entire preorder, which is recoverable as universal implication.

Keep name identities distinct from their functions. Write the inherited named tests as \(h:E\to\operatorname{Hom}(L,\mathbf2)\); they jointly distinguish native states. The synchronized edition drops injectivity of \(h\), while names in \(E\) remain distinct. Future matching is injective on \(E\), not on the set of denoted functions. This permits two synchronized but differently named tests to participate in a later agreement without silently discarding either name.

In this edition all agreement joins are lawful. The dependency relation can be omitted from a legality-only interface, but it remains necessary for boundary truth assignments and equality. Distinguishing these promises prevents “no guard needed” from becoming “no information needed.”

## 13. The four-ended loop discriminator

Let the three pairings be

\[
P=(12)(34),\qquad Q=(13)(24),\qquad R=(14)(23).
\]

Joining pairings gives a degree-two multigraph with alternating arcs from the two fragments. Each connected cycle is one closed loop. In particular, parallel arcs from equal pairs form one loop each.

| First fragment | Second fragment | Closed loops | Lawful if exactly one loop is required |
|---|---|---:|---|
| \(P\) | \(P\) | 2 | No |
| \(P\) | \(Q\) | 1 | Yes |
| \(P\) | \(R\) | 1 | Yes |

The same statements hold under permutation of \(P,Q,R\). Exposed names and endpoint types do not determine the result. The pairing relation is a necessary distinction for the single-loop promise.

If every disjoint union of loops is lawful, all nine joins pass a legality check. If equality or another observation still distinguishes one loop from two, connectivity remains relevant to that observation. The executable control checks all nine pairs. It is a control, not the basis from which the lattice language was designed.

## 14. Costs and the strongest prepared comparator

Let \(n\) be the number of native Boolean observations, \(e\) the number of cover relations, \(m\) the number of native states, and \(k\) the number of tests actually identified at a join. The following bounds concern explicit finite tables and ordinary finite encodings; they are derivable directly from the algorithms described here.

| Work | Explicit charge |
|---|---|
| Discover pieces from complete \(m\)-state lattice tables | Validate the finite lattice laws in \(O(m^3)\) table operations; test join-irreducibility in \(O(m^3)\); extract the induced order and covers in polynomial time, for example \(O(n^3)\). |
| Discover prerequisites from an \(m\)-assignment native family | In a bitset model, check pairwise union/intersection closure in \(O(m^2n)\) elementary bit work plus membership lookup; derive implications in \(O(mn^2)\); reduce the order in \(O(n^3)\). |
| Store a dependency presentation | \(n\) named vertices and \(e\) cover edges, plus names, layout and any optional certificates. Endpoint names cost their actual encoded length. |
| Compute an initial full reachability cache | \(O(n^3)\) elementary matrix work and \(O(n^2)\) bits are sufficient. Sparse methods can be used, but no improvement is required here. |
| Add one prerequisite using the cache | One reverse-reachability query, then at most \(n^2\) new pairs. Displaying a rejection path also requires a witness or a graph search. |
| Export the summary for a chosen boundary | Restrict an already verified closure to that boundary: \(O(k^2)\) matrix accesses. If a larger boundary was exported in advance, extracting the actual matching subset is charged too. |
| Decide one join from two certified summaries | \(O(k^3)\) closure work and \(O(k^2)\) space suffice, without revisiting private arrows. Producing a full merged drawing, new summaries on other tests, or all states is separate work. |
| Recognize equality for fixed names | Compute and compare full closures or normalize to cover graphs. |
| Enumerate all native states | Output itself has \(m\) assignments. A simple reference implementation tries \(2^n\) subsets; this is not the cost of joining. |
| Learn and use the notation | The meanings of observation marks, prerequisite arrows, identity references, selection, crossings, and the join policy must be learned. No empirical cognitive advantage is asserted. |

The finite program prioritizes transparent readback and exhaustive controls. Its SVG/JSON export explicitly lists all states, so that export uses exponential subset enumeration; it is not an implementation of a compact-output complexity claim. It exposes a boundary-only compatibility operation separately from full merged readback.

### 14.1 Complete-object stamps

A stamp can be a code for a native system. To author a new stamp, one must still supply its native data, construct it by some other language, or consult a dictionary. Reading and combining the stamps requires that data and its algorithms. A short stamp is not a short self-contained specification when its dictionary is omitted from the charge.

For \(n\) independent Boolean choices the diagram has \(n\) isolated vertices and denotes \(2^n\) states. This is an exact compression relative to listing those states. It is not an advantage over every prepared mathematical notation: the expression \(\mathcal P(\{1,\ldots,n\})\) is also compact.

### 14.2 Free drawing followed by a native validator

A general validator can decode a proposed full family and check closure, separation and any native restrictions. The derived language instead maintains a finite order whose ideal family automatically satisfies the lattice laws. During verified construction, compatibility is decided from the derived summary and preserves every hidden-interior use in §9.1. The authors need not repeat the full family check at every edit.

An unrestricted validator could itself implement the same order extraction and caches. Once it does, it has acquired the relevant structure of this language. The comparison does not depend on forcing the baseline to use a poor algorithm.

### 14.3 Best prepared notation under the same resources

A prepared labelled prerequisite graph, or a textual implication list with the same identity policy and cache, carries the same information and supports the same algorithms. The present derivation gives no strict advantage over that comparator. In particular, the best prepared class includes this derived notation itself, so its optimum cannot be worse merely by definition.

The warranted gains are exact: universal generation of the native range from two small kinds of factor; explicit prerequisite paths and selectable feasible states; a boundary summary with a quadratic information lower bound; and repeated compatibility decisions independent of private diagram size after certified export. No new computable native system becomes expressible relative to an unrestricted effective native language. A system can become practical to specify without listing all its states; that is the demonstrated gain.

### 14.4 Relation to the three cited project results

- [Q29](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b10c8fa/archive/docs/research/addressed/Q29.md) fixes the wire sorts and ordinary acyclic wiring while recovering graphical primitives under its equality assumptions.
- [Q123](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b10c8fa/archive/docs/research/addressed/Q123.md) derives a matrix gate calculus under designated matrix composition, block sum and ordered acyclic port-graph policy.
- [Q171](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b10c8fa/archive/docs/research/addressed/Q171.md) establishes authoring/readback conditions and bounded synthesis under stated physical conventions; its unbounded examples do not infer the medium.

The present construction does not claim to subsume those theorems. Its additional work is before and across their fixed-policy point: derive Boolean tests and prerequisite factors from a native state algebra; derive relational exposure; and settle the concrete conflict between rigid page retention and acyclicity enforced by upward placement. The source does not uniquely resolve that conflict, so both justified policies are supplied.

## 15. Executable evidence and completion of the obligations

The evidence package provides `q189_language.py`, native and authored JSON examples, exact SVG drawings, and `selftest-results.json`. It uses only the Python standard library. Run:

```sh
python3 q189_language.py selftest
python3 q189_language.py demo --out-dir demo
python3 q189_language.py build demo/brief.json --out-dir rebuilt
```

`build` accepts a native allowed-state family or a newly authored list of prerequisite edges. The library functions additionally extract join-irreducibles from complete lattice operation tables, maintain reachability for new edges, perform named joins, compare full named families, and compute boundary orders. SVG output uses the upward edition. The engine records the difference between boundary observations and full native readback.

The executed finite checks pass:

| Check | Count |
|---|---:|
| All loop-free directed presentations on zero through four labelled tests | 4,166 |
| Accepted acyclic presentations and native-family round trips | 573 |
| Boundary projection identities | 8,903 |
| Incremental edge insertions, including rejected cycles | 8,926 |
| All allowed-state families on zero through three tests | 278 |
| Native families accepted by closure and separation | 24 |
| Pairs of three-test fragments with two named tests in common | 361 |
| Lawful joins among those pairs | 289 |
| Constructed reverse-dependency separating contexts | 174 |
| Pairs of four-ended loop matchings | 9 |
| Complete lattice-table extraction/readback checks | 19 |
| Renderer regression: a stroke must avoid an unrelated vertex | 1 |

These finite tests detect implementation errors; they do not establish the unbounded mathematical claims. Sections 4–9 and 12 prove those claims.

| Request obligation | Resolution |
|---|---|
| Derive parts from an independent subject | Join-irreducible Boolean observations and the free-choice/three-chain factors, §4. |
| Derive rather than stipulate a graphic dictionary | Native implication gives directed incidence; agreement gives identity references; §5 and §7. |
| Characterize range independently | Finite distributive lattices, equivalently the closure/separation axioms of §4.4. |
| Lawful readback and complete new construction | §5.3. |
| Equality, arrangement, moves and further checks | §6. |
| Independent authoring and unfinished boundaries | §7–§10. |
| Separating context for an omitted distinction | §8.3, with exact minimality in §8.4. |
| Safe replacement in every promised context | Distinct promises and proofs in §9. |
| Global-law information and authoring experience | Certified boundary order, incremental guard, cycle explanation; §8. |
| Change of native operations, legality or equality | §12. |
| Harmless re-description | §11. |
| Loop discriminator | §13. |
| Best prepared comparator and hidden costs | §14. |
| Consequential choice not determined by the source | Explicit incompatible physical promises, followed by two complete policies; §7. |
| General limits | Effective nonexistence and absence of universal atomic extraction; §2. |

This closes the stated design task with a complete constructive case and precise limits on generalization. It does not convert those limits into an outstanding promise to infer an unspecified physical preference or solve arbitrary semantic specifications.
