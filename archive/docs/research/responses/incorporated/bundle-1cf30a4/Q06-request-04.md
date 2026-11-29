# Q06-request-04 · Native finite binder-graph normalization for dependent βη equality

**Status: resolved.** The specified class admits a normalizer. Use complete copying when substitution needs duplication, full reduction through domain annotations and dependent indices, and beta-normal, eta-short output. Constructor data are unshared whenever a beta or eta redex is selected. A final copying traversal fixes the order and shape of declaration-reference fans.

The normalizer acts on the given diagram. Its temporary data are delayed substitutions, binding interfaces, sharing and erasure wires, and finite traversal marks. It receives no second expression, equality proof, execution history, or encoded instruction tape. The translations used below to prove termination are mathematical proof devices and are never constructed by the normalizer.

## 1. Result

Let the source syntax be

\[
S,T ::= A\mid B(t)\mid\Pi x:S.T,
\qquad
t,u ::= x\mid\lambda x:S.t\mid t\,u.
\tag{1}
\]

Contexts are ordered dependent telescopes. Terms are compared in one fixed well-formed context and at one fixed well-formed type. Type expressions are compared over one fixed context. All equalities are the typed judgmental equalities in the request.

There is a finite palette of fixed-arity port vertices, a finite set of bounded directed replacements, and an effective strategy \(N\), such that:

1. Every well-typed input terminates under the strategy.
2. Each replacement preserves the interpreted typing judgment, allowing judgmental conversion.
3. The output has no substitution, copying, erasure, or traversal vertices. Its payload syntax has no beta or eta redex; the fixed boundary metadata is retained as the boundary.
4. For well-typed inputs at the same boundary,
   \[
   \boxed{\Gamma\vdash t\equiv u:T
   \iff N(G_t)\cong_{\partial}N(G_u).}
   \tag{2}
   \]
   The corresponding statement holds for types and, componentwise with dependent conversion, for substitutions.
5. Physical boundary gluing implements simultaneous substitution, followed by the same local normalization strategy. In particular,
   \[
   N(\operatorname{Glue}(G_t,\Sigma))
   \cong_{\partial}
   N(\operatorname{Glue}(N(G_t),N(\Sigma))).
   \tag{3}
   \]

Here \(\cong_{\partial}\) preserves vertex tags, port positions, and every ordered free boundary slot. Bound declarations carry no name labels. All depths use the same palette, rules, and strategy.

The construction sacrifices sharing during computation. The question imposes no space or optimality requirement, so complete copying is an available canonical sharing convention. Binding references still use fan wiring because declarations have fixed arity.

## 2. The source reduction being implemented

Use compatible reduction through **all** positions of (1), including abstraction domains, product domains/codomains, and terms in B-indices:

\[
(\lambda x:S.t)\,u\longrightarrow_\beta t[u/x],
\qquad
\lambda x:S.f\,x\longrightarrow_\eta f
\quad\text{if }x\notin FV(f).
\tag{4}
\]

The free-variable condition includes annotations and their dependent indices. It excludes ambient typing metadata: being judged in \(\Gamma,x:S\) is not itself a use of \(x\).

Eta is oriented towards contraction. No rule eta-expands a neutral function. In this fragment, fully annotated beta-normal, eta-short forms suffice for deciding judgmental equality at the specified fixed boundaries.

### 2.1 Termination must count annotations

Define the simple shape

\[
|A|=|B(t)|=o,\qquad
|\Pi x:S.T|=|S|\to|T|.
\]

Substitution of object terms preserves this shape. Introduce a proof-only base type \(\mathsf{ty}\) and inert simply typed symbols

\[
a:\mathsf{ty},\qquad b:o\to\mathsf{ty},\qquad
p_\alpha:\mathsf{ty}\to(\alpha\to\mathsf{ty})\to\mathsf{ty}.
\]

Define a translation \(E\) into simply typed lambda calculus:

\[
\begin{aligned}
E(A)&=a,\\
E(B(t))&=b\,E(t),\\
E(\Pi x:S.T)&=p_{|S|}\,E(S)\,(\lambda x:|S|.E(T)),\\
E(x)&=x,\\
E(fu)&=E(f)\,E(u),\\
E(\lambda x:S.t)&=
(\lambda z:\mathsf{ty}.\lambda x:|S|.E(t))\,E(S),
\end{aligned}
\tag{5}
\]

where \(z\) is fresh and unused.

Typing induction gives \(E(S):\mathsf{ty}\) and \(E(t):|T|\) when \(\Gamma\vdash t:T\). Substitution commutes with \(E\), since it preserves shapes. A source beta contraction becomes two target beta contractions. A source eta contraction becomes a wrapper beta contraction followed by eta. A reduction in a domain annotation remains a reduction in the argument \(E(S)\) of its wrapper.

Thus every source step is simulated by a nonempty target beta-eta reduction, including steps invisible to ordinary annotation erasure. Strong normalization of simply typed beta-eta reduction proves source strong normalization. A primary proof of the target theorem is Joachimski–Matthes, §§3.5–4 [1].

The symbols \(p_\alpha\) are only in this proof. They are not graph tags. No type-indexed family of runtime instructions is introduced.

### 2.2 Exact subject reduction and uniqueness

The source embeds in LF, or \(\lambda P\), using the fixed prefix

\[
A:\mathsf{Type},\qquad
B:\Pi x:A.\mathsf{Type}.
\tag{6}
\]

The image of (1) is closed under beta and eta contraction. The applicable annotated metatheorems are Geuvers [2], Theorem 3.6, Proposition 3.11, Lemma 3.15, and Theorem 3.16: beta/eta subject reduction and uniqueness of normal forms at fixed contexts and types. His Section 2.2 also relates the conversion-rule presentation to typed equality judgments. Appendix A discharges the functional/normalizing-LF hypotheses without assuming the desired confluence result.

Consequently, writing \(\operatorname{nf}\) for the fully annotated short normal form,

\[
\Gamma\vdash t\equiv u:T
\iff
\operatorname{nf}(t)=_\alpha\operatorname{nf}(u).
\tag{7}
\]

This application does not assert confluence of arbitrary annotated, untyped expressions. For example, the two contractions of
\(\lambda x:S.(\lambda y:T.y)x\) can retain different domains when \(S,T\) are unrelated. Fixed-boundary well-typedness and normalization of the annotations are essential.

For clarity about conservativity, equality in our theory maps to LF equality. LF normal-form uniqueness therefore identifies the two normal reducts. Both reduction sequences stay in (1), so an identical normal reduct also gives an equality using only the requested source rules. No additional LF operation or equation is imported into the graph calculus.

## 3. Finite graph grammar

### 3.1 Ordinary expression graphs

Use the following fixed vertex tags.

| Tag | Semantic ports and meaning |
|---|---|
| A | One type-result port. |
| B | One type-result port and one term argument. |
| Pi | Type result, declaration/binder link, scoped codomain. |
| Lam | Term result, declaration/binder link, scoped body. |
| App | Term result, function argument, object argument. |
| Var | Term result and a declaration-use reference. |
| Decl | Binder/interface owner, domain type, payload-use fan root, and a separate retained-boundary-reference route. |
| BoundaryNil, BoundaryCons | The ordered interface list; a Cons has a neighboring-slot link, an actual-declaration/key reference, and a free term-input port. The output-slot variant has a term-result port. |
| RefFan | One declaration route split into two routes. |
| RefEnd | No variable uses on this declaration route. |

A Lam or Pi owns one declaration. Its domain is the type graph at that declaration's domain port; the body or codomain is its other syntax child. Thus the domain has one syntax position. References back to a declaration do not traverse its domain as another syntax child.

Each variable-use reference follows a unique reference-fan path to its actual declaration vertex. A declaration's scope is its owner's body/codomain, excluding its own domain. Free declarations are designated by ordered interface slots. Two declarations with equal type graphs are still different vertices.

The fixed context and term-type boundary can itself refer to free declarations, for example the reference to \(x\) in \(\Gamma=(x:A,y:B(x))\). Those boundary-owned references use a separate, immutable route at each free Decl. Copying and erasing the payload never removes that route. An internal binder declaration has no such external-boundary references. Syntax traversals normalize every annotation in the payload, while retaining the prescribed external boundary metadata.

For each raw judgment boundary, fix its structural encoding once: unshared constructor data, ordered slots, and reference combs in syntax order. This requires no beta/eta normalization. All payload inputs at that boundary use this prescribed boundary diagram, up to the isomorphism fixing its slots. Thus arbitrary routing choices in boundary metadata cannot survive as different normal-form invariants.

Port colors distinguish term results, type results, syntax arguments, declarations, reference routing, substitution interfaces, and traversal. These are structural colors. Dependent types are graphs attached through typed interfaces, not colors drawn from an infinite palette.

A graph may initially use the explicitly typed sharing nodes below. Its constructor dependence must be finite and acyclic, and each shared source has a fixed free interface. Internal declarations cannot be referenced from outside that source except through its declared interface. Unfolding sharing freshens internal declarations separately for each copy.

### 3.2 Auxiliary tags and their compositional interpretation

The only additional semantic tags are the following. Lists have fixed-arity cells.

| Auxiliary tag | Readback |
|---|---|
| Wire | Identity on the connected expression or reference. |
| Share | Diagonal wiring: both output uses denote the same input expression, with bound declarations freshened on unfolding. |
| Erase | Discard the supplied expression/reference; no expression result. |
| Sub(e,σ) | Capture-avoiding simultaneous substitution \(R(e)[R(\sigma)]\). |
| Copy(e,ρ) | \(R(e)[R(\rho)]\), where \(\rho\) is a renaming; its result must use fresh constructor records and fresh internal declarations. |
| Inc | The inclusion renaming sending each source declaration to that identical declaration in the target context; identity when the contexts coincide. |
| Entry(d,u,σ) | Map declaration \(d\) to \(R(u)\), with the other assignments supplied by \(\sigma\). |
| Lift(d,d′,σ) | The lifted substitution \(\langle R(\sigma)\circ\pi,\operatorname{var}(d')\rangle\). |
| Empty | Empty assignment list, used at an empty target boundary. |
| Lookup(d,σ) | The expression assigned to declaration \(d\) by \(\sigma\). |
| SourceScope | Bind the source declarations of a pending substitution/copy; its interface is the domain context of that operation. |

SourceScope is binding wiring. It keeps the original source context well scoped while a substitution or copying traversal is unfinished. It is not a stored proof. The source graph, environment values, and partially produced result remain operands of one connected substitution/copy diagram.

The source and target scope ports specify the inclusion used by Inc. Copy environments are generated only by Inc and Lift. Copy and Sub have different scheduling requirements but the same substitution interpretation. In particular, Copy does not denote an arbitrary computation or a guessed result.

Finite variants of these tags mark the current syntax child, a completed child, the direction of a traversal, a selected declaration endpoint, or a fan tail. Each such mark has identity readback on the marked operation. A marked constructor with a pending child still has that child represented by Sub or Copy; there is no uninterpreted output hole.

Reference fans for syntax uses are distinct from administrative routes used for environment keys and traversal. Eta inspects only the former.

### 3.3 Typed admissibility

An ordinary graph is typed by the rules for (1), following its actual declaration references. Auxiliary diagrams are typed by the usual substitution and wiring rules. For example,

\[
\frac{\Gamma\vdash e:U\qquad \Delta\vdash\sigma:\Gamma}
     {\Delta\vdash \operatorname{Sub}(e,\sigma):U[\sigma]}.
\tag{8}
\]

For a type source \(S\), Sub has readback \(S[\sigma]\). Share has two equal typed outputs; Erase has none. Copy preserves its expression's judgment after renaming. Lift extends the target by the substituted domain and maps the source's newest declaration to that target's fresh declaration.

A partial binder-copy already has its new declaration typed by the pending domain result \(\operatorname{Sub}(S,\sigma)\). Its pending body is typed using Lift. It never combines a domain substituted into \(\Delta\) with a body still incorrectly regarded as an ordinary expression over \(\Gamma\).

The normalizer is specified for elaborated, well-typed inputs. It does not search for typing proofs or decide whether a candidate equation is derivable. Subject reduction below proves that its native operations retain admissibility.

## 4. Native local substitution and copying

This section gives finite replacement templates. An expression letter in a displayed rule denotes an attached subgraph at an interface port. The rule neither inspects nor copies that subgraph atomically. All copying happens through the child tasks explicitly displayed.

### 4.1 Gluing

A substitution \(\sigma:\Delta\to\Gamma\) is an ordered list of term outputs, one per declaration of \(\Gamma\), with the dependent tuple typing. Glue the corresponding free term-input ports of the expression to those outputs and retain \(\Delta\)'s ordered interface. Fixed-arity Entry/list cells record the interface links.

A free term input and a declaration-reference port have distinct roles. Before gluing, an input slot denotes the variable designated by its declaration reference. Gluing joins a tuple's term result to that input, and its Entry cell records the connection together with the slot's declaration key. It never joins an arbitrary term result to a declaration-reference port. The original declarations remain in SourceScope as the keys of the pending substitution. Internal binder incidences remain unchanged until their local copying rules allocate the output declarations.

The resulting root is Sub(e,σ), and therefore has the required readback by construction.

### 4.2 Constructor rules

Let \(F\) stand for either Sub or Copy, with Copy restricted to renaming environments. The fixed constructor cases are

\[
\begin{aligned}
F(A,\sigma)&\longrightarrow A,\\
F(B(t),\sigma)&\longrightarrow B(F(t,\sigma)),\\
F(\operatorname{App}(f,u),\sigma)
&\longrightarrow
\operatorname{App}(F(f,\sigma),F(u,\sigma)),\\
F(\operatorname{Var}(d),\sigma)&\longrightarrow\operatorname{Lookup}(d,\sigma).
\end{aligned}
\tag{9}
\]

Each output constructor is freshly allocated. The source constructor is inspected without changing its other consumers. Each child source is borrowed by inserting a binary Share in its existing argument edge; one branch retains the original source connection and the other supplies the child request. Repeated environment references likewise use Share. The consumed reader becomes an Erase input, with erasure postponed until all copying/substitution tasks in the phase finish. These connections are part of each template, rather than permission to discard arbitrary data.

For either binder constructor \(C\in\{\operatorname{Lam},\operatorname{Pi}\}\),

\[
F(C(d:S,e),\sigma)
\longrightarrow
C\!\left(
d':F(S,\sigma),\
F(e,\operatorname{Lift}(d,d',\sigma))
\right),
\tag{10}
\]

where \(d'\) is one freshly allocated declaration. The old declaration \(d\) remains the declaration of the source operand in SourceScope. The output declaration's type is the first pending child result. The body child uses the second pending operation and therefore refers to \(d'\) after lookup.

The fresh output declaration is allocated by this bounded rule. There is no name supply encoded by unbounded labels. Freshness means a new vertex distinct from all existing vertices.

Source operands may be retained by Share while a child task uses them. Erasure releases the last such reference. No original binder is deleted while a source child or environment key still refers to it.

### 4.3 Lookup

The remaining finite cases are

\[
\begin{aligned}
\operatorname{Lookup}(d,\operatorname{Entry}(d,u,\sigma))
&\longrightarrow\operatorname{Copy}(u,\operatorname{Inc}),\\
\operatorname{Lookup}(d,\operatorname{Entry}(e,u,\sigma))
&\longrightarrow\operatorname{Lookup}(d,\sigma)
&& (d\ne e),\\
\operatorname{Lookup}(d,\operatorname{Lift}(d,d',\sigma))
&\longrightarrow\operatorname{Var}(d'),\\
\operatorname{Lookup}(e,\operatorname{Lift}(d,d',\sigma))
&\longrightarrow\operatorname{Lookup}(e,\sigma)
&& (e\ne d),\\
\operatorname{Lookup}(d,\operatorname{Inc})
&\longrightarrow\operatorname{Var}(d).
\end{aligned}
\tag{11}
\]

The fresh Var vertices in these rules are linked to the indicated actual declaration. Lookup on Empty has no well-typed variable input and is not a normalizer transition.

An Entry hit starts Copy of the assigned term with Inc. It does **not** apply the same substitution recursively to its assigned term. This is essential for simultaneous substitution, including assignments written \(x\mapsto f\,x\) when source and target boundary names coincide.

Lift-miss keeps the enlarged target scope: the older assignments are weakened by inclusion. Since references designate actual declarations, their endpoints do not change under this weakening. No index arithmetic or textual renaming is required.

The comparisons \(d=e\) in (11) are pointer identity, not equality of types. Section 4.5 gives their bounded implementation.

### 4.4 Native erasure and sharing

Share is transparent when following a source operand. Reading through it never changes the source. Creating a second use inserts one fixed binary Share vertex on that source-result route.

For each of the finitely many port colors, include the identity-splicing rule
\[
\operatorname{Wire}(e)\longrightarrow e.
\]
It also permits \(\operatorname{Erase}(\operatorname{Wire}(e))\longrightarrow\operatorname{Erase}(e)\) by splicing. Cleanup removes every Wire, including any Wire on a singleton declaration-use route.

Erasure uses the fixed constructor cases: discard A; discard a Var by removing its use leaf; for B or App, pass Erase to their children. For Lam/Pi, retain an erasure-marked scope and its declared domain while erasing the body; release the declaration and send its domain to Erase only when syntax-use and administrative reference routes are empty. An environment is erased cellwise, releasing the value and tail routes.

An internal declaration has separate syntax-use, environment-key, and traversal routes. Deletion requires released source/binder ownership and empty syntax-use and key routes, all visible at fixed ports. An erasure-marked SourceScope retains binding while discarded children are being processed. The declaration's domain reference is released only when these conditions allow deletion.

At a Share or RefFan, releasing one output removes that branch. A branch with one survivor is replaced by identity wiring. With no surviving output, erasure proceeds to the producer. These are the finite diagonal/weakening rules
\[
\operatorname{Share}(e)\text{ with one discarded output}\rightsquigarrow e,
\qquad
\operatorname{Share}(e)\text{ with both outputs discarded}\rightsquigarrow
\operatorname{Erase}(e),
\tag{12}
\]
implemented one fan at a time.

Reference erasure removes use leaves, not the declarations to which they refer. External boundary declarations are retained. Internal declarations are removed only with their owning source/binder once all its local uses and administrative references have been released. Reference backlinks are not followed as syntax children by erasure.

A token serializes these operations. A source shared by unfinished child tasks remains reachable until those tasks release it. Garbage is always attached to Erase; the calculus has no uninterpreted, unreachable storage.

### 4.5 Why these templates are bounded port-graph replacements

The finite templates (9)–(12) have only the fixed constructors as cases. Binder copying creates two child operations, one output binder/declaration pair, and one Lift cell. It does not copy either child as part of the binder rule.

A reader separated from its source constructor by Share vertices is exposed locally. Permit binary diagonal associativity and exchange, and their marked variants: one replacement rotates two adjacent Share vertices or exchanges one Share's output branches. Select the rotations that move the marked reader one level towards the producer. Its fan depth strictly decreases until the reader is adjacent to the source or separated by one Share. The head template then inspects the request, that constructor, and at most one output fan. Following a reference path for lookup is likewise one edge per replacement. None of the displayed constructor clauses silently matches through an unbounded path.

For completeness, the following finite routing templates implement the interface operations used above.

| Routing template | Inspected/replaced data |
|---|---|
| Follow a route | One current vertex and its adjacent Wire, Share, RefFan, or interface cell; move the traversal mark across one edge. |
| Expose a source reader | Rotate two adjacent Share vertices, or exchange one fan's outputs, preserving diagonal readback and decreasing the chosen reader's fan depth. |
| Enter/return from a child | One constructor and one child edge; change its finite child-position mark and move the token. |
| Extend an environment | One environment head and one new Entry/Lift cell, with explicitly connected value/key routes. |
| Compare declaration endpoints | The lookup frame and the two selected declaration vertices; equal case uses one vertex with both marks, unequal case uses two distinct vertices. |
| Allocate a constructor | One operation node, one source constructor, and a fixed number of fresh output/child-operation vertices. |
| Append a declaration use | One selected declaration tail and one fresh Var leaf; insert at most one RefFan. |
| Release a reference | One leaf/fan and its neighboring route; propagate erasure or bypass a unary branch. |
| Splice identity wiring | One Wire and its two incident edges; reconnect its interfaces directly. |
| Finish a task | Its completed fixed-arity root and neighboring parent operation; remove the operation/phase marks. |

A route can be arbitrarily long, but Follow inspects one edge per step. To compare two declarations, follow their routes to the endpoints first. The lookup frame then has two direct, differently colored traversal connections to those endpoints. The equality pattern matches one declaration with both connections; the inequality pattern matches two distinct declarations. Injective graph matching distinguishes these cases. Each declaration has a fixed finite set of reserved traversal ports.

Return marks belong to the fresh request/output constructor or pending parent operation of that traversal. A source constructor is only read; it may be revisited by another request without overwriting an earlier request's return state. Source-reader marks are cleared before child requests start. The only unbounded lists are the already interpreted boundary and substitution lists. There is no execution-history list.

Each displayed template is instantiated only over the finite constructor tags, port colors, and child positions. Its interface leaves stand for untouched attached subgraphs. Define \(M\) to be the largest number of vertices on either side of these finitely many instantiated templates, including their fixed port terminators. This is an effective finite constant. It is independent of the input, context length, substitution size, and binder depth. This finite expansion is the rule specification; there is no rule family indexed by arbitrary terms or types.

## 5. Local beta and eta rules

A principal reduction is selected only when:

- all constructor data of the current expression are unshared;
- all pending substitutions/copies and their source graphs have been discharged;
- erasure and Wire splicing have finished;
- every declaration-use fan has been pruned, so it is empty, a single direct use, or a full binary fan tree with genuine uses at its leaves.

The initial copying pass and every substitution pass establish this condition before selection resumes.

### 5.1 Beta

The fixed App–Lam pattern is replaced by a delayed substitution:

\[
\operatorname{App}(\operatorname{Lam}(d:S,t),u)
\longrightarrow
\operatorname{Sub}(t,\operatorname{Entry}(d,u,\operatorname{Inc})).
\tag{13}
\]

The declaration \(d\) and its domain move to the source interface of Sub. Its original use references remain valid until lookup replaces them. The other free declarations are mapped by Inc. This is the local form of gluing the argument to the body's bound-variable input.

The strategy completely performs (9)–(12) before selecting another principal redex. Thus a beta contraction may take arbitrarily many administrative steps, each bounded.

### 5.2 Eta: a bounded incidence test

At a Lam–App–Var pattern,

\[
\operatorname{Lam}(d:S,\operatorname{App}(f,\operatorname{Var}(d)))
\longrightarrow f,
\tag{14}
\]

require that \(d\)'s **entire syntax-use route is the one direct edge to this displayed Var**. The rule inspects the Lam, its Decl, the App, the Var, and their fixed connecting edges. The domain and removed structure are sent to Erase.

Because constructor data are unshared and fan trees are pruned, the direct route means exactly one syntactic use of \(d\). Every Var in the entire syntax of \(f\), including all domain annotations and B-indices, would contribute another leaf. Therefore the condition is exactly \(d\notin FV(f)\). Conversely, if the source eta condition holds, the displayed argument is the only use and the pruned route has this form.

The unshared-data premise is necessary: one stored Var used twice through expression sharing would otherwise count as one leaf. The strategy excludes that case before every beta/eta selection, not only at the final output.

This is typed eta contraction. Admissibility already gives the abstraction a dependent product type. Subject reduction/strengthening gives the retained \(f\) that same type up to conversion. No unbounded type comparison is hidden in the local rule. Product eta in this theory needs no additional extensional equation at A or B-types.

## 6. Effective selection strategy

Fix syntax-child order: domain before body/codomain; function before argument; the sole B argument in its only position. Declaration-reference, environment, and typing-boundary edges are not syntax-child edges.

Use the following deterministic strategy.

1. **Prepare.** If the input has pending substitutions as operands of other pending substitutions, finish the innermost dependencies first, in the fixed child order. The acyclic source/environment dependence makes this ordering finite. Resolve pending gluing by the administrative structural traversal. Run Copy(input,Inc), finish all children depth first in the fixed order, release its sources/environments, and prune reference fans. This produces an unshared expression tree.
2. **Search.** Starting at the root, perform depth-first preorder using finite enter/return marks. At each syntax position test beta, then eta. Include every domain annotation and every B-index in the traversal.
3. **Contract.** If a test succeeds, apply (13) or (14). First finish all induced Sub/Copy/Lookup children in depth-first order. Then drain Erase tasks, splice all Wire nodes, and prune fans. Return to the root and restart Search.
4. **Finish.** If a complete Search finds no redex, run the final canonical copying pass of Section 8, erase its old source and all administrative data, and remove traversal marks.

Marks at a node say only which of its at most two syntax children is next. Following a reference or environment list uses the corresponding finite route marks. These are traversals of the actual graph and its substitution wiring. They do not serialize the expression.

The strategy may revisit syntax after a contraction. It does not enumerate terms or equations. It terminates or contracts a redex after each complete finite traversal.

## 7. Proofs of admissibility, subject reduction, and termination

### 7.1 Administrative steps preserve readback

Equations (9) are the constructor clauses for substitution. Equation (10) is its binder clause. Equation (11) is environment lookup; its Entry-hit uses an inclusion copy, ensuring simultaneous rather than recursive substitution. Sharing, identity wiring, erasure, and traversal have their declared diagonal/identity/discard meanings.

Induction on the pending source expression proves that a completed Sub(e,σ) produces a graph with readback exactly \(R(e)[R(\sigma)]\), modulo fresh binder names. The binder case uses Lift; the variable case uses (11). The same induction for renamings proves Copy's specification.

The partial cases are compositional too: a constructor whose children are pending operations reads as that constructor applied to those operations' readbacks. A pending domain and a lifted body use the same fresh output declaration. At no intermediate step is a stale domain silently attached to an unsubstituted body.

Hence each administrative step preserves its interpreted expression and its substituted typing boundary. Beta changes readback by one beta contraction; eta changes it by one well-typed eta contraction. Source subject reduction therefore gives graph subject reduction at the original fixed boundary. Rewriting inside an annotation uses the source conversion rule; the normalizer need not construct a conversion proof.

### 7.2 Each administrative phase terminates

Initial nested substitutions are processed in dependency order: each source expression and assigned value is administratively resolved before its enclosing substitution starts. Thereafter the constructor rules see ordinary source constructors. For a finite acyclic source, its constructor unfolding is finite. Copy visits that unfolding in structural depth-first order. Each binder adds one Lift entry; each lookup traverses a finite list and finite reference routes. Each emitted constructor has finitely many child tasks, on the corresponding strict source subexpressions.

Substitution visits the finite source unfolding in the same way. An Entry hit launches an identity copy of one finite assigned expression and then returns; it does not substitute into that assigned expression again. Thus even when an assigned term mentions a target variable name, lookup cannot create a recursive substitution loop.

Equivalently, the number of constructor visits in a substitution pass is bounded by the source unfolding size plus the sum of the finite copied-value sizes over its variable leaves. Renaming lookup and route traversal add finite factors. The selected fan rotations strictly decrease the current reader's depth; only finitely many child-reader requests are created by the structural pass. These quantities are used to prove termination, not computed as counters by the normalizer.

Erasure terminates by deleting finite syntax/administrative records and pruning reference routes. Its source acyclicity excludes cyclic producer dependencies; binder backlinks are released, not recursively unfolded. Cleanup waits for children to release their source references, so a retained source cannot be deleted prematurely.

A complete Search visits a finite tree with a fixed finite enter/return schedule. Canonical copying is another terminating Copy pass. Consequently there is no infinite administrative phase between principal contractions.

### 7.3 The entire strategy terminates

After Prepare, every principal contraction projects to a source beta/eta step. An infinite graph run would therefore either have infinitely many principal contractions or an infinite administrative/search phase.

The first would contradict Section 2.1's source strong normalization. The second would contradict Section 7.2. Hence every well-typed input terminates.

A final redex-free Search examines every syntax position, and the local eta test is equivalent to the source eta condition under the phase invariant. The output is therefore fully beta-normal and eta-short, including every annotation.

This proves termination of the specified strategy. It does not need unrestricted rewriting with arbitrary scheduling to terminate.

## 8. Canonical sharing and graph isomorphism

The final constructor graph is an unshared, ordered syntax tree. Internal declarations are allocated once at their binder. The only multiple-reference wiring remaining is declaration-use routing.

Fix its canonical form as follows. Perform one final native Copy(e,Inc), depth first in the fixed syntax order. Each emitted Var is appended to its output declaration's use route in emission order:

- no use: RefEnd;
- one use: a direct route to that Var;
- two or more uses: the right comb with the earlier use on each left branch.

A finite tail mark on each declaration identifies the last leaf. Appending a use changes the empty/singleton case or replaces the last leaf route by one RefFan with that old leaf and the new leaf. Each append is a bounded replacement. Internal declarations and their fan tails are created by binder copying.

At a free boundary declaration, distinct source and destination payload-routing ports keep the original payload uses separate from the emitted uses. Both ports designate that same boundary declaration. The third, retained-boundary-reference route from Section 3.1 is left unchanged. After the old payload source is erased, a fixed local finish rule retains the destination route as the ordinary payload-use route. Existing selected paths are never temporarily cut, and context/type-boundary references are never discarded.

Source graphs and environments are then erased, tail marks are removed, and the root has one fixed completed form. No proof package, arbitrary association of Share nodes, or garbage survives.

Denote the resulting graph of an annotated expression \(e\) by \(C(e)\). Structural induction on the ordered syntax tree gives

\[
C(e)\cong_{\partial}C(e')
\iff e=_\alpha e'.
\tag{15}
\]

In the forward direction, constructor tags and named child ports determine the same syntax tree, while reference paths determine the same binder/free-slot assignment. In the reverse direction, an alpha-correspondence maps binder declarations and Var leaves; the prescribed comb order uniquely extends it over all reference routing.

The final copy is performed by the same native rules as substitution. It neither computes a textual serialization nor hands normalization to another calculus.

Combining Sections 2, 7, and (15),

\[
N(G)=C(\operatorname{nf}(R(G))),
\tag{16}
\]

up to boundary-preserving isomorphism. Equation (2) follows.

The fixed boundary's context/type metadata is retained unchanged on its separate routes. Every annotation belonging to the payload syntax is normalized. Two inputs compared at that boundary have the same boundary data. For a type input, the type itself is the payload and the context alone is the fixed boundary.

## 9. Substitution stability and arbitrary nested binders

For \(\sigma:\Delta\to\Gamma\), use the typed lift

\[
\sigma^+=
\langle\sigma\circ\pi,q\rangle:
\Delta.S[\sigma]\to\Gamma.S.
\tag{17}
\]

The Lift wiring in (10) implements this expression: the fresh declaration is mapped to the fresh declaration, and older assignments are weakened by retaining their endpoints in the enlarged target context.

Thus the readbacks of the graph operations satisfy

\[
\begin{aligned}
(\Pi x:S.T)[\sigma]
 &=\Pi x:S[\sigma].T[\sigma^+],\\
(\lambda x:S.t)[\sigma]
 &=\lambda x:S[\sigma].t[\sigma^+],\\
(fu)[\sigma]&=f[\sigma]\,u[\sigma].
\end{aligned}
\tag{18}
\]

Since \(t\equiv\operatorname{nf}(t)\) and each substitution component is judgmentally equal to its normal form, substitution congruence gives

\[
\operatorname{nf}(t[\sigma])
=
_\alpha
\operatorname{nf}\!\left(\operatorname{nf}(t)[\operatorname{nf}(\sigma)]\right).
\tag{19}
\]

For dependent tuples, normalize components in target-declaration order. The type required for a later component changes by the already established equalities of earlier components; use judgmental conversion. In (19), the right side's initial type \(T[\operatorname{nf}(\sigma)]\) is converted to the common boundary type \(T[\sigma]\). It is not assumed literally identical.

The same argument gives normalized identity/composition laws and stability of abstraction and application. Equations (15)–(16) turn these into graph-isomorphism statements, including (3).

### Identification beneath nested dependent binders

Let

\[
H=\Pi a:A.\Pi b:A.\Pi c:B(a).B(b),
\quad
\Gamma=(x_1:A,x_2:A,h:H),
\quad
\Delta=(u:A,h':H),
\]

and let \(\sigma\) send \(x_1,x_2\) to \(u\), and \(h\) to \(h'\). Then

\[
t=\lambda z:B(x_1).h\,x_1\,x_2\,z
:
\Pi z:B(x_1).B(x_2)
\]

first substitutes to

\[
\lambda z:B(u).h'\,u\,u\,z
:
\Pi z:B(u).B(u).
\tag{20}
\]

The two assignments produce Var leaves terminating at the same free boundary declaration for \(u\). Lift maps \(z\) to a distinct fresh binder declaration. Its type is the substituted domain \(B(u)\), not an unchanged \(B(x_1)\).

Because this construction uses eta-short forms, the normalizer then contracts (20) to

\[
h'\,u\,u:\Pi z:B(u).B(u).
\tag{21}
\]

The intermediate binder is essential for the substitution calculation even though eta removes it in the final canonical form.

For an example with two dependent binders that survive normalization, add
\[
k:\Pi a:A.\Pi b:A.\Pi c:B(a).A
\]
to the source context and \(k'\) to the target, and substitute \(k\mapsto k'\). Define
\[
v=\lambda z:B(x_1).
   \lambda w:B(k\,x_1\,x_2\,z).
   h\,x_1\,x_2\,z.
\]
Its type is
\[
\Pi z:B(x_1).\Pi w:B(k\,x_1\,x_2\,z).B(x_2).
\]
The normal substituted graph reads
\[
\lambda z:B(u).
 \lambda w:B(k'\,u\,u\,z).
 h'\,u\,u\,z
:
\Pi z:B(u).\Pi w:B(k'\,u\,u\,z).B(u).
\tag{22}
\]
The inner domain depends on the outer \(z\). The body identifies \(x_1,x_2\) below both binders. The declarations for \(u,z,w\) are distinct, and there is no use of \(w\). Each use of \(z\) refers to the outer abstraction's declaration; both references replacing \(x_1,x_2\) refer to the one declaration of \(u\). Neither abstraction has the eta pattern: the outer body is an abstraction, and the inner body's final argument is \(z\), not \(w\).

Every additional binder introduces one more application of the same rule (10). Nothing in the grammar, locality bound, termination proof, or canonical-form theorem has a depth parameter.

## 10. What the cited starting points do and do not supply

Lamping [3] supplies an untyped local sharing-reduction method. This construction does not claim optimal sharing and does not require that method. Its additional requirements are handled by complete copying, explicit dependent binder lifting, typed eta contraction, and the final canonical reference routing.

Abel–Coquand–Dybjer [4] prove normalization-based decision of typed equality for a richer dependent theory. Their reflection/reification treatment is another way to obtain canonical forms, but its existence alone does not establish bounded port-graph substitution or a canonical sharing graph. Here the source normalization/uniqueness theorem and the native local refinement have been supplied separately.

The result is a normalizing strategy and canonical graph theorem for the full specified fragment. It is not merely a resource estimate, a fixed-depth example, or another proof-certificate construction.

## Appendix A. Why the LF theorem's hypotheses apply

Geuvers's theorem assumes a functional, normalizing beta-eta PTS. The relevant LF specification is

\[
\mathcal S=\{\mathsf{Type},\mathsf{Kind}\},\qquad
\mathcal A=\{(\mathsf{Type},\mathsf{Kind})\},
\]
\[
\mathcal R=
\{(\mathsf{Type},\mathsf{Type},\mathsf{Type}),
  (\mathsf{Type},\mathsf{Kind},\mathsf{Kind})\}.
\tag{23}
\]

It is functional: an input sort, or pair of input sorts, determines at most one output sort. Normalization of the restricted grammar alone would not establish normalization of this entire PTS. Here is the necessary extension of (5).

Stratify full LF expressions as objects \(t:S\), families \(F:K\), and kinds \(K\). Family syntax additionally permits family variables, family application to objects, and family abstraction over objects. Define

\[
\begin{aligned}
\operatorname{sh}(a)&=o
 &&\text{for a free family variable},\\
\operatorname{sh}(F\,t)&=\operatorname{sh}(F),\\
\operatorname{sh}(\lambda x:S.F)&=\operatorname{sh}(F),\\
\operatorname{sh}(\Pi x:S.T)
 &=\operatorname{sh}(S)\to\operatorname{sh}(T),\\
\kappa(\mathsf{Type})&=\mathsf{ty},\\
\kappa(\Pi x:S.K)&=\operatorname{sh}(S)\to\kappa(K).
\end{aligned}
\tag{24}
\]

There is no Kind-domain product rule in (23). Consequently every beta contraction substitutes an object variable, never a family variable. Such substitution preserves (24).

One must also justify shape preservation in a conversion rule whose equality is raw beta-eta convertibility. Using the desired typed confluence theorem here would be circular. Instead use the following auxiliary untyped interpretation \(I\), for a fixed LF context:

- Send a free family variable of kind arity \(n\) to \(\lambda z_1\ldots z_n.\mathsf{o}\).
- Preserve application and every variable not assigned by the free-family-variable clause, including variables appearing only in raw intermediate expressions.
- Erase abstraction domains.
- Send Type and Kind to two distinct fresh inert symbols \(\mathsf{k}\) and \(\mathsf{k'}\), making the interpretation total on raw PTS syntax.
- Send \(\Pi x:S.T\), at either family or kind level, to
  \[
  \mathsf{arr}\ I(S)\bigl((\lambda x.I(T))\,\mathsf{star}\bigr).
  \tag{25}
  \]

Here \(\mathsf{o},\mathsf{k},\mathsf{arr},\mathsf{star}\) are distinct untyped inert symbols. Interpret bound variables with ordinary capture avoidance; the assignments above are assignments to free context variables.

The interpretation preserves raw beta-eta conversion. By simultaneous induction on the LF derivations, a family of kind arity \(n\) has an \(I\)-image that beta-reduces to the curried finite constructor tree of its shape; a kind reduces to the finite constructor tree corresponding to \(\kappa\). Object arguments are discarded by those curried functions, so this calculation does not assume object normalization. In a conversion case, the induction hypotheses provide the finite normal constructor trees for both kinds/types. Untyped beta-eta confluence forces those trees to agree. This proves the needed shape and kind-shape invariance independently of typed confluence.

Now extend \(E\) from (5):

- A family variable of kind \(K\) becomes a simply typed variable of type \(\kappa(K)\).
- Family application is translated as application.
- Family abstraction uses the same annotation-retaining wrapper as object abstraction.
- Family Pi and kind Pi use \(p_{\operatorname{sh}(S)}E(S)(\lambda x.E(T))\), with the appropriate family/kind body.
- Type, as a kind, becomes an inert term of type \(\mathsf{ty}\).

Typing induction, including the conversion case justified above, gives
\[
E(t):\operatorname{sh}(S),\qquad
E(F):\kappa(K),\qquad
E(K):\mathsf{ty}.
\]
Every full-LF beta/eta step, including annotation and kind steps, produces a nonempty simply typed beta-eta reduction exactly as in Section 2.1. This simulation does not assume source eta subject reduction: the raw stratified LF grammar is closed under these contractions, and its shapes are syntactically invariant under object substitution. Translate the initially well-typed expression once and simulate the entire proposed source reduction; target subject reduction and strong normalization suffice. This proves strong normalization of the beta-eta system (23), satisfying Geuvers's normalization hypothesis before its eta-subject-reduction theorem is invoked.

Finally, his annotated normal-form theorem applies at the prefix (6). Our source is contraction-closed, so its normal forms are precisely the images of the source normal forms used in (7). The typed equality correspondence supplies the requested judgmental, rather than untyped, equality.

## Appendix B. Obligation audit

| Requirement | Construction or proof |
|---|---|
| Finite native grammar | Sections 3–4; all auxiliary data have wiring/substitution readback. |
| Single input; no equality certificate | Search and reduction use the input graph's constructors and incidence. |
| No general checker, tape, history, or external normalization | Only interpreted expression, environment, fan, erasure, and traversal data are created. |
| Substitution by gluing | Section 4.1 and readback rule (8). |
| Uniformly bounded local moves | Finite constructor/routing templates, Section 4.5. |
| Effective selection | Section 6's deterministic traversal and phase discipline. |
| Subject reduction | Sections 2.2 and 7.1, including partial binder substitutions. |
| Termination for every typed input | Annotation-sensitive source proof plus terminating administrative phases, Sections 2.1 and 7. |
| Canonical sharing | Unshared constructor data; preorder right-comb declaration routing, Section 8. |
| Complete eta treatment | Typed short reduction with the exact sole-use condition, Section 5.2. |
| Equality iff boundary-preserving isomorphism | Equations (7), (15), and (16). |
| Stability under dependent substitution | Equations (17)–(19), with the required index conversion. |
| Merged free variables below nested binders | Equations (20)–(22), using the same Lift rule at every depth. |

## References

[1] Felix Joachimski and Ralph Matthes. *Short proofs of normalization for the simply-typed lambda-calculus, permutative conversions and Gödel's T*. Archive for Mathematical Logic 42 (2003), 59–87. [Author PDF](https://www.irit.fr/~Ralph.Matthes/papers/sn02.pdf), [DOI](https://doi.org/10.1007/s00153-002-0156-9). Sections 3.5–4 establish simply typed beta-eta strong normalization. The author's erratum concerns later permutative-conversion lemmas, not these sections.

[2] Herman Geuvers. *The Church-Rosser Property for beta-eta-reduction in Typed lambda-Calculi*. LICS 1992, 453–460. [Author PDF](https://www.cs.ru.nl/~herman/PUBS/LICS92_CRbh.pdf). The exact source-level results used are Theorem 3.6, Proposition 3.11, Lemma 3.15, Theorem 3.16, and the typed-equality comparison in Section 2.2.

[3] John Lamping. *An Algorithm for Optimal Lambda Calculus Reduction*. POPL 1990, 16–30. [DOI](https://doi.org/10.1145/96709.96711). Cited as the local-sharing starting point named by the request, not as a theorem about the dependent graph calculus constructed here.

[4] Andreas Abel, Thierry Coquand, and Peter Dybjer. *Normalization by Evaluation for Martin-Löf Type Theory with Typed Equality Judgements*. LICS 2007, 3–12. [Author PDF](https://www.cse.chalmers.se/~peterd/papers/NbeMLTTEqualityJudgements.pdf), [DOI](https://doi.org/10.1109/LICS.2007.33). Its typed normalization theorem is relevant prior work; the port-graph refinement and short-form strategy here are proved independently.

**Outstanding obligations for the specified class: none.**

