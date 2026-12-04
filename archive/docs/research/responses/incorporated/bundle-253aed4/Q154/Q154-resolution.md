# Q154 · Deriving the identity of a reusable selection

## Resolution

The promised uses determine a quotient of native producing records. They do not, by themselves, determine a drawing primitive, a canonical native name, a pane count, or an extra-storage requirement.

This report gives:

1. A construction from native records, native operations, observations, and admitted transfers. No intermediate quotient, equality on it, or candidate new marks is input.
2. A terminating finite algorithm that derives the quotient, the entire producing-record correspondence, descended operations, and a native separating context for every rejected identification.
3. A criterion for when existing native names suffice, including the distinction between one name per denotation and multiple names with computable equality.
4. Uniform proofs for arbitrary sets of interchangeable atoms and finite-dimensional affine spaces, together with an additional field example where an existing kind suffices.
5. A construction of joint dependencies from native selection programs, with counterexamples to reading separately valid views as one jointly valid view.
6. An impossibility result for unrestricted effective symbolic inputs. Exact semantics alone cannot guarantee a decision procedure.

The finite algorithm and the examples are implemented in the accompanying Python files. The infinite-family conclusions follow from the proofs below, not from extrapolating the finite tests. The implementation is a reference construction and verifier; it does not claim optimal computation, storage, or human reading performance.

## 1. Input and the question being decided

### 1.1 Native data and allowed uses

For each source model $M$, specify the following.

- **Native production.** The legal native selection and construction procedures, their inputs, and their exact semantics. A producing record records the inputs and any actual choices that the promised uses may inspect. Different procedures can be tagged alternatives in one disjoint union of native records.
- **Future use.** The native operations, questions, possible failures, and outputs that a saved selection must support, with their argument types. State whether an operation may retain another selection, duplicate a reference, or request another native value.
- **Transfers.** The admitted changes of description or model, with their actions on native inputs, operations, and outputs.
- **Resources.** Which native references remain live, what may be stored or recomputed, the available equality and arithmetic procedures, and any limits on time, space, program size, or the number of live selections.
- **Auxiliary choices.** Which orders, enumerations, origins, coordinate frames, or session names may be chosen; how long they persist; and how they transfer.

A source's native programming semantics already says whether two instructions read the same variable or make two independent selections. That is input about the actual process, not a supplied equality on a hypothetical bookmark kind. Section 4 derives the corresponding relation on several bookmarks.

The baseline contract for the atom and affine controls permits persistent references to the selected native values, finite tuples of those references, exact native tests, and any finite sequence of the stated uses. It supplies no order on the atoms and no origin or basis for the affine space. All transfers act on every live native reference together. The controls have no imposed storage or operation-count bound. Exact Boolean case analysis and finite reference records are allowed. Additional contracts are considered explicitly in Section 8.

### 1.2 Exact decision hypotheses

The main executable theorem applies when:

1. There are finitely many explicitly enumerated native sorts, including the native producing-record sorts.
2. The promised interface has finitely many deterministic operations with total, exact finite tables.
3. A specified set of observable result sorts has literal equality as its observation. A finite observation map can instead be made an operation into such a sort.
4. Every value admitted as a parameter is selectable and may be retained, and all well-typed combinations of those parameters are legal.
5. Future programs are closed under arbitrary finite substitution and permitted reference reuse. Any remaining execution budget is part of the native state; a script-length cutoff by itself does not give the congruence theorem.
6. Admitted transfers followed by uses in the destination model belong to the future programs. For a finite catalogue of finite models, add each transfer as a typed operation before deriving equality.

Partial operations must expose definedness and failure. One may totalize them with a tagged failure result and an observable status; silently dropping the failed rows is incorrect. If legality, consumable resources, or session state depends on the other live selections, use complete legal configurations as the native states instead of assuming condition 4. A finite, effectively enumerable configuration set together with finite effective transition and observation tables restores the finite decision theorem; an unbounded probe family does not. Unbounded configurations require a separate uniform argument. A finite underlying subject does not make its unrestricted producer histories finite; those histories require an exact finite operational presentation or a structural certificate.

For a finite **nondeterministic** interface, first specify what the reader can observe: an actual retained outcome, existence of a continuation, all continuations, probabilities, or another exact interpretation. These are different tasks. With finitely many configurations and Boolean questions with `may`/`must` successor queries, partition refinement by observations and successor-block sets gives the corresponding finite decision. Our executable implements the deterministic algebraic case; it does not silently identify branching semantics with deterministic trace semantics.

Deciding whether a code meets an additional machine or cost contract also requires an effective description of that contract. Finite name sets with arbitrary table access admit finite search. A bounded native program grammar, bounded storage, and a finite machine semantics admit bounded synthesis. Neither assumption supplies a family of candidate new mathematical kinds: the quotient is derived first. Arbitrary unbounded program synthesis is not claimed decidable.

## 2. Identity from future use

### 2.1 Contextual equality

Let $R_s(M)$ be the native values of sort $s$; some of these sorts are designated producing-record sorts. A context $C[-;\bar a]$ is a legal finite future program with a native value of sort $s$ as a distinguished input and other still-live native parameters $\bar a$, ending in an observable output. It may include any promised transfer and subsequent uses in the destination model. The same parameters are used on both sides of a comparison. Define

\[
r\equiv_s r'
\quad\Longleftrightarrow\quad
\forall C,\bar a\; C[r;\bar a]=C[r';\bar a].                 \tag{1}
\]

All permitted outputs, definedness questions, and resource failures belong in this test. Native operations that the builder can perform on raw producer inputs are not automatically promised operations on the saved bookmark; otherwise exposing a record's first coordinate would already change the membership-only task. Unpromised questions do not. In particular, revealing the first producer step or the original endpoints is not automatically a future use of an unordered selection or a direction.

Set

\[
Q_s(M)=R_s(M)/{\equiv_s},\qquad q_s(r)=[r].                \tag{2}
\]

This derives the selectable kind. Its native production rule is: perform the original construction and bookmark the resulting class. A concrete implementation need not construct a set of all equivalent records; retaining one record and implementing (1) suffices when that equality is effective.

### 2.2 Substitution theorem

**Theorem 1.** Under the rectangular deterministic contract of Section 1.2, the relations $\equiv_s$ form the largest congruence that preserves all observable outputs. Therefore every promised operation descends to the quotients, and every finite program can reuse any finite number of quotient selections.

**Proof.** Reflexivity, symmetry, and transitivity follow from equality of all contextual answers. Let $f$ be a primitive operation and change one argument from $r$ to $r'$ with $r\equiv r'$, fixing its other arguments. If a context distinguished the two outputs of $f$, composing that context with this application of $f$ would distinguish $r,r'$. Thus the two outputs are equivalent. Change multiple equivalent arguments one at a time. This proves that

\[
\bar f([r_1],\ldots,[r_k])=[f(r_1,\ldots,r_k)]            \tag{3}
\]

is independent of all chosen records. Induction over a future program proves preservation of its result. Repeated uses of the same input cause no problem: the argument applies to each argument position, and the completed induction applies to repeated variables. Conversely, every observation-preserving congruence preserves all contexts by the same induction, so it is a subrelation of (1). ∎

The theorem is the abstract contextual-quotient baseline, with the parameter and joint-substitution obligations made explicit. It is not a claim that contextual quotienting is a new principle. Section 3 supplies the effective construction missing from an appeal to “all future contexts.”

### 2.3 What another implementation must preserve

Fix the common accessible side information. Let $h(r)\in D$ include every retained state depending on $r$ that later readers can access, including tables, history references, and session state. Suppose exact readers recover every promised future answer. Then

\[
h(r)=h(r')\Longrightarrow r\equiv r'.                    \tag{4}
\]

Otherwise a separating context would demand two different answers from the same retained state. Consequently there is a well-defined surjection

\[
\operatorname{im}(h)\longrightarrow Q_s,\qquad h(r)\mapsto[r].
\]

An implementation may retain more distinctions than the task requires. It has exactly the derived identity when its own semantic equality has kernel $\equiv_s$. This is the precise sense in which (2) is minimal; it is not a claim about shortest code or fewest pixels.

### 2.4 The correspondence to producing records

The complete correspondence is the relation

\[
\operatorname{Produces}_s(r,u)\quad\Longleftrightarrow\quad q_s(r)=u. \tag{5}
\]

If native producer channels $p_j:D_j\to R_s$ have the same promised interface, their full correspondence is $\{(j,d,u):q_s(p_j(d))=u\}$. Alternatively use their tagged input records as one disjoint native record sort; tags affect equality only if a promised use observes them. The relation (5) is functional from a record to a bookmark and can be many-valued in the reverse direction. A finite implementation returns each complete fibre $q_s^{-1}(u)$. A symbolic implementation must provide an exact description or an appropriate enumerator for that fibre.

The **actual earlier record** is additional provenance. It is recovered only if retained or uniquely determined. Choosing an arbitrary member of (5) does not recover it. If actual provenance becomes a promised question, rerun the identity construction with that question included.

### 2.5 Transfers and equality are different relations

For an isomorphism $g:M\to N$ preserving the declared interface, transport the entire context and all parameters. Equation (1) gives

\[
r\equiv_M r'\iff gr\equiv_N gr',\qquad
Q_s(g)([r])=[gr].                                       \tag{6}
\]

The forward implication uses the inverse image of any context in $N$; the reverse uses $g^{-1}$. Composition and identities follow from the same facts for native data. Thus the construction respects harmless re-descriptions.

For a noninvertible model transfer $t$, the required condition is explicit:

\[
r\equiv_M r'\Longrightarrow t(r)\equiv_N t(r').          \tag{7}
\]

When transfers are already operations in the full context language, (7) follows by composing any target separator with $t$. Check the commuting operation equations and required output translations as well. If separate native-only derivations violate (7), pull back a target separating context and refine the source equality, or run refinement on the combined model catalogue. Such a failure rejects that proposed quotient, not the existence of a finer transfer-compatible one. Faithful transfer additionally requires reflection of task equality. Native homomorphism alone need not supply the context-lifting property used in (6).

Do **not** replace (1) by equality of symmetry orbits. All unordered pairs of a fixed set are in one permutation orbit; distinct pairs still give different membership answers to the same live atom. Equivariance transfers a selection and its probes together. Identity compares the same probes.

## 3. A finite algorithm with separating native questions

### 3.1 Derive partitions rather than enumerate guessed kinds

Initially put each observable value in a separate block and all values of each unobserved sort in one block. An elementary translation is a primitive operation with one argument position open and all other positions filled by native parameters:

\[
t(x)=f(a_1,\ldots,a_{i-1},x,a_{i+1},\ldots,a_k).
\]

Let $P^j_s(x)$ denote the block of $x$ after round $j$. Refine using the finite signature

\[
\operatorname{sig}^{j+1}_s(x)=
\left(P^j_s(x),\big(P^j_{\operatorname{out}(t)}(t(x))\big)_{t:s\to-}\right).
                                                               \tag{8}
\]

Values receive the same new block exactly when these signatures agree. Stop when all partitions stop changing. Numerical block identifiers are temporary enumeration indices, not equivariant native names.

**Theorem 2.** This algorithm terminates and computes (1). Each rejected identification has an effectively constructed native separating context.

**Proof.** Partitions only split. If $N_s=|R_s|$, there are at most

\[
\sum_{s\text{ unobserved}}\max(0,N_s-1)
\]

strict rounds. At termination, equivalent inputs remain equivalent under every elementary translation; changing argument positions sequentially proves congruence for every operation. Observable values remain distinct, so Theorem 1 makes the terminal relation a subrelation of contextual equality. Conversely, an observation-preserving congruence is never split: this follows inductively from every coordinate of (8). Apply that fact to contextual equality.

For a separating context, find the first round in which $x,y$ split. At round zero, the observable identity context separates them. At a later round, some $t(x),t(y)$ had already split. Recursively obtain a context $D$ separating those outputs and return $D[t(-)]$. The round strictly decreases, so this construction terminates. ∎

The finite algorithm therefore decides a proposed equivalence by testing whether every proposed related pair lies in the derived partition. A rejected pair comes with a native experiment. It also tabulates (3) and (5). The quotient and these correspondences are outputs, not supplied semantic labels.

### 3.2 Cost and scope

Let $L_s$ be the number of elementary translations with input sort $s$, and let $N=\sum_sN_s$. One direct refinement round evaluates $\sum_sN_sL_s$ table coordinates. Using exact signature grouping gives a polynomial bound in the explicitly expanded finite tables, with sorting or dictionary overhead depending on the implementation. The number of raw records, configurations, and expanded tables can itself be exponential in a compact source description. No polynomial bound in that compact description is claimed.

Finite probe profiles alone are sufficient only after proving that they are stable under every promised operation. Equation (8) performs that check. For example, a four-position source with `advance i = min(i+1,3)` and `alarm i = (i=3)` initially hides the distinction between 0 and 1. The implementation derives

```text
alarm(advance(advance(?Clock)))
```

whose answers are false at 0 and true at 1. This example needs three strict refinement rounds from the initial partition.

### 3.3 Finite certificates for growing families

A finite collection of instance computations does not prove a uniform symbolic claim for a growing family. A uniform generator of finite tables followed by Theorem 2 does decide each generated finite instance; directly infinite sources need an additional certificate. A usable certificate supplies effective relations $E_s$ on every native sort used by the interface and proves:

1. Each $E_s$ is an equivalence, and $E_s$ is literal equality on observable sorts.
2. Every promised primitive respects this family in every argument position, including legality and retained state.
3. Whenever $r\not E_s r'$, a native context can be constructed that distinguishes them.
4. The promised transfers preserve the corresponding relations and the operation equations.

Write $E$ for this family in the following two inclusions.

Items 1–2 give $E\subseteq\equiv$ by induction over all programs. Item 3 gives $\equiv\subseteq E$. Item 4 supplies transport. This is a stopping argument for every finite script and every finite number of selections. Sections 5–7 give such certificates without assuming their quotient identities as input.

## 4. Deriving what joint reuse must expose

### 4.1 Obtain the legal tuples from native programs

Translate a native selection program into its exact relation on live variables:

- A fresh independent selection introduces its native choice relation.
- Reusing a variable uses that same value; copying a reference imposes the diagonal relation $x=y$.
- A deterministic construction imposes its graph $z=f(\bar x)$.
- A guard intersects with the set on which its native predicate is true.
- Sequential composition joins on the variables that the program retains, then existentially quantifies only variables that are actually forgotten.

Thus the legal relation $H_\Gamma$ on live native values is derived from producer semantics and variable identity. It is not supplied as a guessed relation between new marks. When the program identifies an actual earlier record, that record variable remains in $H_\Gamma$.

In the freely reusable case, apply the quotient maps to the whole tuple:

\[
\widehat H_\Gamma=(\prod_i q_i)(H_\Gamma).                \tag{9}
\]

Retain this relation whenever a reader reasons about possible compatible selections. Replacing it by the product of its coordinate projections introduces exactly the tuples in

\[
\prod_i\operatorname{pr}_i(\widehat H_\Gamma)
\;\setminus\;\widehat H_\Gamma.                          \tag{10}
\]

For environment-dependent legality, derive contextual equality $\equiv_\Gamma$ on complete legal configurations $H_\Gamma$. For proposed separate summaries define the raw summary map $m_0:H_\Gamma\to\prod_iQ_i$. Its exact adequacy test is

\[
\ker(m_0)\subseteq\equiv_\Gamma.
\]

Its image specifies the compatible summary tuples. Its fibres state exactly which native joint states the summaries fail to distinguish.

If each $Q_i$ is itself the contextual quotient after a permitted command forgetting the other selections, composing future contexts with that command proves that $m_0$ descends to $m:Q_\Gamma\to\prod_iQ_i$. In this case noninjectivity loses a joint distinction, while nonsurjectivity requires a compatibility restriction. An arbitrary finer summary need not descend from $Q_\Gamma$ and can still be valid: retaining extra native distinctions is allowed by Section 2.3. Thus failure to descend rejects only a claim to depend exclusively on minimal task identity.

A concrete example separates these cases. A source initially selects one or two atoms. Subsequent commands may forget an atom and test equality of the two retained atoms, but may not introduce a fresh external atom or reveal an atom's name. One retained atom has just one contextual class. Two retained atoms have two classes, distinguished by whether their values agree. Both $(a,a)$ and $(a,b)$, with $a\ne b$, map to the same pair of one-atom classes, while the native equality query separates them. The needed dependency is precisely equality between the live references. Retaining those references implements it; replacing both with the single isolated-atom class loses it. If fresh externally named probes become available, the one-atom quotient changes, as the full context definition requires.

### 4.2 A criterion for an interpreted figure

Let $v(z)$ be exactly the information available to a reader from a figure depicting native configuration $z$, including accessible selection references. The figure determines every promised answer precisely when

\[
v(z)=v(z')\Longrightarrow z\equiv_\Gamma z'.             \tag{11}
\]

This is information sufficiency. Actual use additionally requires permitted observation readers and updates whose results commute with the native operations and meet the resource contract. For a finite reachable image with unrestricted exact table lookup, (11) supplies those observation tables; with a restricted reader language or budget, the readers must be supplied and checked separately. Information sufficiency alone does not prove computational sufficiency.

If a figure is interpreted by a decoding relation, require both actual-state soundness $z\in\operatorname{decode}(v(z))$ and that each reachable decoding fibre lie in one contextual-equivalence class. Each reachable figure must have a nonempty fibre. These conditions prevent an empty or incorrect decoder from satisfying the condition vacuously.

For finite data, an automatic exact figure can display the derived quotient values and the native incidence or operation tables needed by the reader. Tuple positions must be distinguished; equality of native references must remain identifiable. This is an interpreted finite relational drawing. The semantic theorem does not choose optimal spatial coordinates, certify visual discrimination at arbitrary resolution, or eliminate lookup costs. When (11) fails on finite tables, Theorem 2 returns a native separating question.

### 4.3 Separately valid views can be jointly false

Take four atoms $a,b,c,d$ and two bookmarks

\[
S=\{a,b\},\qquad T=\{a,c\}.
\]

An independent redrawing of the second mark may show $\{c,d\}$, while the first remains $\{a,b\}$. Each isolated pair is a valid renamed view. No **single** renaming produces the displayed pair of pairs: the source intersection has size one and the displayed intersection has size zero. The native experiment “select the common atom $a$, then ask membership in both bookmarks” succeeds in the source. A finite search for a common member fails in the incorrect joint display.

The actual dependency is one common interpretation of the atom references. The set of permitted transport pairs is

\[
\{(gS,gT):g\in\operatorname{Sym}(A)\},
\]

not the independently chosen product

\[
\{gS:g\in G\}\times\{hT:h\in G\}.
\]

One common transport, explicit cross-mark atom identities, or native references with a decoder repairs the reading. This is a failure of independently chosen view frames, not of choosing different native records within the same contextual class; Theorem 1 proves the latter safe. No second pane follows from this argument.

Even pairwise intersection counts can lose a joint distinction. The three pairs

\[
(\{a,b\},\{b,c\},\{a,c\})
\quad\text{and}\quad
(\{d,a\},\{d,b\},\{d,c\})
\]

have pairwise intersection sizes $(1,1,1)$, while the triple intersections have sizes zero and one. The distinguishing operation is a native search for an atom satisfying all three membership tests. This extended task permits finite source search; a restricted one-query contract need not permit it.

### 4.4 Complete joint data for arbitrary finite families

For native finite-subset selection by distinct clicks, the same membership argument used below derives set equality. For $m$ such selections $S_1,\ldots,S_m\subseteq A$, define

\[
A_J=\{a\in A:\{i:a\in S_i\}=J\},\qquad n_J=|A_J|,
\quad J\subseteq\{1,\ldots,m\}.                          \tag{12}
\]

Two such configurations on finite, equally large atom sets are related by one simultaneous renaming if and only if all $n_J$ agree. Necessity follows because a renaming preserves each membership pattern. For sufficiency, choose a bijection between the two finite $A_J$'s for each $J$; their disjoint union is the required renaming. No canonical choice of these bijections is asserted.

If native atom identities remain queryable, retain the membership rows **indexed by those native identities**. Counts $n_J$ alone forget which live atom realizes a row. Equation (12) is a complete invariant only for a whole configuration considered up to simultaneous renaming. Pinned native selections must also be transported or explicitly identified.

There is no fixed arity of independently renaming-invariant marginal summaries that suffices for all growing families of finite subsets. This statement concerns marginal membership-pattern counts or isomorphism types; it does not exclude complete unary membership rows indexed by one common set of native atom identities. For $m>k$, compare the sets of even-parity and odd-parity bit strings of length $m$. Each has $2^{m-1}$ atoms; selection $i$ means bit $i$ is one. For any $t<m$ coordinates and any assigned bits, both sources have exactly $2^{m-t-1}$ atoms realizing that partial pattern. All marginal data involving at most $k$ selections agree. The full membership patterns have different parity, and the all-one pattern belongs to exactly one source. The query for a common member of all $m$ selections separates them. This proves the growing-family claim; the triangle/star example is its three-selection instance up to renaming.

## 5. Control A: two clicks on interchangeable atoms

Let $A$ have at least four elements. Native records are

\[
R=\{(a,b)\in A^2:a\ne b\}.
\]

The primitive promised use is

\[
\operatorname{member}((a,b),x)=(x=a\lor x=b).
\]

### 5.1 Derived kind, equality, and correspondence

Equality of all membership answers gives

\[
(a,b)\equiv(c,d)
\iff\forall x\;(x=a\lor x=b)\leftrightarrow(x=c\lor x=d)
\iff\{a,b\}=\{c,d\}.                                   \tag{13}
\]

The last equivalence follows in both directions by membership; if the sets differ, an atom in their symmetric difference is a native separating probe. Thus $Q=\binom A2$, derived from the uses, and

\[
q^{-1}(\{a,b\})=\{(a,b),(b,a)\}.                        \tag{14}
\]

Bookmarks agree in every membership query exactly when

\[
\operatorname{same}((a,b),(c,d))=
(a=c\land b=d)\lor(a=d\land b=c).                        \tag{15}
\]

This finite test implements the universal comparison without enumerating $A$, even when $A$ is infinite. Boolean combinations of membership, (15), and reuse with other selected atoms respect (13); Theorem 1 validates every finite program generated by them.

### 5.2 Exactly what the symmetry obstruction excludes

Write $G=\operatorname{Sym}(A)$ and $P=\{a,b\}$. Its stabilizer exchanges $a,b$ and permutes $A\setminus P$. Every atom is moved by some element of that stabilizer: use the exchange for a member of $P$, or exchange two complement atoms for an atom outside $P$.

An equivariant map $c:Q\to A^j$, $j>0$, would have to assign $P$ a tuple fixed by every element of its stabilizer. Fixing an ordered tuple fixes each coordinate, but no atom satisfies that condition. Hence **there is no such map at all**. The one empty tuple cannot injectively name the different pairs. Variable-length tuples do not help: transitivity forces one length on all pairs, reducing to these cases.

This is not an obstruction to retaining the actual clicked tuple. The map $R\to R$ that retains it is equivariant and supplies two possible names for each denotation, compared by (15). It is not a function $Q\to R$. An unordered two-element selection is another working implementation.

The boundary matters: for three atoms, the excluded atom is a unique equivariant native name for a pair; for two atoms, the sole pair admits the empty name. The stated obstruction is correct for at least four atoms, including infinite sets.

### 5.3 A changed purpose

There are two readings of “recall the first click”; both are determined exactly.

| Promised future uses | Derived equality on $(a,b)$ | Resulting kind |
|---|---|---|
| Membership and agreement of membership answers | Equality of the two-element sets | Unordered pairs |
| First-click recall replaces membership | Equality of $a$ | Existing native atom sort |
| First-click recall is added to membership | Equality of $a$ and $b$ in order | Ordered distinct pairs |

For the middle row, $(a,b)\mapsto a$ implements the task using an existing kind; its fibre consists of all $(a,x)$ with $x\ne a$. In the last row, the first atom and the set determine the second atom. Swapping the two click positions separates those records by first-click recall.

### 5.4 Order and session enumeration

A native total order permits the code

\[
\{a,b\}\mapsto(\min(a,b),\max(a,b)),
\]

with literal tuple equality. This is natural for order-preserving source transfers.

For a temporary enumeration $e:A\to\{0,\ldots,n-1\}$, sorting is canonical only relative to $e$. Transporting the choice means $g\cdot e=e\circ g^{-1}$; then

\[
\operatorname{sort}_{g\cdot e}(gP)=g\operatorname{sort}_e(P).       \tag{16}
\]

If the enumeration is held fixed, only its stabilizer remains an allowed symmetry; for a finite full enumeration that subgroup is trivial. Across two enumerations, numeric references require the rebasing map $e_2\circ e_1^{-1}$. Naked numeric codes without a decoder cannot support later native membership questions. If actual atom references were stored, losing the old enumeration still permits (15); what is lost is the claim that literal tuple equality remains canonical across sessions.

### 5.5 Native reader transcript and interpreted figure

Use four current native atom labels $a,b,c,d$. They are labels for this transcript, not canonical labels of the unordered source.

```text
click a; click b; save S       -- producing record (a,b)
click b; click a; save S'      -- distinct producing record (b,a)
same S S'                     -- true, by native equality tests (15)
click c; click a; save T       -- producing record (c,a)
select b; member S b           -- true
member T b                    -- false
same S T                      -- false; b is a separating native probe
select a; member S a; member T a -- true, true
```

The accompanying `q154-figure.svg` draws the exact atom-to-bookmark membership relation. A line from a native atom to a bookmark means that the native membership test is true. The same atom reference is used wherever its label is reused. A fresh comparison is recovered in the source by (15); a common-member search returns the native atom $a$. The graph's layout supplies no extra equality or geometric predicate.

## 6. Control B: affine points and parallelism

Let $P$ be an affine space for a vector space $V$ over a field $F$, with dimension at least two. Native data are two distinct points. The source's exact nonzero-segment parallelism includes opposite orientations. The promised use of $r=(p,q)$ against $s=(u,v)$ is

\[
\operatorname{parallel}(r,s)
\iff F(q-p)=F(v-u).                                     \tag{17}
\]

The affine notation specifies semantics; the reader may use a native parallelism test without choosing coordinates.

### 6.1 Derivation and effective equality

If two segments have the same one-dimensional displacement subspace, they give the same answer against every probe. If they have different subspaces, use the first segment itself as the probe: it is parallel to itself and not to the second. Therefore

\[
(p,q)\equiv(u,v)\iff F(q-p)=F(v-u),
\qquad Q=\mathbf P(V).                                 \tag{18}
\]

The producing-record relation is exactly

\[
q^{-1}(L)=\{(p,p+w):p\in P,\ w\in L\setminus\{0\}\}.    \tag{19}
\]

This specifies all native producers of the bookmark. It does not select an actual starting point or a scale. Retain any nonzero segment and compare representatives using native parallelism. For computable coordinates over a field with decidable equality, the equality test can check all $2\times2$ minors of the two displacement vectors. If all vanish and both vectors are nonzero, choose an index $i$ with first vector coordinate nonzero; the minor equations give a single nonzero scalar multiple. This proves the test in every finite dimension. In the plane, one determinant suffices.

### 6.2 No canonical tuple of affine points

Every translation fixes every direction. Every nonzero translation moves every affine point. If $c:Q\to P^j$, $j>0$, were equivariant under translations, $c(L)$ would be fixed by a nonzero translation, which is impossible coordinate by coordinate. An empty tuple cannot injectively name the multiple directions.

This excludes a stable point-tuple code with literal equality. It does not exclude the segment-name implementation (18), a drawing of the native source with a retained segment, or a history with the parallelism equality procedure. In dimension one there is just one direction and the empty tuple suffices; in dimension zero there are no nonzero segments.

With an authorized ordered basis, divide a nonzero displacement by its first nonzero coordinate to obtain a normalized vector code. Turning it into affine points also needs an origin. This code is relative to the chosen frame; equation (6) holds when the frame is transported with the source. It is not an equivariant point-tuple code on unpointed affine spaces.

### 6.3 Native reader transcript and changed use

In one rational coordinate description:

```text
select A=(0,0), B=(2,2); save direction delta
select C=(3,1), D=(1,-1)
parallel delta (C,D)  -- true: displacements (2,2) and (-2,-2)
select E=(-1,2), F=(1,2)
parallel delta (E,F)  -- false: determinant 2*0 - 2*2 = -4
```

These are fresh comparisons after the selections were saved. The second portion of the figure records their exact interpretation. Under $z\mapsto Bz+t$, with $B$ invertible, scalar dependence is preserved and reflected, so both answers survive every affine re-description. The source points and the displayed segment endpoints must be transferred together.

If the task is changed over an ordered field to distinguish positive from negative scalar multiples, the derived kind is an oriented ray rather than (18). The segments in the first comparison above then differ. If endpoint recall is added instead, the retained identity must distinguish whichever endpoints that question reveals. Neither refinement is justified by the original unoriented-parallelism task.

## 7. An existing native kind can suffice: field pairs

Independently specify a field $K$, two distinct native scalar clicks, and the same membership task. The algebraic result below holds for every field. An effective implementation requires the declared exact native procedures for addition, subtraction, multiplication, and equality. The membership proof again derives unordered pairs. But here the native arithmetic permits an injective code into the already available scalar-pair type:

\[
c(\{a,b\})=(a+b,ab).                                   \tag{20}
\]

**Proof.** If $(a+b,ab)=(c+d,cd)$, the polynomials

\[
(X-a)(X-b)=X^2-(a+b)X+ab=(X-c)(X-d)
\]

agree. Substituting $c$ gives $(c-a)(c-b)=0$. A field has no zero divisors, so $c=a$ or $c=b$; distinctness and equality of sums determine the other root. Thus the unordered pairs are equal. The converse is immediate. ∎

Membership is computed directly from the existing code:

\[
\operatorname{member}((s,p),x)\iff x^2-sx+p=0.            \tag{21}
\]

The code is equivariant under field isomorphisms, since they preserve addition and multiplication. Recovering a producing ordered pair means finding the two roots and choosing their order; that is unnecessary for (20)–(21). In an arbitrary computable field no root-finding algorithm is assumed. The correspondence is the exact equation $a\ne b,\ a+b=s,\ ab=p$, and a saved native producer gives an available witness. In finite fields enumeration lists the complete fibre.

A canonical code is therefore not the same as a canonical producing representative. The pure-atom no-code theorem has a different source structure and transfer group. Polynomial coefficients are also an established example of coding unordered field selections; see Kamensky [K, §5.2].

**Changed law.** Over the ring $\mathbb Z/6\mathbb Z$, the distinct pairs $\{0,1\}$ and $\{3,4\}$ both have code $(1,0)$. The native probe 0 belongs to the first pair and not the second. The code is now unsound for the unchanged membership task. This is a concrete failed hypothesis, not a failure of contextual quotienting.

The same derivation step has now been applied to independently specified sources: membership of two native atoms, parallelism of native segments, and membership of field scalars. It derives unordered-pair identity in the first and third, and direction identity in the second. Their coding possibilities differ because the native operations and required transfers differ. For a new subject one still has to derive an effective equality, prove primitive congruence and separation, describe producer fibres, and establish the allowed code/reader costs. The common theorem does not invent that subject's mathematics from its name.

## 8. What kind of necessity has actually been proved?

### 8.1 Three distinct implementation questions

| Question | Exact obligation |
|---|---|
| One native name per denotation | A permitted injective code $c:Q\to N$, with literal equality in the existing native name sort $N$ |
| Several native names per denotation | Native names $C$, effective equality $\approx_C$, a producer encoder, and readers/updates respecting that equality, with semantic quotient $C/{\approx_C}\cong Q$ on the reachable names |
| A new drawing primitive | A separately stipulated interface extension, together with its implementation and resource accounting |

If the producer domain is empty there is no bookmark to create. If its quotient is a singleton, no information about which producer ran is required for the stated uses. Otherwise the quotient distinctions must remain accessible by (4). If a permitted existing code and its readers implement them, a change of view suffices. If only multiple names with derived equality are available, the quotient is a newly recognized mathematical kind without being a necessary new primitive.

For the second row, choosing $C=R$ and $\approx_C=\equiv$ works whenever native records may be retained and the derived equality and operations fit the contract. An unordered collection or a tuple with derived equality can therefore implement a recognized mathematical kind without adding a primitive datatype.

A representative section $s:Q\to R$ with $q\circ s=\mathrm{id}$ is yet another condition. A code into some other native type need not be a section; (20) is an example.

### 8.2 A complete finite equivariant name test

Let a finite group $G$ act explicitly on the derived $Q$ and an allowed native name set $N$. Choose representatives $u_i$ of the $Q$-orbits and put $H_i=\operatorname{Stab}(u_i)$.

An equivariant map is determined by choices $n_i\in N$ fixed by $H_i$, through $c(gu_i)=gn_i$. It is injective exactly when

\[
\operatorname{Stab}(n_i)=H_i
\quad\text{and the }n_i\text{ belong to distinct }G\text{-orbits}. \tag{22}
\]

**Proof.** Well-definedness is the subgroup inclusion $H_i\subseteq\operatorname{Stab}(n_i)$. Strict inclusion merges two distinct domain cosets. Equality gives an injection on that orbit. Different domain orbits must have disjoint image orbits, and these conditions are also sufficient. ∎

For finite actions, compute the orbit/stabilizer tables and solve a bipartite matching problem between domain and native-name orbits with conjugate stabilizers. A matching covering all domain orbits is equivalent to (22). Testing each orbit separately is insufficient if two domain orbits compete for one target orbit. For a section, restrict the candidate $n_i$ to the fibre $q^{-1}(u_i)$. The orbit/stabilizer foundations are given in [BKL, §8, Propositions 8.2–8.4].

The name set can be generated from the available native sorts and allowed tuple/collection constructors under a finite resource bound; it need not be a list of proposed new bookmark kinds. This decides equivariant set-theoretic codes in the resulting specified finite name set. If only a restricted native programming language may compute the code, also verify expressibility and cost. Equivariance alone is not a general definability or complexity theorem.

### 8.3 Source drawings, histories, and storage

Under the baseline reference/equality contract, the following alternatives support the promised queries when their listed source access and data formats are available. A finite exhaustive drawing of an infinite source is not assumed:

| Implementation | Information retained | Equality/reading |
|---|---|---|
| Two atom references | One actual click record | Two native equality tests for membership; formula (15) for bookmark equality |
| Unordered pair | The two selected native atoms | Membership and set equality |
| Adequate native source drawing, when available, with selected references | Source access plus the selected record or its highlight/reference state | The same native tests |
| Producer history | The history sufficient to recover the selected native values | Replay followed by the same tests |
| One nonzero affine segment | Its two endpoints | Native parallelism |
| Field coefficient pair | Sum and product | Literal pair equality and (21) |

Every pointer, lookup table, retained history, source query, and auxiliary choice must be charged consistently if a resource comparison is requested. A history replay may cost more than a cache, but no numerical advantage follows without the workload and tariff. Packing all data into one interpreted record can perform the same operations as several linked panes, so this semantic argument gives no pane-count lower bound.

There is a precise conditional storage lower bound. Fix all accessible side information, including the source, and suppose an encoder must save the selected class in a fixed $b$-bit memory, or any charged persistent state space with at most $2^b$ states, with no later access to uncounted producer data. Length metadata and references are charged in this state count. Exact future readers imply that distinct $Q$-classes receive distinct stored states by (4). Hence

\[
b\ge\lceil\log_2|Q|\rceil.                              \tag{23}
\]

For two clicks on $n$ atoms this becomes $\lceil\log_2\binom n2\rceil$. With an available finite enumeration and unbounded computation, ranking pairs attains this bit count relative to that enumeration. The enumeration and any decoder are part of the fixed side information or must be counted. A full-source drawing alone does not record which pair was selected; its highlight or reference state does.

Equation (23) is not an extra-storage bound over an existing implementation that already retains the selection, nor an additive bound for dependent bookmarks. For several bookmarks apply it to the distinguishable legal joint configurations after fixing the same side information. The symmetry proofs establish the absence of a specified canonical name, not a requirement to store more information.

## 9. Boundary: no unrestricted effective procedure

**Theorem 3.** No total algorithm decides contextual identity for all exactly specified computable symbolic interfaces, even if each individual probe terminates and there are only two native producing records.

**Proof.** Given a program $e$, let the records be $r_0,r_1$, let native probes be natural numbers, and define the total computable question

\[
\operatorname{probe}_e(r_0,n)=0,
\qquad
\operatorname{probe}_e(r_1,n)=
\begin{cases}
1&\text{if }e\text{ halts within }n\text{ steps},\\
0&\text{otherwise}.
\end{cases}
\]

Each answer requires only a bounded simulation. The records are contextually equal exactly when $e$ never halts. A decision for their equality would decide the halting problem, which is impossible by the diagonal program that halts exactly when a purported halting decider says it will not halt. ∎

The obstruction is the unbounded computable probe family, not the size of the record set. Even knowing that the eventual quotient is finite does not suffice without an effective bound or certificate. For records $(b,n)\in\{0,1\}\times\mathbb N$, use only the future operations

\[
\operatorname{tick}(b,n)=(b,n+1),\qquad
\operatorname{out}(b,n)=b\land[e\text{ halts within }n\text{ steps}].
\]

The two seeds $(0,0),(1,0)$ are equal exactly when $e$ never halts. If it does not halt the quotient has one class; if it halts at time $t$ it has at most $t+2$ classes, distinguished by the remaining delay until a true output or permanent false output. Raw record equality and coordinate projections are not promised observations in this example. If contexts are effectively enumerable and every evaluation terminates, inequivalence can be searched for by running those contexts until one separates the records. Failure to find one is not a proof of equality. Thus no universal solver can always output the exact contextual equality or an effective minimal quotient from “exact semantics” alone. This reduction directly concerns contextual equality; it does not prove that every separate existence-only question about definability or coding is undecidable. Definability, allowed coding, and resource-optimal synthesis require their own hypotheses.

This negative result does not affect Theorem 2 or the uniform atom/affine/field proofs. Those supply finite closure or structural certificates that settle all their promised uses.

## 10. Relationship to the supplied baselines

- **Contextual quotienting.** Equation (1) settles the abstract identity. The additional work here is to compute it from native operation tables, produce a native witness against each incorrect merge, retain the entire producer relation, derive joint constraints from native programs, and verify a particular figure/reader by (11). The construction is a many-sorted form of the syntactic-state principle; [BKL, §3] gives the deterministic equivariant Myhill–Nerode baseline.
- **Definable quotient sorts and elimination of imaginaries.** When the native record set and derived $E$ are definable, $R/E$ is an imaginary sort. A definable native code is a map $f:R\to N$ with $E(r,r')\iff f(r)=f(r')$. This is the relevant elimination question for this quotient, not necessarily elimination of every imaginary in the source theory. Definability does not by itself provide a terminating equality, decoder, or cost bound. Conversely, an arbitrary contextual equivalence need not be definable. See [SS, Lecture 15].
- **Orbit and stabilizer arguments.** They decide or obstruct natural names once the task quotient has been obtained. They do not identify which quotient the task needs, and they do not exclude multiple names with equality. Section 8.2 states the exact finite test and its restrictions.
- **Q120.** Its summary explicitly supplies the candidate record languages, reader programs, and tariff. Here no candidate intermediate sort or equality is supplied; the native contexts derive them. No claim is made that the resulting quotient chooses a cost-minimal layout.
- **Q128.** Its summary supplies type constructors/rendering primitives and preserves joint execution tuples. The present joint relation is derived from the native producer program and its retained variables before naming the bookmark kinds. Its observation that one packed record can match linked views remains applicable.
- **Q141.** Its summary supplies native relations, the specified binding of selections, and passive access. Here native variable identity and constructor graphs generate the legal tuple relation, while the use congruence determines what record distinctions survive. Its warning about branching versus trace semantics remains applicable; our finite algebra engine has the explicit deterministic scope in Section 1.2.

These comparisons identify what has been derived without claiming a new foundation for quotients, definability, or group actions.

## 11. Reproduction and final scope

The accompanying archive supplies the finite quotient engine, the finite equivariant-code and section decisions, independent control checks, an integration runner, the interpreted SVG, and machine-readable verification results. All programs use Python 3.10 or later and the standard library. Run the complete reproduction with `python3 run_all.py` from the extracted directory. The README gives the APIs and file descriptions.

The completed run passed **27 unit tests** and every integration/control check. The equivariant tests include 64 independent comparisons with exhaustive injective-table enumeration. The generic quotient engine derived four direction classes from 72 native segment records and executed 3,888 native separating contexts for all inequivalent ordered pairs in that model.

| Check | Exact result |
|---|---|
| Membership identity on 4, 5, 6, 7 atoms | 6, 10, 15, 21 classes; two producing click orders per class |
| First-only / membership-and-first on four atoms | 4 / 12 classes |
| Affine spaces over the field with three elements, dimensions 2 and 3 | 4 / 13 direction classes from 72 / 702 segment records |
| Independent segment-pair comparisons in those models | 5,184 / 492,804 exact comparisons |
| Existing scalar-pair codes over fields with 5 and 7 elements | 10 / 21 distinct codes |
| Four atoms with 0, 1, 2, 3 pair bookmarks | 1, 1, 3, 12 simultaneous-renaming classes |
| Required transfer added to a source with no native distinction | One source class refines to two; separator is a target probe after transfer |
| Isolated versus jointly retained unnamed atoms | One isolated class; two joint classes distinguished by native equality |
| Changed ring law and temporary enumeration | Explicit code collision modulo six; exact cross-session rebasing |

The results are recorded in `q154-checks.json` and `verification-results.json`.

### Request coverage

| Request | Result in this report |
|---|---|
| Derive identity without a supplied intermediate sort/equality | Definitions (1)–(2), Theorems 1–2 |
| Create, compare, reuse, and recover native results | Descended operations (3), producer relation (5), native transcripts in §§5–6 |
| Prove a proposed merge or produce a native separator | Stable refinement and recursive witness construction in §3 |
| Give the many-to-one producer correspondence | Equations (14), (19), and the coefficient equations in §7 |
| Distinguish canonical naming, several names, and new primitives | §8, including the complete finite group-action decision |
| Derive actual dependencies of live selections | Native program relations (9)–(10), marginal-quotient example, and common-frame counterexamples in §4 |
| Handle growing families and task/law changes | Uniform certificates, joint pattern theorem, parity family, first-click task, and ring counterexample |
| Check harmless re-description and authorized choices | Transfers (6)–(7), transported enumeration (16), affine and field re-descriptions |
| Compare established baselines and state negative boundaries | §§9–10 |


The tests validate the executable on finite instances. The proofs establish the general results: arbitrary finite scripts by congruence, all atom sets of size at least four by the stabilizer argument, all permitted finite-dimensional affine sources by scalar-dependence and translation arguments, all fields by the factorization argument, and all finite joint-subset families by the membership-pattern argument. Neither tests nor proofs claim that arbitrary symbolic sources are decidable.

Every requested decision is therefore resolved at its appropriate scope: the abstract identity is derived; effective finite equality and separating contexts are constructed; native producer fibres and usable readers are supplied; canonical names are distinguished from quotient implementations; joint graphical reuse has an exact adequacy condition and counterexamples; changes of purpose, law, and description are tested; and the unrestricted decision claim is refuted. No pane, datatype-primitive, or extra-storage necessity is inferred without the additional resource hypothesis that would make it a separate theorem.

## References

- **[BKL]** M. Bojańczyk, B. Klin, S. Lasota. *Automata Theory in Nominal Sets*. Logical Methods in Computer Science 10(3:4), 2014. [Article and full text](https://lmcs.episciences.org/1157), especially §§3 and 8. The standard group-action/contextual baselines are used with the distinct implementation obligations above.
- **[SS]** M. Speirs, notes from T. Scanlon's course. *Math 225A, Lecture 15: Elimination of Imaginaries*, 2013. [Lecture PDF](https://math.berkeley.edu/~scanlon/225af13lectures/20131810Lec15.pdf).
- **[K]** M. Kamensky. *Model Theory of Differential Fields*, §5.2, Example 5.2.3 and Proposition 5.2.4. [Notes PDF](https://mkamensky.github.io/teaching/2022s/model-theory-applied/notes.pdf).
- **[Q120]** [Which auxiliary objects does a task warrant drawing?](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1de9bbe/archive/docs/research/addressed/Q120.md), supplied baseline at commit `1de9bbe`.
- **[Q128]** [Discover collections of related views and carry their witnesses](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1de9bbe/archive/docs/research/addressed/Q128.md), supplied baseline at commit `1de9bbe`.
- **[Q141]** [Deriving gaps in the readings of a diagram family](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1de9bbe/archive/docs/research/addressed/Q141.md), supplied baseline at commit `1de9bbe`.
