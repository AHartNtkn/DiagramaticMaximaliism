# Q173 — Deriving native proof operations and their guards

## Result

There is no algorithm that takes an arbitrary terminating native proof checker and always decides which raw data operations have unconditional sound proof laws. This remains impossible when every native obligation has the same yes/no answer in every instance. There is nevertheless an effective construction under an independently checkable restriction: the native evidence contract must admit **symbolic substitution followed by effective elimination of the conditions already established by the input proofs**.

This restriction is attainable without supplying proof combinators. Two constructions below establish it directly:

1. For finite sequences checked by predicates on individual positions, consecutive positions, and all ordered pairs of positions, partitioning the quantified positions derives the exact conditions on a join. Distinctness produces a cross-intersection test; adjacency alone does not. Singleton and edge pieces, their conditions, and a proof that they generate every accepted sequence are derived from the same contract.
2. For native certificates of linear inequalities, eliminating intermediate inequality coefficients from the defining equations derives matrix multiplication and the associated slack formula. Positivity comes from the native certificate inequalities. Identity, premise selectors, scaling, addition, weakening, and exact generation are then derived.

These are constructions of proof operations from native contracts. They do not take a sound proof-composition law, a list of admissible cuts, a complete stock of proofs, or a translation into a fixed diagram calculus as input. They do use ordinary operations on lists, records, and scalar arithmetic. The distinction between a raw data operation and a sound native proof operation is explicit throughout.

The result does not promise a unique picture or a faster proof search. For the two uses developed here, ordinary native syntax can expose exactly the same operations and information. The graphical view adds a way to inspect the chosen connections, with its display and readback costs charged.

## 1. Specify evidence before deriving rules

Write

\[
K(\Gamma,q,e)
\]

for the native check that evidence value \(e\) proves obligation \(q\) from premises \(\Gamma\). Premise identities, their order when relevant, and all public parameters belong to \(\Gamma\). The specification must also state the following.

| Item | Meaning |
|---|---|
| Native evidence values | The data accepted by \(K\), including exact number encodings, edge identities, and declaration identities when applicable. |
| Evidence equality \(\equiv_{\Gamma,q}\) | The proof changes permitted when two constructions are presented as the same proof. Literal equality is an available policy. Equality of conclusions is a different policy. |
| Required reuse | Any further condition on how input evidence may contribute to output evidence: preservation of an ordered edge trace, provenance, premise multiplicity, or execution order. |
| Reader access | The premises, evidence values, construction recipes, and inspections available to the reader. An unavailable original derivation cannot be used by readback. |
| Native costs | Costs of checking \(K\), testing evidence equality, permitted inspections, arithmetic, and emitting a native proof. |
| Promised use | Which input proofs and fresh requests the interface must support, and whether it must preserve every proof or merely produce some accepted proof of each provable request. |

A presentation or class of models may determine which propositions are true without determining which evidence is acceptable. It must be accompanied by an evidence policy to answer this question. If a formula is proposed as a description of an independently implemented checker, equivalence with that checker is an additional obligation. The constructions below use the displayed formulas as the native definitions; they do not assume that arbitrary program code can be converted to those formulas automatically.

There are two distinct completeness requirements:

\[
\begin{aligned}
\text{obligation completeness: }&
\exists e\,K(\Gamma,q,e)
\Longrightarrow \exists D\,K(\Gamma,q,\operatorname{read}(D));\\
\text{evidence completeness: }&
K(\Gamma,q,e)
\Longrightarrow \exists D\,
\operatorname{read}(D)\equiv_{\Gamma,q}e.
\end{aligned}
\]

Both positive examples below establish evidence completeness for their stated native contracts. Neither uses that result as an input.

### What the general metalanguage already supplies

The host language supplies records, finite lists, indexing, list concatenation, finite iteration, exact scalar arithmetic, and finite acyclic graphs of calls to terminating programs. This already determines how data is copied, indexed, evaluated, and serialized. It does **not** determine whether copying a native proof licenses two uses, whether a join is admissible, whether order can be forgotten, or whether a normalization preserves evidence.

The graphical renderer gives each generated operation one labelled application with ordered argument links. A link denotes a reference to the indicated immutable value or public construction recipe. Repeated use is evaluated with the multiplicities prescribed by the generated operation. The renderer supplies no exchange, deletion, contraction, or deformation equations for native proofs.

## 2. The exact criterion for a visible join

Let \(a\) denote a tuple of proposed input evidence, public premises, and parameters. Let \(A(a)\) say that the inputs satisfy their native contracts. Let \(f\) be a terminating raw data program, possibly partial with a decidable domain. Define

\[
S_f(a)=
\operatorname{Defined}_f(a)
\land K(\Gamma,q_f(a),f(a))
\land \operatorname{Preserve}_f(a,f(a)).
\tag{1}
\]

The last conjunct expresses only the required reuse policy; it is \(\top\) if there is no additional policy. The specification of the promised use determines the output obligation \(q_f(a)\), rather than allowing a program to evade the task by changing the conclusion.

Suppose the join check is permitted to inspect a summary \(z=\alpha(a)\). This summary is the information used by the join check. Readback may additionally use explicitly visible construction recipes, whose storage and evaluation are charged.

### Theorem 1 — exact guards and sufficient interfaces

An exact join test depending only on \(\alpha(a)\) exists if and only if

\[
A(a)\land A(a')\land\alpha(a)=\alpha(a')
\quad\Longrightarrow\quad
S_f(a)\leftrightarrow S_f(a').
\tag{2}
\]

On summaries realized by valid inputs, the largest sound set of admitted summaries is defined by

\[
G_f(z)=
\neg\exists a\,
\bigl(A(a)\land\alpha(a)=z\land\neg S_f(a)\bigr).
\tag{3}
\]

If unrealized summaries may be entered, also require
\(\exists a\,[A(a)\land\alpha(a)=z]\).

**Proof.** A test receiving equal summaries must return the same answer. Hence (2) is necessary. If (2) holds, all valid inputs with a given realized summary agree, so that common answer defines an exact test. Every sound summary test must reject a summary admitting any invalid output. Conversely, if no invalid output is possible at a summary, admitting it is sound. This proves (3) and its maximality. ∎

If (2) fails, (3) still gives a sound interface, but it rejects at least one legal concrete join. A counterexample to (2) supplies both a legal join and an illegal join with the same summary. Exposing enough additional information to distinguish them is one repair. Merely choosing the legal case as a representative is unsound.

### Reusable summaries require another test

Suppose the output summary is \(\beta(f(a))\). An update computed solely from the input summary exists precisely when, on admitted inputs,

\[
\alpha(a)=\alpha(a')
\quad\Longrightarrow\quad
\beta(f(a))=\beta(f(a')).
\tag{4}
\]

The proof is the same equal-input argument. This is separate from (2). Alternatively, the implementation may recompute the output summary from the new native value; that is valid, but its inspection cost must be included.

Producing a native value is separate again. A summary can suffice for a guard while failing to determine an ordered proof trace. The delivered interface therefore retains a public construction recipe or the actual evidence required by readback. It does not silently reconstruct an arbitrary original derivation from its summary.

### Units, equations, and normalization

A proposed unit is accepted only after checking its native validity and the two unit equations under \(\equiv\). A proposed interchange, associativity, exchange, or normalization equation requires:

1. agreement of the relevant domains of definition;
2. native acceptance of both sides;
3. equality of their resulting evidence under \(\equiv\).

If diagram labels denote evidence-equivalence classes rather than literal values, there is a further congruence obligation: replacing each input by equivalent evidence must preserve guard truth and the output obligation and, when admitted, produce equivalent outputs. Otherwise the operation depends on the selected representatives and is not an operation on those classes. The two implemented constructions retain literal native values, so this ambiguity does not arise there.

An arbitrary evidence policy need not have units or admit a proposed equation. Failure to find one within a bounded program search is only failure within that search, unless a separate impossibility proof is given.

## 3. Making the criterion effective without supplying the rules

The formulas above are exact semantic criteria; writing them down is not an algorithm for arbitrary \(K\). The following gives a checkable sufficient condition for effective use.

### Effective contract criterion

A native specification qualifies for effective rule derivation when:

1. Its acceptance, identity tests needed for the promised equations, and required reuse conditions are given in a syntactically recognizable contract language with a proved semantics.
2. Raw candidate programs have effective symbolic substitution in that language and known termination. Structural recursion on finite data is sufficient; deciding termination of arbitrary programs is not required.
3. The resulting residual conditions can be evaluated and, for a promised summary, eliminated into a visible guard. Exactness of that summary is checked by (2), rather than presumed.
4. The produced native values and summaries are computable from public inputs and recipes. If symbolic elimination introduces a witness, an effective witness procedure must be provided; logical existence alone is insufficient.

These four conditions concern deriving sound operations and their visible guards. They do not assume a completeness test for a proposed set of pieces. To promise evidence completeness as well, the concrete structural test supplied here is membership in either of the following recognized forms: the hereditary sequence clauses (7), or the nonnegative coordinate equations (11), with the stated literal evidence identity. Each form has a factorization theorem proved below. The parser checks the native contract's form; the theorem then establishes generation by the pieces the compiler derives. A new contract outside these forms may require another factorization proof, and is reported as outside this construction's coverage rather than falsely classified as impossible.

Two independent ways to establish items 1–4 are:

- **A structural compiler.** Recognize a contract whose quantifiers split over a raw datatype operation, generate the residual conditions, and prove the splitting theorem once. Section 4 supplies such a compiler for sequences of unbounded finite length.
- **An effective decision theory.** Express the finite-dimensional obligations in a theory with effective quantifier elimination. Substituting a candidate program into (1) and eliminating the variables in (3) produces a guard. Applying the same procedure to the existential negation of (2) decides whether the summary loses any concrete legal joins. Real closed field formulas are an attainable instance: they have a formalized quantifier-elimination construction, including an effective interpretation using real algebraic numbers. [R2]

Quantifier elimination does not itself enumerate useful programs, produce a cheap guard, choose the best picture, or prove that a set of operations generates every native proof. Those are different tasks. If synthesis requires choosing output values rather than evaluating a known program, use effective choice or an explicit construction; do not infer executable choice merely from quantifier elimination.

### How a raw candidate becomes a proof operation

One option is to enumerate expressions in the general host language up to a declared size bound, retaining only terminating datatype programs whose residuals the compiler handles. The bound limits candidate programs, not the size of future proofs. The resulting search is complete only for that finite candidate set. Continuing enumeration gives positive discovery, with no guaranteed termination when an adequate operation is absent.

A more direct option applies when the native equations determine the output. Conjoin the two native input contracts, substitute away the intermediate data, and collect the coefficients of the original premises. Section 5 derives the output program this way. The composition formula is an output of elimination, not an argument supplied to it.

For sequences, ordinary list joining supplies a raw candidate, and the contract compiler derives which joins preserve proof evidence. It also specializes the native predicates to the smallest lists to derive drawable pieces. Selecting raw list joining is not asserting its soundness: the simple-path contract produces a nontrivial guard, and the protected-waypoint contract can reject a proposed normalization entirely.

This is an application of symbolic precondition calculation, not a claim to have invented predicate-transformer semantics. Dijkstra's account explicitly distinguishes a mechanism's postcondition from the precondition sufficient to establish it. The extra interface questions here are whether that precondition factors through the allowed observations, whether the output summary can be updated, and which proof equations preserve the required evidence. [R1]

## 4. First construction: derive a path calculus from a sequence contract

### 4.1 Native specification and access

Let \(G=(V,E)\) be a finite undirected graph with named vertices. The executable uses a simple edge relation, including possible self loops; for a multigraph, edge identities must additionally appear in the trace and survive readback. A walk certificate is a nonempty ordered vertex list

\[
p=(p_0,\ldots,p_k),
\]

such that every \(p_i\in V\) and \((p_i,p_{i+1})\in E\). A simple-path certificate additionally satisfies

\[
\forall i<j,\quad p_i\ne p_j.
\tag{5}
\]

The final obligation is \((s,t,H)\): start at \(s\), end at \(t\), and visit every protected vertex in \(H\). The native check therefore also requires

\[
p_0=s,\qquad p_k=t,\qquad H\subseteq\{p_0,\ldots,p_k\}.
\tag{6}
\]

Evidence equality is equality of the full ordered list. A proposed sequential reuse must retain both input edge sequences in their original order. The source graph, chosen pieces, and their orders are public.

The protected-vertex condition is a **completion condition**. An edge that does not yet visit a protected vertex is still a legal construction fragment; it is not advertised as a finished proof of (6).

### 4.2 A compiler for a larger native fragment

Consider conjunctions of predicates of these three forms:

\[
\forall i\,U(p_i),\qquad
\forall i<k\,R(p_i,p_{i+1}),\qquad
\forall i<j\,B(p_i,p_j).
\tag{7}
\]

There may be several predicates of each form. They are total native tests. Their names have no significance to the compiler; their quantified positions do.

From the endpoint and edge-incidence requirements, sequential reuse identifies the final vertex of the first trace with the initial vertex of the second. The resulting raw partial splice is

\[
p\star q=p\mathbin{+\!+}\operatorname{tail}(q),
\qquad \operatorname{last}(p)=\operatorname{first}(q).
\tag{8}
\]

This is the intended endpoint-preserving reuse operation. The guard derived below is exact **relative to this operation**. An arbitrary edit that discards the first edge of \(q\) can accidentally create another valid path even when the endpoints do not match; that is not reuse of the chosen edge sequences.

### Theorem 2 — residual derivation

Assume both nonempty inputs satisfy (7) and have the endpoint equality in (8). Then the output satisfies (7) if and only if, for each all-pairs predicate \(B\),

\[
\forall x\in p[:-1]\;\forall y\in q[1:],\quad B(x,y).
\tag{9}
\]

Here the quantification follows list positions; repeated values are not silently identified.

**Proof.** Each output position comes from an input position, so unary clauses are inherited. Every output adjacency is an adjacency of \(p\) or \(q\), because the equal seam vertex is retained once. For an ordered pair of distinct output positions, either both positions belonged to \(p\), both belonged to \(q\), or the first lies before the seam and the second lies after it. The first two classes have already been checked. The third is exactly \(p[:-1]\times q[1:]\). These classes exhaust the output pairs, proving both directions. ∎

The compiler specializes the same clauses to one position and two positions. This derives:

- a singleton piece \([v]\) when its unary clauses hold;
- an edge piece \([u,v]\) when its unary, adjacent, and relevant pair clauses hold.

For ordinary walks, the only new condition is endpoint equality. For simple paths, (9) specializes to

\[
\operatorname{Vertices}(p)\cap\operatorname{Vertices}(q)
=\{\operatorname{last}(p)\}.
\tag{10}
\]

This equivalence uses the already-checked simplicity of each input. It is not valid for arbitrary unvalidated lists.

The calculation therefore discovers why visited vertices matter. It does not prescribe that every proof contract track them. For example, if \(B(x,y)\) is \(\operatorname{rank}(x)\le\operatorname{rank}(y)\) for a transitive order, the residual follows from
\(\operatorname{rank}(x)\le\operatorname{rank}(\text{seam})\le\operatorname{rank}(y)\). It can be eliminated. The executable derives the exact residual but leaves this additional simplification unevaluated at synthesis time.

For simple paths a sufficient join summary is the two endpoints and the visited-vertex set. The output's endpoints are inherited, and its visited set is the union. For protected vertices, the final test is that every \(h\in H\) belongs to that union. Walk-only joins need no visited set unless the completion contract asks about visits.

### 4.3 Units, associativity, and exact generation

The singleton \([v]\) is a unit at \(v\): both splices retain exactly the original ordered trace. Singleton units satisfy (7) exactly when their unary predicates hold.

For endpoint-matched accepted inputs, either parenthesization of a triple splice, when admitted, emits the same ordered list. Moreover, the two parenthesizations are defined on the same triples. Indeed, the conditions (7) are hereditary under contiguous restriction. If the full flattened list is accepted, all intermediate contiguous sublists are accepted. Conversely, either successful parenthesization checks that same full list. This proves partial associativity, including equality of the domains.

**Evidence completeness.** Let \(p=(p_0,\ldots,p_k)\) satisfy (7). Start with \([p_0]\) and successively attach \([p_i,p_{i+1}]\). Each edge is a contiguous sublist and therefore satisfies the specialized seed conditions. Every prefix is a contiguous sublist and satisfies (7), so Theorem 2 admits each join. The result is exactly \(p\), not merely another path with the same endpoints. Apply (6) only at completion. This proves evidence and obligation completeness for all finite accepted walks, simple paths, and contracts of form (7), without a global bound on proof length. ∎

This is a generation theorem, not a claim that searching for a requested path becomes cheap. A user can choose a fragment that cannot be extended to a protected path even though a different fragment would work.

### 4.4 The supplied graph and a fresh visible inference

Start with the edges \(sa,ab,at\). Both

\[
p=(s,a,b),\qquad q=(b,a,t)
\]

are individually simple and have matching endpoints. Their visited sets meet at \(a\) and \(b\), so (10) fails with the explicit witness \(a=a\). The walk splice is

\[
(s,a,b,a,t).
\]

Erasing the loop gives \((s,a,t)\). That is accepted for unprotected reachability, but fails the completed request to visit \(b\), and it is not the same literal evidence as the original walk. No simple \(s\)-to-\(t\) path visiting \(b\) exists in this graph: an interior visit to the degree-one vertex \(b\) would require its only incident edge both to enter and to leave, repeating \(a\).

Now add \(bt\), retain \(p=(s,a,b)\), and draw the fresh edge piece \(q'=(b,t)\). The displayed check is

\[
\{s,a,b\}\cap\{b,t\}=\{b\}.
\]

Readback returns

\[
\boxed{(s,a,b,t)}.
\]

The separate native checker verifies the endpoints, all three original edges, four distinct vertices, and the visit to \(b\). The program and lab perform this inference; they do not use a precomputed target-path lookup.

### 4.5 A legal witness against endpoint-only joining

In the extended graph, the pairs \((p,q)\) and \((p,q')\) have the same endpoint summaries. The first splice is illegal as a simple path and the second is legal. Thus condition (2) fails for endpoint-only joining. Its maximal sound guard rejects the legal second pair too. The visited-set interface accepts it and returns the native witness above.

There is a quantitative lower bound for a summary of the **left fragment**, prepared before the continuation is chosen, when the join check has no further access to that fragment. In the complete graph on
\(\{s,b,t,x_1,\ldots,x_k\}\), let \(p_S\) visit the members of \(S\subseteq\{x_1,\ldots,x_k\}\) in a fixed order between \(s\) and \(b\). The continuation \((b,x_i,t)\) joins simply exactly when \(x_i\notin S\). Two different subsets are distinguished by one such continuation. Hence any such deterministic exact left-fragment summary has at least \(2^k\) states, requiring at least \(k\) bits in a fixed-length encoding. A joint summary computed after inspecting both full traces is not covered by this bound: it could simply store the resulting Boolean answer. This proves a necessary information bound for reusable fragments; it does not assert that every graph or restricted continuation family needs the full visited set.

## 5. Second construction: derive substitution of inequality certificates

### 5.1 Independently specified evidence

The ordered premises are

\[
\Gamma=(a_i\cdot x\le b_i)_{i=1}^{m},
\]

with matrix \(A\) having rows \(a_i\). The native evidence for \(c\cdot x\le d\) is the pair \((\lambda,s)\) satisfying

\[
\lambda\in F^m,\quad \lambda\ge0,\quad s\ge0,
\qquad A^T\lambda=c,
\qquad b^T\lambda+s=d.
\tag{11}
\]

The order of the coordinates is the order of the original premise records. The native equality is literal equality of these coordinates and the slack. If \(x\) satisfies all premises, nonnegative multiplication and summation give
\(c\cdot x=\lambda^TAx\le\lambda^Tb\le d\), proving semantic soundness directly.

The formulas make sense over the real numbers. For effective exact inputs, take \(F=\mathbb Q\), as in the executable, or the real algebraic numbers with exact sign and equality procedures. Arbitrary unencoded real numbers are not finite program inputs. No finite encoding of all real coefficients, or decidability of equality from arbitrary approximation procedures, is assumed. The algebraic domain offers a larger exact setting for the real closed field method. [R2]

### 5.2 Eliminate the intermediate conclusions

Allow several conclusions at once. Evidence \((\Lambda,s)\) from \((A,b)\) to \((C,d)\) satisfies

\[
C=\Lambda A,\qquad d=\Lambda b+s,
\qquad \Lambda\ge0,\ s\ge0.
\tag{12}
\]

A second accepted certificate \((M,t)\), which takes those conclusions as its premises, satisfies

\[
E=MC,\qquad f=Md+t,
\qquad M\ge0,\ t\ge0.
\tag{13}
\]

These are the two native checks. They do not assert that cuts are admissible. Substitute the equalities in (12) into (13):

\[
E=(M\Lambda)A,
\qquad f=(M\Lambda)b+(Ms+t).
\tag{14}
\]

Collecting coefficients of the original premise entries derives the candidate output

\[
\boxed{(\Lambda,s);(M,t)=(M\Lambda,Ms+t).}
\tag{15}
\]

Now substitute (15) into the remaining native inequalities. Each coordinate of \(M\Lambda\) is a sum of products of nonnegative values; each coordinate of \(Ms+t\) is nonnegative. Hence (15) passes the native check for every accepted input pair. Sound composition is the conclusion of this calculation.

For a fixed premise matrix with linear dependencies, there can be other accepted output certificates. The derivation does not claim uniqueness there. The coefficient formula is forced as the uniform algebraic expansion when the original premise entries are treated as independent variables.

For one reusable intermediate inequality, the second proof can use both the original premises and that inequality. Write its coefficients as \((\mu,\beta)\) and its slack as \(r\). The same elimination derives

\[
\boxed{\lambda'=\mu+\beta\lambda,
\qquad s'=r+\beta s.}
\tag{16}
\]

This is a different composition requirement from graph joining: there is no vertex-disjointness condition. Original premise contributions are multiplied and added, and their coordinate identities must be preserved.

### 5.3 What the guard actually says

For accepted native inputs, \(\lambda,\mu,s,\beta,r\) already satisfy their nonnegative constraints, so (16) needs no extra inequality beyond valid input certificates and correctly identified premise coordinates.

If the interface instead allows a *signed raw trial* before native validation, its exact output-acceptance conditions are

\[
\forall i\;(\mu_i+\beta\lambda_i\ge0),
\qquad r+\beta s\ge0,
\tag{17}
\]

together with the target equalities if the requested target was specified independently. The rule \(\beta\ge0\) is a uniform sufficient rule for arbitrary nonnegative inputs, not the weakest condition for every particular signed trial. For example, \(\lambda=(1),\mu=(2),\beta=-1,s=r=0\) produces a nonnegative output, although it is not a legal downstream proof using a negative multiple of an inequality. Conversely, \(\lambda=(1),\mu=(0),\beta=-1,s=r=0\) produces an invalid negative certificate. The difference between raw arithmetic and an accepted input inference remains explicit.

### 5.4 Derive units and the drawable pieces

A uniform identity certificate must satisfy \(UA=A\) and \(Ub+v=b\) for arbitrary premise entries. Coefficient comparison gives \(U=I\) and \(v=0\). These values satisfy the positivity clauses and the two unit equations for (15).

Associativity follows by direct expansion:

\[
N(M\Lambda)=(NM)\Lambda,
\qquad N(Ms+t)+u=(NM)s+Nt+u.
\]

These are exact certificate equalities under the specified policy.

Specializing (11) and collecting coefficients derives the following parameterized pieces:

| Visible action | Returned native evidence and derived condition |
|---|---|
| Select premise \(i\) | \((e_i,0)\), proving \(a_i\cdot x\le b_i\). |
| Start with zero | \((0,0)\), proving \(0\le0\). |
| Scale by \(\alpha\) | \((\alpha\lambda,\alpha s)\); \(\alpha\ge0\) is the uniform condition for arbitrary accepted evidence. |
| Add two proved inequalities | \((\lambda+\mu,s+r)\), with the sum of their conclusions. |
| Increase the bound by \(\delta\) | \((\lambda,s+\delta)\); the uniform condition is \(\delta\ge0\). |

The final row is needed: omitting slack would miss accepted proofs of bounds strictly greater than \(\lambda^Tb\).

**Evidence completeness.** Given any accepted \((\lambda,s)\), select premise \(i\), scale it by \(\lambda_i\), and add the resulting inequalities in the original premise order. Starting from zero also covers \(m=0\). Finally increase the bound by \(s\). The output is exactly \((\lambda,s)\), since \(\sum_i\lambda_i e_i=\lambda\). All intermediate scalars are nonnegative, so every operation is admitted. This proves exact generation for the native contract, with at most \(m\) selections, \(m\) scalings, \(m\) additions, one zero, and one slack adjustment. ∎

This coordinate factorization is derived from (11). No completeness oracle or rank bound is supplied.

### 5.5 A fresh visible inference and native readback

Expose the ordered premises

\[
1:\ x\le4,
\qquad 2:\ y\le3,
\qquad 3:\ -x\le1.
\]

An existing visible proof has \(\lambda=(1,2,0)\) and \(s=1\), proving

\[
u:\ x+2y\le11.
\]

The reader makes the new inference by using two copies of \(u\), adding premise 3, and increasing the bound by 1. Equivalently,

\[
\mu=(0,0,1),\qquad\beta=2,\qquad r=1.
\]

The derived rule returns

\[
\lambda'=(2,4,1),\qquad s'=3,
\qquad \boxed{x+4y\le24}.
\]

The independent native check is

\[
2(1,0)+4(0,1)+1(-1,0)=(1,4),
\]

\[
2\cdot4+4\cdot3+1\cdot1+3=24,
\]

and all evidence coordinates are nonnegative. Changing the downstream weights or slack performs another inference; no proof of that new target was synthesized in advance.

### 5.6 Exact scope and witnessed losses

The construction generates every certificate admitted by (11). It does not identify certificate existence with every classical semantic entailment from an inconsistent premise set. For example, premises \(x\le0\) and \(-x\le-1\), over variables \((x,y)\), have no satisfying assignment. Hence they semantically entail \(y\le0\), but every nonnegative combination of their coefficient rows has zero \(y\)-coordinate. No certificate of the form (11) proves that target. A native system admitting a contradiction certificate followed by an explosion rule can handle it. Such a rule changes the evidence contract and must itself be derived or supplied as an additional native resource; it is not silently included here. Standard Farkas alternatives are the relevant background for such extensions. [R4]

A narrower depiction can also lose legal proofs within (11). If it permits only integer nonnegative weights, the premise \(2x\le2\) cannot produce the coefficient 1 required for \(x\le1\). The legal native witness \(\lambda=(1/2),s=0\) is handled by the rational-weight interface. This loss is caused by the permitted parameter language, not by native invalidity.

## 6. Changing obligations and identities while verdicts stay fixed

### Walks and simple paths

For every finite graph and every endpoint pair, a walk exists exactly when a simple path exists. To prove the nontrivial direction, repeatedly delete the section between two equal vertices in a walk. The resulting list remains a walk with the same endpoints and has fewer edges. The process terminates with no repeated vertex.

Thus the complete endpoint reachability relation is identical under the two contracts, but endpoint-matched concatenation is unconditional only for walks. Condition (5) introduces (10). A protected-waypoint requirement further invalidates the preceding normalization when it deletes a required visit. In the two graphs of Section 4.4 every vertex is connected to every other, so all endpoint reachability readings also remain unchanged after adding \(bt\), although the protected request changes from impossible to possible.

### Premise order

Fix a finite linearly ordered set of premise identities. Let a request be a subset \(S\), with native evidence a list enumerating each member of \(S\) once. Every subset has evidence. Change the acceptance contract to require that the list be strictly increasing in the original premise order. Every subset still has evidence, so all request verdicts stay fixed.

For concatenation of two individually accepted lists, the first policy requires disjoint membership. The second additionally requires every left premise identity to precede every right identity. For nonempty lists this is \(\max(\text{left})<\min(\text{right})\). This condition is derived by splitting the new all-pairs order clause. Sorting is an alternative constructor only if the required reuse policy allows changing the chosen order.

For a separate identity experiment, return to the unrestricted enumeration acceptance policy and keep that checker fixed. Change only evidence equality. Under equality by the enumerated subset, two legal enumerations of the same subset are equal. Under literal list equality they are unequal when their orders differ. Accordingly, exchange or sorting can be an equality rewrite in the first policy and fails in the second. The acceptance predicate, proof existence, and yes/no readings have not changed at all.

### A continuous version of the missing information

Consider continuous piecewise polynomial curves supplied by finitely many polynomial segments with exact coefficients. A new contract can require continuous first derivatives as well. On an unobstructed real line, every endpoint request has both a continuous and a continuously differentiable witness, for example a single affine segment.

At a join placed at time zero, take
\(p_a(t)=a\,t(t+1)\) for \(-1\le t\le0\) and
\(q_b(t)=b\,t(1-t)\) for \(0\le t\le1\).
All four endpoint values are zero for every \(a,b\), so even the full endpoint pairs are fixed. The joined function is continuously differentiable exactly when \(a=b\): its one-sided derivatives at zero are \(a\) and \(b\). Splitting the native derivative-continuity condition therefore derives a derivative-matching guard. Endpoint data is insufficient. A left-fragment summary prepared before the continuation is selected, with no later access to that fragment, cannot have finitely many states and decide every such join exactly: two different slopes assigned the same state are separated by a continuation having one of those slopes. This gives a continuous counterpart of the path separation without requiring arbitrary real-number oracles in an implementation.

## 7. The precise obstruction for arbitrary proof checkers

### Theorem 3 — universal rule validity is undecidable

No total algorithm takes every terminating native checker and decides whether ordinary concatenation of accepted evidence is always accepted, even with one always-provable obligation.

**Proof.** Given a machine \(M\), insert two initial steps so it cannot halt before step two. Native evidence is a unary word \(a^n\). Define

\[
K_M(a^n)\iff M\text{ has not halted within }n\text{ steps}.
\tag{18}
\]

Every check terminates by bounded simulation. The empty word is always accepted, so the sole obligation is always provable. If \(M\) never halts, every word is accepted and concatenation is sound. If it first halts at \(h\ge2\), both copies of \(a^{h-1}\) are accepted, but their concatenation has length \(2h-2\ge h\) and is rejected. Universal concatenation soundness therefore holds exactly when \(M\) never halts. A total decision of soundness would decide halting. Such a decision is impossible by diagonalization: a program that halts exactly when the supposed decider says that it does not halt contradicts that decider on its own code. ∎

The same reduction rules out computing the exact largest safe guard for a one-state observation hiding the word lengths: it would admit its single realized state exactly in the nonhalting case.

**What this theorem does not rule out.** For any terminating raw operation \(f\), a reader can compute \(f(a)\) and run the whole native output check, also checking any required preservation condition when that condition is decidable. The guard
\(K(\Gamma,q_f(a),f(a))\)
is then computable. It may inspect the entire evidence and cost as much as ordinary native checking. The obstruction concerns a uniform law or a demanded abstract interface, not every effective guarded construction.

Similarly, enumerating finite evidence and applying a terminating checker gives a semidecision procedure for finding a proof when evidence is effectively enumerable. It gives neither a general terminating failure answer nor a uniform composition law.

### Why the positive assumption is substantive

Neither recognizing quantifier scopes in (7) nor recognizing polynomial equalities and sign constraints in (11) supplies the desired guard. The former must derive the cross-pair residual; the latter must eliminate the intermediate coefficients and check positivity. These calculations work for arbitrary future values in the admitted families. They do not solve each target proof in advance.

Conversely, an arbitrary terminating checker need not expose any effective way to decide those universal questions. The additional fact needed is an effective symbolic account of its relevant semantics, together with a factorization argument for the claimed generated family. A native checker alone does not provide those facts.

## 8. Comparison with the requested alternatives

| Method | What it starts with | What it settles | What remains separate |
|---|---|---|---|
| Direct native proof search | Native evidence enumeration or a subject-specific prover and checker | A proof of the current target when search succeeds | Reusable composition laws, small interfaces, and terminating failure answers do not follow. |
| Full native checking after each edit | Raw terminating edit plus \(K\) | Exact acceptance of that particular output | May require full inspection; it does not establish a summary-only rule. |
| Readback of an existing proof | A visible proof value or construction recipe | Reconstruction and native verification of that value | Does not determine which new joins are admissible. |
| Cut elimination | A native derivation formalism and a proposed cut/substitution construction | Elimination or admissibility for that formalism, when proved | The proof of admissibility is exactly the missing work when the checker alone was given. Equation (14) performs this work for the certificate contract. |
| Completion by rewriting | Candidate equations and oriented rewrites | The properties established for the resulting rewrite system | Termination, confluence, evidence preservation, and coverage require proofs; a successful example does not establish them uniformly. |
| Synthesis using supplied proof combinators | A grammar already restricted to sound native operations | Programs built from those operations | Does not derive the soundness laws of the grammar's operations. |
| General program synthesis | A background theory, semantic specification, and raw implementation grammar | An implementation satisfying that specification, within its supported scope | This can implement the present method; its grammar, theory, and search limits must be charged and disclosed. [R3] |
| Q164's generating-interface construction | Sound native constructors, effective closure/decomposition, a finite bound on strict closure increases, and extraction of selected native proofs | A sufficient reusable stock of evidence and a fresh-request decoder | The constructor law is an input there. It is derived here in Sections 4–5. [P1] |
| The supplied open-deductions implementation | Two given source languages with specified native behavior and graphical conventions | Resource and binding conditions for their compositions | A new source contract still requires a derivation of its relevant rules. [P2] |
| Q32's strict graphical-calculus discovery | A finite symmetric monoidal presentation, terminating equality procedure, and a specified interpretation class | The stated recognition/construction within that class | It does not identify the native evidence contract or an appropriate graphical class from arbitrary proof-checker code. [P3] |

A guard depending on actual proof data cannot be inserted unchanged into claim-only closure. For simple paths, knowing that \(s\to b\) and \(b\to t\) each have some evidence does not determine whether the chosen evidence joins. To use the Q164 construction after this derivation, refine its states by the guard-relevant information or retain dependent conditions on the evidence slots. Effective closure and a finite rank bound must then be established for that refined task. Neither follows merely from the existence of a sound partial join.

## 9. Costs and what the depiction contributes

Let \(N=|V|\), let \(L\) be an emitted path's vertex-list length, let \(u,a,r\) be the numbers of unary, adjacency, and all-pairs clauses, let \(m\) be the number of inequality premises, and let \(d\) be their coefficient-vector dimension.

| Stage | Cost or limitation |
|---|---|
| Sequence law synthesis | Linear in the number of contract clauses: generate one residual per all-pairs clause and specialize one/two positions. This derives an exact residual, not a smallest equivalent predicate. |
| Sequence join, generic residual | At most \(r(|p|-1)(|q|-1)\) new pair tests, plus any input validation and output copying. |
| Sequence implementation delivered here | Revalidates both inputs, scans residual pairs, and copies the output list. Input validation takes \(O((u+a)(|p|+|q|)+r(|p|^2+|q|^2))\) atom tests. No constant-time join claim is made for this implementation. |
| Optimized simple-path interface | After validated traces have visited-set summaries over indexed vertices, intersection and union use \(O(\lceil N/w\rceil)\) machine-word operations with \(w\)-bit words. Initial construction of the sets and invalidation after edits must also be charged. |
| Walk-only guard | Endpoint comparison takes constant many vertex-identity tests; readback still emits the entire chosen walk. |
| Certificate law synthesis | Formula (16) has \(O(m)\) scalar expressions. The delivered generic polynomial implementation uses \(O(m^2)\) dictionary-term work because it accumulates polynomials by repeated addition. |
| One certificate reuse | \(O(m)\) exact scalar operations to compute (16), after input validity is established. The delivered entry point also validates its input certificates. |
| Native certificate check | \(O(md)\) exact scalar operations for the original equations, plus sign tests. |
| Several-output composition | A direct implementation of (15), with \(\Lambda\) of size \(k\times m\) and \(M\) of size \(\ell\times k\), uses \(O(\ell km+\ell k)\) scalar operations. |
| Diagram storage and display | Charge every application, argument link, premise label, vertex identity, coefficient, guard, and public proof recipe. If their total serialized size is \(B\), producing that display takes at least \(\Omega(B)\) output work. |
| Native readback | Emitting a path of length \(L\) takes \(\Omega(L)\) output work. Emitting a coefficient certificate takes at least its number of serialized bits. References in a small construction graph do not remove that cost. |
| General quantifier-elimination/synthesis route | Its actual formula elimination, program enumeration, witness extraction, and resulting formula sizes are additional costs. No low-complexity bound follows from decidability alone. |

Scalar-operation bounds are not bit-complexity bounds. Rational numerator and denominator lengths can grow during composition; exact arithmetic and serialization must be charged at their actual operand sizes. Likewise, a short graph of repeated proof references can unfold to an exponentially longer walk. Full native list readback must pay for that expansion.

For one path proof, a labelled path drawing and the native ordered edge list both specify its vertices/edges and order. For one inequality proof, the vector \((\lambda,s)\) is already a direct native certificate. A diagram cannot improve the output-size lower bound for either native format. Repeated proof reuse can avoid reconstructing intermediate arguments, but a native program with named definitions can use the same references and the same derived laws.

Consequently, this construction establishes **no additional computational capability over native syntax equipped with those laws**, and no measured human-performance gain. The diagram's demonstrated contribution is inspection of the chosen connections, multiplicities, and guards. For a use that only requires producing or checking a single native proof, the alternative depiction adds display work and supplies no established algorithmic advantage.

## 10. Executable resolution and verification

The companion files are complete and use no remote service:

- `q173_kernel.py`: the native sequence checker; quantifier-scope residual compiler; seed specialization; raw polynomial substitution and coefficient collection; exact rational certificate kernel; command-line examples and JSON sequence inference.
- `q173_verify.py`: exhaustive finite checks, exact factorization and unit checks, rational certificate checks, the supplied graph separation, and fresh native inferences.
- `checks.json`: the recorded verification results.
- `q173_lab.html`: an offline reader interface. It exposes the graph, ordered path pieces, original inequality rows, existing certificate, editable reuse weights, derived guard, and full returned native evidence. Its arithmetic uses exact integer fractions.
- `verify_q173_lab.cjs`: checks the shipped JavaScript, UI event handlers, exact arithmetic, native acceptance, and evidence export using Node's standard library and a minimal DOM harness.
- `lab-checks.json`: the recorded lab verification results.

Run from this directory:

```sh
python3 q173_kernel.py demo
python3 q173_verify.py
node verify_q173_lab.cjs
```

The executable implements the two proved contract adapters. It is **not** an arbitrary Python-checker analyzer, a general quantifier-elimination engine, an optimizer of summaries, or a universal program synthesizer. Its polynomial adapter constructs the defining equations of (11), then uses general polynomial substitution and coefficient collection to derive (16). Its sequence compiler branches on quantifier scope, not on whether the pair predicate is vertex distinctness or order.

The lab is a deliberately smaller editor: loop-free undirected graphs with one optional protected waypoint, and three ordered inequality premises in two variables. The Python sequence and certificate functions cover the more general finite dimensions stated above. These editor limits do not restrict the mathematical construction.

The recorded run checked all 75 undirected graphs on zero through three labelled vertices, allowing self loops, and native words of lengths one through four. It checked 139,107 pairs of accepted inputs; 48,736 had matching endpoints. Of those, 48,104 joins were accepted and independently checked natively, while 632 failed the derived simple-path residual. It also checked 3,751 exact sequence factorizations, 7,502 unit equations, and 2,460 seed/native-check comparisons.

For certificates it checked 19,683 nonnegative parameter combinations, 81 identities, 216 deterministic rational examples including the zero-premise case, and three order/tamper rejections. The fresh results are precisely \((s,a,b,t)\) and \(((2,4,1),3)\) for the targets in Sections 4.4 and 5.5. These finite checks verify the implementation on the stated domains. The unbounded claims rest on Theorems 1–3 and the algebraic and factorization proofs, not on testing.

The JavaScript checks passed 18 UI/arithmetic checks, 300 rational composition cases, 300 tampered-bound rejections, and 320 simple-path/waypoint cases. They execute the actual embedded script with a minimal DOM; a rendered-browser visual check was not performed because the local Chromium executable was unavailable. This limits the UI validation claim, not the mathematical proofs or the native evidence checks.

## 11. Disposition of the request

| Requested issue | Resolution |
|---|---|
| Derive pieces, joins, and conditions from evidence semantics | The sequence compiler specializes seed conditions and derives cross-pair guards; coefficient elimination derives the inequality rule and its sign conditions. |
| A criterion applicable to a new specification | Syntactic contract membership, effective substitution/residual elimination, summary-fibre tests, executable readback, and a separately proved factorization. Arbitrary checker equivalence is not assumed. |
| Fresh proof construction rather than reading a hidden proof | Both interfaces construct new evidence from public pieces and return it for a separate native check. |
| Which obligations are generated | Every accepted sequence in the stated fragment, including final protected-vertex requests; every certificate of (11), exactly up to the chosen literal equality. |
| A genuine loss with a legal alternative witness | Endpoint-only joining rejects the legal \((s,a,b,t)\) construction; visited sets admit it. Integer-only weights miss \((1/2,0)\); rational weights admit it. |
| Contract/equality changes with unchanged verdicts | Walks versus simple paths, ordered subset proofs, and distinct evidence-equality policies give explicit separations. |
| Continuous evidence | Polynomial-curve derivative matching gives a separate exact seam condition; algebraic coefficients also fit the effective arithmetic route. |
| Distinguish prior methods | Section 8 isolates the law-derivation step from proof search, readback, completion, supplied combinators, Q164, the two given source languages, and the fixed graphical interpretation class. |
| Cost and ordinary-syntax comparison | Section 9 charges synthesis, validation, all displayed data, and full native readback; no computational advantage or human benefit is assumed. |
| Arbitrary-checker obstruction with an attainable alternative | Theorem 3 rules out universal law decisions, while full runtime checking remains possible. The positive assumptions are recognizable semantic fragments with derived laws, not the desired laws supplied as inputs. |

The unrestricted arbitrary-checker demand is resolved negatively: without an effective symbolic semantics or another resource that decides the relevant universal question, no total rule-discovery guarantee is possible. Within the two supplied structural classes, the necessary calculations, generation arguments, fresh inferences, and runnable implementations are complete.

## References

The arguments labelled as theorems and derivations above are proved in this document. The following sources identify the existing methods and the prior project results being compared.

- **[R1]** E. W. Dijkstra, *The characterization of semantics*, EWD 401. [Author's archival text](https://www.cs.utexas.edu/~EWD/transcriptions/EWD04xx/EWD401.html).
- **[R2]** Assia Mahboubi and Cyril Cohen, *Formal proofs in real algebraic geometry: from ordered fields to quantifier elimination*, 2012. [arXiv:1201.3731](https://arxiv.org/abs/1201.3731).
- **[R3]** Rajeev Alur et al., *Syntax-Guided Synthesis*, 2015 journal chapter. [Author manuscript record](https://dspace.mit.edu/entities/publication/c2c99bb2-5f7c-4b44-9f0a-356881b4950f).
- **[R4]** Stephen Boyd and Lieven Vandenberghe, *Convex Optimization*, and author-provided lecture slides, alternatives and Farkas' lemma. [Authors' book page](https://stanford.edu/~boyd/cvxbook/).
- **[P1]** Q164, *Deriving an interface that produces native reasons*, request 02 resolution, especially Sections 4–5. [Supplied archive at commit 1595e0a](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1595e0a/docs/research/responses/pending/Q164-evidence-complete.zip).
- **[P2]** *Compose open calculations and deductions*, open-deductions engine README. [At commit c69b9b1](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/c69b9b1/tools/engines/open_deductions/README.md).
- **[P3]** Q32, *Deriving a strict junction geometry*. [At commit c69b9b1](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/c69b9b1/archive/docs/research/addressed/Q32.md).
