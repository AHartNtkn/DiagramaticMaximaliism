# Q34 · Recovering a free cartesian term calculus

## Decision

**The recognition problem in Q34-request-01 is decidable under its stated promise.** There is a terminating algorithm that either rejects the source or returns exactly the requested finite signature, generator translations, and inverse source translations, including copying and deletion.

The algorithm does not require structural generators to be named in the input. It permits arbitrary finite boundaries, including empty boundaries; repeated sorts; constants; copying; deletion; and redundant source generators.

The proof has three parts:

1. Recover deletion and diagonal terms by finite Petri-net reachability computations and source-equality checks. Every successful free cartesian instance survives this stage.
2. Construct a finite list of source terms from which some free primitive basis must be selectable.
3. For each selection, compute a polynomial ideal. A genuine free basis forces that ideal to determine an exact nonnegative integer size for every source-generator output. Those integers make the remaining translation search finite.

The third part counts primitive nodes in **unfolded term trees**. Counting the nodes of a drawing with references to the same subterm would not give the required invariant.

The external algorithmic results used below are decidability of finite Petri-net reachability [1] and effective Gröbner-basis computation and canonical reduction over the rationals [2,3]. The reductions to these algorithms and the recognition proof are given here.

## 1. Statement and conventions

Write the source as

\[
\mathcal C=\operatorname{SMC}(S,\Gamma\mid E),
\]

where \(S\) is the finite set of sorts, \(\Gamma\) is the finite set of generators, and \(E\) is the finite set of equations between parallel symmetric-monoidal terms. Its objects are ordered words in \(S\). The empty word is \(I\).

The supplied program \(\mathsf{Eq}_{\mathcal C}\) terminates and decides equality of any two parallel source terms. The algorithm uses that promise; it does not try to verify the program.

For a finite single-output signature \(B\), let \(\operatorname{Term}(B)\) be the strict cartesian category whose arrows are tuples of well-sorted terms. A variable is identified by its input position, even when several positions have the same sort. Equality fixes these variables and compares the unfolded terms syntactically.

**Theorem.** There is an algorithm, total on the promised inputs, deciding whether

\[
\mathcal C\cong\operatorname{Term}(B)
\]

for some finite \(B\), by a strict symmetric-monoidal isomorphism that is the identity on sorts. On acceptance it returns:

- a finite signature \(B\);
- a target term tuple for every \(g\in\Gamma\);
- a source term for every primitive of \(B\);
- source terms \(d_s:s\to ss\) and \(e_s:s\to I\), for every \(s\in S\).

All defining equations and both generator round trips are checked. The two translations are therefore inverse at every boundary.

Composition is written \(h\circ f\), with \(f\) performed first.

## 2. Recovering deletion

### 2.1 Arrow existence is Petri-net reachability

For a word \(u\), let \(\mu(u)\in\mathbb N^S\) record the number of positions of each sort.

Construct a Petri net with places \(S\), and, for each generator \(g:u\to v\), a transition consuming \(\mu(u)\) and producing \(\mu(v)\). Then

\[
\mathcal C(u,v)\ne\varnothing
\quad\Longleftrightarrow\quad
\mu(v)\text{ is reachable from }\mu(u).
\tag{2.1}
\]

For the forward direction, a source term is an acyclic diagram; execute its generator vertices in a topological order. Tensor identities account for the wires not used by the next transition. For the reverse direction, a firing sequence becomes a source term by using symmetries to bring the required input wires together, applying the corresponding generator tensored with identities, and continuing. A final symmetry gives the specified output order.

Equations identify existing parallel terms. They cannot change whether there is any term at a boundary. This proves (2.1) for the presented category, not just for the free category before imposing \(E\).

Reachability is decidable [1]. After a positive answer, a witness can also be obtained: enumerate finite firing sequences until the specified marking is reached. This supplementary enumeration terminates because reachability has already been established.

### 2.2 Find terms and test terminality

For every \(s\in S\), decide whether an arrow \(s\to I\) exists. If not, reject: a target term category has deletion at that boundary.

Otherwise choose any witness \(e_s:s\to I\), and define

\[
e_{s_1\cdots s_n}=e_{s_1}\otimes\cdots\otimes e_{s_n},
\qquad e_I=1_I.
\]

Use the equality program to check, for every \(g:u\to v\in\Gamma\),

\[
e_v\circ g=e_u.
\tag{2.2}
\]

If any check fails, reject.

These finitely many checks imply the same equation for every source arrow: the assertion is preserved by tensor and composition, and holds for identities and symmetries. Therefore every \(h:u\to I\) satisfies

\[
h=e_I\circ h=e_u.
\]

Thus \(I\) is terminal.

There is no problematic choice of witnesses on a positive instance. Under any isomorphism to a target term category, every chosen \(e_s\) must map to its unique deletion. Hence all checks (2.2) must pass.

This also handles scalar generators \(I\to I\): equation (2.2) requires each of them to equal \(1_I\).

## 3. Recovering diagonals

The following search is complete for the target class in the question. It need not recognize cartesianness in every symmetric-monoidal category.

### 3.1 Compute a finite projection table

For \(u=s_1\cdots s_n\), define

\[
\pi_i^u
 =
 e_{s_1}\otimes\cdots\otimes e_{s_{i-1}}
 \otimes1_{s_i}\otimes
 e_{s_{i+1}}\otimes\cdots\otimes e_{s_n}
 :u\to s_i.
\]

At this point these are defined source terms; no product universal property has yet been assumed.

For each \(g:u\to v\) and each output position \(j\), put

\[
o_{g,j}=\pi_j^v\circ g.
\]

For every input position \(i\) with the same sort as output \(j\), decide

\[
o_{g,j}=\pi_i^u.
\tag{3.1}
\]

Record the resulting finite table.

### 3.2 A finite net tracking one input variable

Fix \(s\in S\). Form another Petri net with places

\[
L_s,\qquad U_t\quad(t\in S).
\]

A token at \(L_s\) records a wire of sort \(s\) whose scalar projection, as an arrow from the original input \(s\), equals \(1_s\). A token at \(U_t\) records a wire of sort \(t\) without that assertion.

For every source generator \(g:u\to v\), enumerate all assignments of input positions to these places: an input of sort \(s\) may be assigned \(L_s\) or \(U_s\); any other input of sort \(t\) is assigned \(U_t\). Each assignment gives one transition.

Its output position \(j\) is assigned \(L_s\) exactly when there is an input position \(i\) assigned \(L_s\) for which (3.1) holds. Every other output of sort \(t\) is assigned \(U_t\).

Also add a deletion transition for every place, labelled by the already constructed source term \(e_t\) of its sort.

This net is finite: each generator has finitely many input positions, hence finitely many assignments.

Decide reachability from the marking with one \(L_s\) token and no others to the marking with two \(L_s\) tokens and no others. If it is reachable, translate a witnessing run to a source term

\[
d_s:s\to ss.
\]

If it is not reachable, reject.

**Soundness of the labels.** Initially the asserted scalar arrow is \(1_s\). At a generator transition, equation (3.1) identifies each newly labelled scalar output with a labelled input. Terminality from §2 ensures that deleting other wires gives exactly the projections used in that equation. Tensoring with identities and permuting wires preserves the assertion. Deletion transitions preserve the assertions on the remaining wires. Consequently the constructed \(d_s\) satisfies

\[
\pi_1^{ss}\circ d_s=1_s,
\qquad
\pi_2^{ss}\circ d_s=1_s.
\tag{3.2}
\]

**Completeness on positive instances.** Suppose \(F:\mathcal C\cong\operatorname{Term}(B)\) is a successful isomorphism. A target term becomes the variable \(x\) after substitution only if that term was an input variable and the term substituted for it was \(x\). A term with a primitive at its root retains that primitive under substitution.

Moreover, \(F(o_{g,j})\) is the input variable at position \(i\) exactly when (3.1) holds, because \(F\) is faithful and sends the deletions to the canonical deletions.

Choose a source preimage of the target diagonal \((x,x)\). Execute its diagram in topological order and label precisely those intermediate wires whose target term is \(x\). The projection table gives exactly the label propagation above. This execution reaches two \(L_s\) tokens and no others. Hence a positive instance cannot fail this reachability test.

Any run chosen by the algorithm maps to \((x,x)\) under the hypothetical isomorphism, by (3.2) and the product property of the target. The choice of run therefore cannot cause a false rejection in the next step.

### 3.3 Verify the cartesian laws

For every sort, check the commutative-comonoid equations:

\[
(d_s\otimes1_s)\circ d_s
 =
(1_s\otimes d_s)\circ d_s,
\]

\[
\sigma_{s,s}\circ d_s=d_s,
\]

\[
(e_s\otimes1_s)\circ d_s=1_s
 =
(1_s\otimes e_s)\circ d_s.
\tag{3.3}
\]

For a word \(u=s_1\cdots s_n\), define \(d_u:u\to uu\) by tensoring the \(d_{s_i}\) and applying the permutation taking the interleaved outputs to the first copy of \(u\) followed by the second. Set \(d_I=1_I\).

Check, for every original generator \(g:u\to v\),

\[
d_v\circ g=(g\otimes g)\circ d_u.
\tag{3.4}
\]

Reject if any check fails. Every positive instance passes: its selected \(d_s,e_s\) map to the canonical target maps, which satisfy these equations.

When the checks pass, naturality extends from generators to all source arrows. Tensor words have the coherent commutative-comonoid structure just defined, and identities and symmetries preserve it.

The tensor is now a categorical product. For \(f:w\to u\) and \(h:w\to v\), define

\[
\langle f,h\rangle=(f\otimes h)\circ d_w.
\]

Use the block projections

\[
\rho_1=1_u\otimes e_v:uv\to u,\qquad
\rho_2=e_u\otimes1_v:uv\to v.
\]

The two composites of \(\langle f,h\rangle\) with these projections are \(f,h\), by naturality of deletion and the counit laws. Conversely, for \(k:w\to uv\), naturality of \(d\) gives

\[
\begin{aligned}
\langle\rho_1k,\rho_2k\rangle
&=(\rho_1\otimes\rho_2)(k\otimes k)d_w\\
&=(\rho_1\otimes\rho_2)d_{uv}k\\
&=k,
\end{aligned}
\]

where the last equality is the tensor form of the two counit laws. Together with terminality of \(I\), this proves that \(\mathcal C\) has precisely the cartesian structure needed for interpreting term tuples.

## 4. A finite complete list of primitive candidates

### 4.1 Scalar operations generate the cartesian category

Let

\[
\Omega=\{o_{g,j}:g\in\Gamma,\ 1\le j\le |\operatorname{cod}(g)|\}.
\]

Treat the members of \(\Omega\) as finitely many labelled operations with their original input words and one output sort. Different labels may denote equal arrows.

Since

\[
g=\langle o_{g,1},\ldots,o_{g,m}\rangle,
\]

these scalar operations generate \(\mathcal C\) as a cartesian category. Thus each scalar source arrow is denoted by an ordinary \(\Omega\)-term over its boundary variables. An \(\Omega\)-term can conversely be translated effectively to a source diagram using the stored \(d_s,e_s\), pairing, and the terms \(o_{g,j}\).

No new claim about decidability of equality is needed: equality of these translated source diagrams is decided by the supplied program.

### 4.2 Term inhabitation is a finite calculation on sorts

Given a finite input word \(\alpha\), determine which sorts have an \(\Omega\)-term over its variables as follows.

Initially mark every sort appearing in \(\alpha\), recording a corresponding variable. Repeatedly, whenever an operation's input sorts are all marked, mark its output sort and record that operation applied to the recorded input terms. A nullary operation has no prerequisites.

The process terminates after at most \(|S|\) newly marked sorts. It is sound by the recorded terms and complete by induction on a term tree. Repeated input sorts require only one previously recorded term, since variables and terms may be reused.

### 4.3 Construct the candidate list

For every

\[
o:a_1\cdots a_n\to b\quad\text{in }\Omega,
\]

and every ordered list \(J=(j_1,\ldots,j_k)\) of distinct positions of its input, including the empty list, put

\[
\alpha_J=a_{j_1}\cdots a_{j_k}.
\]

Use §4.2 to find terms over \(\alpha_J\) of all the omitted input sorts. If any omitted sort has no such term, skip this pair \((o,J)\). Otherwise choose one recorded term \(q_i\) for every omitted position and form

\[
b_{o,J}(y_1,\ldots,y_k)=o(z_1,\ldots,z_n),
\tag{4.1}
\]

where \(z_{j_r}=y_r\) and \(z_i=q_i\) at omitted positions.

Store this as an actual source term \(\alpha_J\to b\), along with its boundary. Call the finite labelled list of all these candidates \(\mathcal L\).

For input arity \(n\), there are

\[
\sum_{k=0}^{n}\frac{n!}{(n-k)!}
\]

possible lists \(J\). Only one filler is chosen for each required sort and context; the algorithm does not enumerate arbitrary filler terms.

The case \(k=0\) explicitly requires ground fillers. This condition cannot be omitted in a many-sorted theory.

### 4.4 Why some subset is a genuine basis

**Lemma.** If \(F:\mathcal C\cong\operatorname{Term}(\Sigma)\), a subset of \(\mathcal L\) maps bijectively to the primitives of \(\Sigma\), with the correct ordered input words.

**Proof.** Let

\[
p:s_1\cdots s_k\to t
\]

be a target primitive. Because \(\Omega\) generates, choose an \(\Omega\)-term \(r\) over the distinct variables \(y_1,\ldots,y_k\) with

\[
F(r)=p(y_1,\ldots,y_k).
\]

For each \(o\in\Omega\), write \(\tau_o=F(o)\), an ordinary target term in the input variables of \(o\).

Start at the root of \(r\). If \(\tau_o\) is a variable, descend to the corresponding child of that source term. This descent is finite. It cannot finish at a source variable, since the result has primitive root \(p\). Therefore it reaches a source operation \(o:a_1\cdots a_n\to t\) for which

\[
\tau_o=p(q_1,\ldots,q_k).
\]

After the child images are substituted, each \(q_i\) becomes \(y_i\). Substitution does not remove a primitive root, so each \(q_i\) must itself be a source-input variable \(x_{j_i}\). The positions \(j_i\) are distinct: if \(j_i=j_\ell\), the same child term would have to become both distinct variables \(y_i,y_\ell\).

Hence

\[
F(o)=p(x_{j_1},\ldots,x_{j_k}).
\tag{4.2}
\]

The child of \(r\) at every omitted input position is an \(\Omega\)-term of the required sort over \(y_1,\ldots,y_k\). It witnesses the inhabitation needed in §4.3. The algorithm's chosen fillers may differ, but (4.2) ignores all of them. Thus the candidate for \(J=(j_1,\ldots,j_k)\) satisfies

\[
F(b_{o,J})=p(y_1,\ldots,y_k).
\]

Distinct target primitives cannot be the image of the same candidate. Selecting one candidate for each primitive proves the lemma. \(\square\)

In particular, a successful target has at most \(|\Omega|\) primitives: a fixed \(o\in\Omega\) has only one target root in (4.2), so two distinct primitives cannot use the same \(o\). Each primitive has input arity at most the largest input arity of a source generator. The full finite list above is sufficient; no intrinsic test for indecomposability is required.

## 5. Exact size bounds from an affine polynomial ideal

This is the step that turns a search for certificates into a decision algorithm.

### 5.1 Formal affine arrows

For a commutative ring \(K\), define \(\operatorname{Aff}_K(S)\) to have the same words of sorts as objects. An arrow \(u\to v\) is a pair

\[
(M,c),\qquad
M\in K^{|v|\times|u|},\quad c\in K^{|v|}.
\]

Its coordinates are \(c_j+\sum_iM_{ji}x_i\). Equality is equality of these coefficients.

Composition and tensor are

\[
(N,d)\circ(M,c)=(NM,Nc+d)
\]

and block juxtaposition. Identities and symmetries use their identity and permutation matrices with zero constants. This is a strict cartesian category: deletion has no rows, projections select coordinates, and diagonals repeat coordinates.

Using coefficient equality avoids any assumption about polynomial functions over \(K\). The ring may have zero divisors or nilpotents.

### 5.2 Interpret the original generators universally

For every original generator \(g:u\to v\), introduce independent indeterminates

\[
c_{g,j},\qquad a_{g,j,i}
\quad
(1\le j\le |v|,\ 1\le i\le |u|).
\]

There are finitely many. Let

\[
P=\mathbb Q[c_{g,j},a_{g,j,i}]
\]

and assign the \(j\)-th output of \(g\) the affine expression

\[
c_{g,j}+\sum_i a_{g,j,i}x_i.
\tag{5.1}
\]

The matrix rules above compute an affine interpretation \(\operatorname{Aff}(f)\) of every raw source term \(f\). All its coefficients lie in \(P\).

This construction uses the original multi-output presentation directly. It does not assume a separately supplied scalar presentation is complete.

### 5.3 The ideal for a selected vocabulary

Choose a subset \(B\subseteq\mathcal L\). Introduce a fresh primitive \(\beta_b\) with the boundary of each selected source term \(b\). The target is the free term category on these primitives.

Define \(I_B\subseteq P\) by the following finite generating polynomials:

1. For each original relation \(f=h\in E\), all constant and variable coefficient differences between \(\operatorname{Aff}(f)\) and \(\operatorname{Aff}(h)\).
2. For each selected \(b:\alpha\to s\), all coefficient differences expressing
   \[
   \operatorname{Aff}(b)(x_1,\ldots,x_{|\alpha|})
   =
   1+x_1+\cdots+x_{|\alpha|}.
   \tag{5.2}
   \]

Compute a reduced Gröbner basis using any fixed effective monomial order.

If \(I_B=P\), reject this choice of \(B\).

Otherwise reduce every \(c_{g,j}\) to its canonical remainder. Reject this choice if any remainder is not a constant nonnegative integer. For surviving choices, write

\[
\operatorname{NF}_{I_B}(c_{g,j})=N_{g,j}\in\mathbb N.
\tag{5.3}
\]

Gröbner-basis computation terminates and supplies these ideal-membership and remainder tests [2,3]. When \(P=\mathbb Q\), the same step is just the test whether the ideal is zero or the whole field.

### 5.4 Why these tests cannot reject an actual free basis

Assume there is an isomorphism

\[
F:\mathcal C\longrightarrow\operatorname{Term}(B)
\]

that sends each selected source term \(b\) to its corresponding primitive \(\beta_b\).

Interpret every \(\beta_b\) as

\[
(x_1,\ldots,x_k)\longmapsto 1+x_1+\cdots+x_k
\]

over \(\mathbb Q\). Composing this interpretation with \(F\) assigns rational values to all the parameters (5.1). Every generator of \(I_B\) evaluates to zero. Therefore a homomorphism \(P/I_B\to\mathbb Q\) exists, so \(I_B\) is proper.

Now put \(K=P/I_B\). By the defining coefficient equations, the universal affine interpretation induces an actual strict symmetric-monoidal functor

\[
A_B:\mathcal C\to\operatorname{Aff}_K(S).
\]

It sends the selected \(b\)'s to (5.2). It also sends the constructed \(e_s,d_s\) to the standard affine deletions and diagonals. Deletion is forced by the empty output. For the diagonal, applying the two counit equations shows that its first and second affine rows are each exactly \(x_1\).

For an ordinary \(B\)-term \(t\), let \(|t|_B\) be its number of primitive nodes, with a constant contributing one. Induction on the term tree gives

\[
\operatorname{Aff}(t)
 =
 |t|_B+\sum_i\operatorname{mult}_i(t)x_i,
\tag{5.4}
\]

where \(\operatorname{mult}_i(t)\) is the number of leaves labelled by input variable \(x_i\). At a primitive root, its contribution is one plus the sum of the interpretations of all its children. This also explains why duplication counts repeated subtrees separately.

Let \(t_{g,j}\) be the \(j\)-th term of \(F(g)\). In the source,

\[
o_{g,j}=t_{g,j}(b:b\in B).
\tag{5.5}
\]

Apply \(A_B\). The left side has constant coefficient \([c_{g,j}]\): its projection is the standard affine output projection. By (5.4), the right side has constant coefficient \([|t_{g,j}|_B]\). Hence

\[
c_{g,j}-|t_{g,j}|_B\in I_B.
\tag{5.6}
\]

This is membership in the ideal itself, not just its radical. It follows from equality in the actual quotient ring \(P/I_B\).

In a proper ideal over \(\mathbb Q\), a constant reduces to itself. Uniqueness of canonical remainder now gives

\[
\operatorname{NF}_{I_B}(c_{g,j})
 =
 |t_{g,j}|_B.
\]

Thus every genuine basis passes (5.3), and the computed integers are exactly the unfolded sizes of its source-generator images.

The affine interpretation is only a necessary filter. It need not distinguish different trees with the same counts; the next stage checks the complete syntax and the source round trips.

## 6. The finite translation search and certificate

### 6.1 Enumerate terms of a specified size

For a finite target signature \(B\), input word \(u\), output sort \(s\), and \(N\in\mathbb N\), define a finite set \(\mathcal T_s(u,N)\) recursively.

At size zero it consists of the input variables of sort \(s\). At positive size \(N\), for each primitive

\[
\beta_b:a_1\cdots a_k\to s,
\]

choose nonnegative integers \(N_1,\ldots,N_k\) with

\[
N_1+\cdots+N_k=N-1
\]

and terms \(t_i\in\mathcal T_{a_i}(u,N_i)\), and form \(\beta_b(t_1,\ldots,t_k)\). For \(k=0\), this contributes its constant exactly when \(N=1\).

The recursive calls all have smaller size. The signature and input variable list are finite, so this is a terminating, exhaustive finite enumeration. Repeated variables, omitted variables, constants, and unary primitives all satisfy the same recursion.

For every surviving \(B\), and every original \(g:u\to v\), choose its \(j\)-th output from

\[
\mathcal T_{v_j}(u,N_{g,j}).
\]

There are finitely many choices over all source generators. A generator with no outputs has the unique empty tuple.

### 6.2 Define both substitutions

Each choice determines a translation \(F\) of raw source diagrams into target tuples: use the selected images of \(g\), and preserve identities, tensor, composition and symmetries.

The reverse translation \(G\) sends

\[
\beta_b\mapsto b,\qquad
\Delta_s\mapsto d_s,\qquad
!_s\mapsto e_s.
\]

It evaluates a target tree by substitution in the cartesian category established in §3, and a tuple by pairing. Thus it is a well-defined strict cartesian functor from the free target.

### 6.3 Check the complete certificate

Accept precisely when all the following finite checks pass:

1. **Source relations:** for every \(f=h\in E\), the target tuples \(F(f)\) and \(F(h)\) are syntactically equal after unfolding.
2. **Source round trips:** for every \(g\in\Gamma\),
   \[
   \mathsf{Eq}_{\mathcal C}\bigl(G(F(g)),g\bigr)=\mathrm{true}.
   \]
3. **Primitive round trips:** for every \(b\in B\),
   \[
   F(b)=\beta_b(x_1,\ldots,x_{|\operatorname{dom}(b)|})
   \]
   syntactically.
4. **Structural round trips:** for every \(s\in S\),
   \[
   F(d_s)=(x_1,x_1),\qquad F(e_s)=().
   \]

The source comonoid laws were checked in (3.3). Naturality for every selected primitive follows from (3.4) and closure under composition and tensor. For an explicit standalone certificate verifier, one can additionally check the finite equations

\[
d_s\circ b=(b\otimes b)\circ d_\alpha,
\qquad
e_s\circ b=e_\alpha
\quad(b:\alpha\to s\in B)
\]

with the same equality program. No universally quantified search over source terms is involved.

Check 1 makes \(F\) descend to \(\mathcal C\). Checks 2–4 make \(GF\) and \(FG\) the identity on their respective presentations' generators. Because both substitutions preserve all term-forming operations, they are the identity on every diagram. This proves soundness of acceptance, including faithfulness and the absence of residual equations on the new primitives.

## 7. Termination and completeness of the decision procedure

The complete algorithm is:

1. Perform §2. Reject if deletion is absent or terminality checks fail.
2. Perform §3 for every sort. Reject if a diagonal search or structural equation check fails.
3. Construct the finite list \(\mathcal L\) in §4.
4. Enumerate every subset \(B\subseteq\mathcal L\), including the empty subset.
5. For each \(B\), compute §5's ideal and remainders; discard that selection if a required test fails.
6. For each remaining selection, enumerate §6's finitely many translations and check the complete certificate.
7. Return the first accepted certificate. If all selections and translations are exhausted, return “no.”

Every step terminates on the promised inputs. There are finitely many reachability calls, each to a decidable finite-net problem; finitely many calls to the terminating equality program; a finite list of candidate subsets; terminating rational polynomial computations; and finite size-bounded term enumerations.

For completeness, suppose a requested isomorphism exists. Section 2 passes for any deletion witnesses. Section 3 finds diagonals and passes all structural checks, for any of its witness runs. By §4.4, one candidate subset maps exactly to a target primitive basis. For that subset, §5.4 proves that all computed size bounds are the actual target sizes. Consequently §6 enumerates those very generator images, and their inverse translations pass every certificate check.

Therefore rejection after exhaustion is also correct. This is a decision procedure, not just an enumeration that terminates on positive instances.

No complexity bound is asserted. In particular, the theorem makes no runtime assumption on the supplied equality program beyond termination.

## 8. Controls and boundary cases

### 8.1 Binary operation with a redundant diagonal application

Take a cartesian wiring presentation with an unconstrained binary operation

\[
m:ss\to s
\]

and a redundant unary name

\[
r:s\to s,\qquad r(x)=m(x,x).
\]

Choose the candidate vocabulary \(B=\{m\}\). Write the raw affine rows as

\[
m(x,y)=c_m+a_mx+b_my,\qquad
r(x)=c_r+a_rx.
\]

The redundant-name equation gives

\[
c_r=c_m,\qquad a_r=a_m+b_m.
\]

The primitive constraints give \(c_m=a_m=b_m=1\). Hence the ideal forces

\[
c_m=1,\quad c_r=1,\quad a_r=2.
\]

The finite target search includes

\[
F(m)=\beta(x_1,x_2),\qquad
F(r)=\beta(x_1,x_1).
\]

With \(G(\beta)=m\) and the source copy/delete terms, all relations and round trips pass. The required positive control is accepted.

For a further redundant name \(q(x)=m(r(x),r(x))\), the same calculation gives constant coefficient \(3\) and variable coefficient \(4\). Its unfolded tree has three primitive nodes even if its drawing refers twice to a single stored \(r(x)\) subterm.

### 8.2 Symmetric wiring without generators

On a nonempty set of sorts, identities and symmetries preserve each sort's wire count. The deletion net cannot reach zero from one token of sort \(s\). In particular, the one-sort control is rejected in §2.

### 8.3 Semilattices

The semilattice theory has an essential binary operation \(m\) satisfying

\[
m(x,y)=m(y,x),\qquad m(x,x)=x.
\]

If it were a free term theory, the syntactic image \(t(x,y)\) of \(m\) would satisfy \(t(x,y)=t(y,x)\). In a syntactic term tree this equality excludes both variables: any leaf labelled \(x\) would become \(y\) at the same position, and conversely. Thus \(t\) would be ground. It could not also satisfy \(t(x,x)=x\). This proves rejection independently of the algorithm.

The affine test also exposes the binary-basis obstruction. Idempotence forces

\[
c_m=0,\qquad a_m+b_m=1,
\]

whereas making \(m\) a primitive would force

\[
c_m=1,\qquad a_m=b_m=1.
\]

That choice produces the unit ideal. All other choices are also rejected, by soundness and completeness of the complete procedure.

A cartesian interpretation alone cannot replace the round-trip and syntax checks.

### 8.4 Why the final syntax checks are indispensable

For an operation subject only to commutativity, the affine assignments

\[
m(x,y)=1+x+y
\]

satisfy that equation. The affine filter therefore need not reject such a candidate. Its proposed free binary interpretation fails the target syntax check because

\[
\beta(x_1,x_2)\ne\beta(x_2,x_1).
\]

The polynomial calculation supplies bounds; it is not asserted to be faithful.

### 8.5 Empty boundaries, constants, and absent fillers

A nullary target primitive counts as one node. Section 4 admits it only when a source term with empty input can be extracted. A target primitive's source preimage guarantees the required ground fillers.

A source generator with empty output contributes no affine rows and no scalar operations. Terminality requires it to be the relevant deletion. Its round trip is still checked.

When \(S\) is empty, only \(I\) remains. The terminality checks require every scalar generator to equal \(1_I\); if they do, the empty target signature gives the required isomorphism.

Multiple input positions of the same sort remain distinct variables throughout. Neither the Petri-net reduction nor the affine size calculation identifies these positions in the final target syntax.

## 9. Relation to Q07 and Q29

The linked Q07 result permits residual laws after changing primitives. Its negative conclusion therefore does not settle this question's requirement of an equation-free target vocabulary. The linked Q29 argument uses additive counts of vertices in ordinary acyclic wiring. Those counts do not directly handle cartesian substitution, which may duplicate or discard a substituted term. [4,5]

The present construction handles the two additional obligations explicitly:

- projection tests and finite reachability recover structural copy/delete terms;
- affine substitution records both a term's node count and its variable multiplicities, so duplication is accounted for when sizes are propagated.

The final verification uses syntactic equality of unfolded term tuples and inverse substitutions. It therefore establishes the exact target requested in Q34.

## 10. Requirement closure

| Requirement | Resolution |
|---|---|
| Total decision with a supplied terminating equality program | §§2–7 |
| Structural operations need not be named | §§2–3 |
| Fixed sorts and strict tensor, composition, and symmetry | §§1, 6 |
| Finite new vocabulary with ordered inputs and one output | §4 |
| Constants and empty boundaries | §§4, 6, 8.5 |
| No residual equations on new operations | Two-sided isomorphism checks in §6 |
| Target diagrams for all source generators | Finite tuple enumeration in §6 |
| Source diagrams for primitives, diagonals, and deletion | Stored candidates and reachability witnesses |
| Finite certification of naturality | §§3.3, 6.3 |
| Equality unfolds references to the same subterm | §§5.4, 6.1 |
| Required positive and negative controls | §8 |
| Distinction from the linked comparison results | §9 |

The recognition question and the requested certification obligations are resolved by the theorem above.

## References

1. Ernst W. Mayr, “An Algorithm for the General Petri Net Reachability Problem,” *SIAM Journal on Computing* 13(3), 441–460, 1984. DOI: [10.1137/0213029](https://doi.org/10.1137/0213029). Used only for the total decision of finite-net reachability.
2. Bruno Buchberger, “A Theoretical Basis for the Reduction of Polynomials to Canonical Forms,” *ACM SIGSAM Bulletin* 10(3), 19–29, 1976. DOI: [10.1145/1088216.1088219](https://doi.org/10.1145/1088216.1088219). [Author-hosted text](https://www3.risc.jku.at/publications/download/risc_388/1976-00-00-A.pdf). Used for effective polynomial canonical forms and ideal computations over a field.
3. SageMath, [“Ideals in multivariate polynomial rings”](https://doc.sagemath.org/html/en/reference/polynomial_rings/sage/rings/polynomial/multi_polynomial_ideal.html). Official implementation documentation, including Gröbner bases, normal reduction, and ideal-membership examples over \(\mathbb Q\).
4. Anthony Hart, [Q07 · Recognizing factors of a diagrammatic theory](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/2750850/docs/research/addressed/Q07.md), supplied comparison, inspected at the specified commit.
5. Anthony Hart, [Q29 · Recovering graphical primitives from composition and equality](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/2750850/docs/research/addressed/Q29.md), supplied comparison, inspected at the specified commit.
