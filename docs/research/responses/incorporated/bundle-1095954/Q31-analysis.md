# Q31-request-01 · Existence and minimum wire alphabet are undecidable

**Existence is Π⁰₁-complete.** Even for two supplied models, one on a singleton, no algorithm decides whether a single finite alphabet realizes their joint equations at every boundary. Every negative instance has a finite, checkable witness. Every positive instance has a faithful product of a subfamily of the supplied models, on at most the product of their palette sizes. [Criterion and construction](#2-the-realizability-theorem) · [Undecidability proof](#11-general-existence-is-undecidable)

**Minimization is independently uncomputable.** Given just one finite model with `d+1` values, it is undecidable whether `d` suffice, even under the promise that the minimum is one of those two numbers. This rules out exact optimization and minimum-table synthesis even when the user supplies a faithful interpretation. [One-model proof](#12-minimization-is-undecidable-even-for-one-supplied-model)

Both reductions use generators with at most two inputs and two outputs. The existence proof turns a tiled rectangle into three distinct closed observations, where any single model has room for two. The converse reconstructs a rectangle from any failed test in an arbitrary wiring. The controls in the request are worked out in §5. For singleton input palettes and for unary processes with scalars, §§6–7 give terminating synthesis algorithms.

## 1. Definitions

Let `C` be the free symmetric monoidal category on the supplied one-sort signature. Its arrows are precisely the finite acyclic wirings specified in the request. The natural number `m` denotes a boundary with `m` ordered wires. An arrow `u:m→n` has an ordered list of `m` input ports and `n` output ports.

Write the supplied interpretations as

\[
A_i(u)\subseteq D_i^m\times D_i^n,
\qquad 1\le i\le k.
\]

Each `D_i` is finite and nonempty. Define equality of parallel diagrams by

\[
u\equiv v
\quad\Longleftrightarrow\quad
\bigwedge_{i=1}^k A_i(u)=A_i(v).
\tag{1}
\]

Let `P=C/≡`. A relational interpretation `B` is **faithful for the joint theory** when, at every boundary,

\[
B(u)=B(v)\quad\Longleftrightarrow\quad u\equiv v.
\tag{2}
\]

Call an interpretation **thin** when it equates every pair of parallel diagrams. This does not mean that all its tables are nonempty. For example, on a singleton alphabet, the signature consisting of one false generator `g:1→2` gives a thin interpretation: diagrams with equal input and output arities are true; every diagram that increases the number of wires is false. There is still only one denotation at each boundary where diagrams exist.

## 2. The realizability theorem

### Theorem 1

The following conditions are equivalent.

1. A faithful interpretation exists on a finite nonempty alphabet.
2. A faithful interpretation exists on a nonempty alphabet, with no finiteness assumption.
3. There are no five diagrams `p,a,b,c,d`, with `a` parallel to `b` and `c` parallel to `d`, such that

   \[
   a\not\equiv b,
   \qquad p\otimes a\equiv p\otimes b,
   \qquad p\otimes c\not\equiv p\otimes d.
   \tag{3}
   \]

4. Some nonempty subfamily of the supplied models has a coordinatewise Cartesian product that is faithful for the joint theory.

If these conditions hold, there is a faithful alphabet of size at most

\[
\boxed{N=\prod_{i=1}^k |D_i|.}
\tag{4}
\]

In the nonthin case, the subfamily can be chosen so that every diagram is either empty in every selected model or nonempty in every selected model.

Thus allowing an infinite alphabet does not create any additional positive instances.

### 2.1 Necessity: a nonempty Cartesian factor cancels

For arbitrary sets `R,S,T`,

\[
R\ne\varnothing
\quad\Longrightarrow\quad
\bigl(R\times S=R\times T\iff S=T\bigr).
\tag{5}
\]

The forward implication follows by projecting onto the second factor; the reverse implication follows by substitution. If `R=∅`, both products are empty for every `S,T`.

Suppose a faithful `B` existed for a source satisfying (3). The first two assertions in (3), together with (5), force `B(p)=∅`. Then

\[
B(p\otimes c)=\varnothing=B(p\otimes d),
\]

contradicting the last assertion of (3). The argument does not use finiteness of `B`'s alphabet.

### 2.2 Sufficiency: select an irredundant subfamily

If the source is thin, every supplied model already has the joint kernel, so condition 4 holds. A singleton alphabet with all generator tables nonempty also realizes this thin theory.

Assume henceforth that the source is nonthin. Remove the individually thin input models; they impose no restrictions on (1). Choose an inclusion-minimal nonempty index set `J` satisfying

\[
\bigcap_{j\in J}\ker A_j=\bigcap_{i=1}^k\ker A_i.
\tag{6}
\]

Every selected model is nonthin. For a diagram `p`, set

\[
S_J(p)=\{j\in J:A_j(p)\ne\varnothing\}.
\tag{7}
\]

Equation (5), applied coordinate by coordinate, gives

\[
p\otimes x\equiv p\otimes y
\quad\Longleftrightarrow\quad
A_j(x)=A_j(y)\text{ for every }j\in S_J(p)
\tag{8}
\]

for every parallel `x,y`.

Suppose `S_J(p)` is nonempty. Choose `j∈S_J(p)`. Since `A_j` is nonthin, some parallel `c,d` satisfy `A_j(c)≠A_j(d)`. Since `A_j(p)` is nonempty, (5) gives

\[
p\otimes c\not\equiv p\otimes d.
\]

The absence of (3) now implies that tensoring with `p` reflects every equality: if `p⊗x≡p⊗y`, then `x≡y`. By (8), `S_J(p)` therefore has the same joint kernel as `J`. Minimality of `J` forces `S_J(p)=J`.

We have proved that, for every `p`,

\[
S_J(p)=\varnothing\quad\text{or}\quad S_J(p)=J.
\tag{9}
\]

### 2.3 The finite construction

Take

\[
D_J=\prod_{j\in J}D_j.
\]

For a generator `g:m→n`, permit a tuple of `D_J`-values exactly when its `j`th coordinates form a permitted tuple of `A_j(g)` for every `j∈J`.

Induction on identities, permutations, tensor products, and serial composition proves

\[
A_J(p)=\prod_{j\in J}A_j(p),
\tag{10}
\]

after the fixed regrouping of boundary coordinates. For composition, the finitely many coordinatewise existential witnesses combine into one tuple of product values. Conversely, a product-valued witness projects to a witness in every coordinate.

Suppose `A_J(p)=A_J(q)`. If this relation is nonempty, projection recovers each `A_j(p)=A_j(q)`. If it is empty, (9) implies that all selected coordinates of `p` and of `q` are empty, so they again agree. Equation (6) then gives `p≡q`. Preservation of source equality follows directly from (10).

This proves sufficiency, the subproduct assertion, and the bound (4). ∎

### Interpretation of the criterion

For each arrow `[p]` of `P`, the maps

\[
[x]\longmapsto[p\otimes x]
\]

must satisfy one of two alternatives **uniformly across all hom-sets**:

- they are injective on every hom-set;
- they are constant on every hom-set.

An arrow cannot erase one source distinction while preserving another. This property is intrinsic to the joint quotient, and Theorem 1 proves that it is sufficient for the finite input class in the request.

## 3. Effective consequences

### 3.1 Every negative instance has a finite certificate

A tuple satisfying (3) is checked by evaluating finitely many diagrams in the supplied finite tables. Enumerate all well-typed tuples `(p,a,b,c,d)` and perform those tests. Theorem 1 proves that this search terminates exactly on the negative instances.

Therefore

\[
\boxed{\text{Nonexistence is recursively enumerable; existence is }\Pi^0_1.}
\tag{11}
\]

The tiling reduction in §11 gives the matching lower bound.

An alternative search uses the `2^k−1` nonempty source subfamilies. Each subproduct automatically preserves source equations. Eliminate a subproduct when a pair of source-inequivalent diagrams has equal product denotations. Nonexistence is certified once every subproduct has been eliminated.

### 3.2 Alphabet bounds do not bound counterexample diagrams

For a palette of size `d`, the number of assignments of relation tables is

\[
2^{\sum_{g:m_g\to n_g}d^{m_g+n_g}}.
\tag{12}
\]

The exponent correctly includes a contribution of one for each scalar generator. By (4), only palettes `1≤d≤N` need be considered for existence or minimization.

Nevertheless, every candidate is subject to a universal test over all parallel diagram pairs. Enumeration detects failure. It does not certify the absence of failure. Neither (4) nor (12) supplies a stopping rule for a successful candidate.

For every given integer `r≥1`, the property “a faithful interpretation exists with at most `r` values” is also `Π⁰₁`: it is a finite disjunction of candidate-validity statements.

### 3.3 Minimum size is computable in the limit

Enumerate all candidate tables with `1≤d≤N`, ordered first by `d`. At each stage, test the next diagram pair against every remaining candidate and delete each candidate whose equality answer differs from the joint answer.

Output the size of the smallest remaining candidate, or `∞` when none remains. This sequence is nondecreasing. It eventually stabilizes at the true minimum, using `∞` for nonexistence. Indeed, there are finitely many candidates, and each incorrect candidate has a finite counterexample. On a positive input, a correct candidate is never deleted.

This is convergence of a computable sequence. It is not a terminating algorithm that announces when the correct finite value has been reached.

## 4. Existence and exact minimization have the same total decidability status

The finite bound permits a stronger conclusion than merely “minimization would follow from a candidate verifier.” An existence oracle itself supplies such a verifier.

### Theorem 2

The following tasks are Turing-equivalent:

1. deciding Q31 existence;
2. deciding kernel inclusion `ker A⊆ker B` for two supplied finite relational interpretations of the same signature;
3. deciding Q31 existence and, on every positive input, returning a faithful interpretation with the smallest alphabet.

Consequently the lower bound in §11 also applies to deciding kernel inclusion and to total decision-and-minimization.

### 4.1 Pairwise kernel inclusion from an existence oracle

First assume `|D_A|≥2` and `|D_B|≥2`. Extend the signature by two unary generators `e,p`.

Define `A⁺` on `D_A⊔{★}` as follows:

- each old generator has exactly its old tuples, with every port value in `D_A`;
- `e` is the identity relation on `D_A`, undefined at `★`;
- `p={(★,★)}`.

Define `B⁰` on `D_B` by keeping the old tables and setting

\[
B^0(e)=\operatorname{id}_{D_B},\qquad B^0(p)=\varnothing.
\]

Then

\[
\boxed{\operatorname{Q31Exists}(A^+,B^0)
\iff\ker A\subseteq\ker B.}
\tag{13}
\]

**Forward direction.** Tensoring with `p` is not constant in the joint theory: `p⊗id₂` and `p⊗swap₂` differ in `A⁺`. By Theorem 1 it must therefore reflect all equalities. Since `p` is empty in `B⁰` and nonempty in `A⁺`, this implies

\[
\ker A^+\subseteq\ker B^0.
\]

For an old diagram `f:m→n`, define

\[
f^e=e^{\otimes n}\circ f\circ e^{\otimes m}.
\]

Its `A⁺`-relation is exactly `A(f)`, regarded as a relation on the larger alphabet; its `B⁰`-relation is `B(f)`. Thus any original `A`-equation becomes an `A⁺`-equation between the corresponding sandwiched diagrams and hence a `B`-equation.

**Reverse direction.** Suppose `ker A⊆ker B`. In particular, emptiness transfers from `A` to `B`. If `A(f)=∅`, then

\[
A(f\otimes\operatorname{id}_2)
=A(f\otimes\operatorname{swap}_2).
\]

The same equation holds in `B`. Since `|D_B|≥2`, the two wiring permutations differ; cancellation therefore forces `B(f)=∅`.

Let `A⁰` be `A` extended with `e=id` and `p=∅`. We have `ker A⁰⊆ker B⁰`:

- equations between diagrams without `p` reduce to original equations after erasing `e`;
- diagrams using `p` are empty in both interpretations;
- if exactly one side uses `p`, emptiness of the other side transfers by the preceding argument.

For every extended diagram `u:m→n`, restricting the `A⁺`-relation to boundary tuples in `D_A^{m+n}` gives exactly `A⁰(u)`. Here is why this restriction assertion is valid despite relational composition: any valid valuation at a `p` vertex has value `★` on both adjacent wires. Along its maximal chain of `p` vertices and identity wires, it either meets an old generator or `e`, which forbids `★`, or reaches an input and an output boundary. Acyclicity excludes a closed chain. Thus no diagram using `p` has a valid valuation whose entire boundary lies in `D_A`. A diagram without `p` restricts to its old evaluation with `e` erased. Scalar generators and empty boundaries satisfy the same argument.

Consequently `A⁺(u)=A⁺(v)` implies `A⁰(u)=A⁰(v)`, hence `B⁰(u)=B⁰(v)`. The model `A⁺` itself is therefore faithful for the joint theory of `{A⁺,B⁰}`. This proves (13).

The remaining palette cases are as follows.

- If `|D_A|=1<|D_B|`, inclusion fails: `A` equates `id₂` and `swap₂`, and `B` does not.
- If `|D_A|≥2` and `|D_B|=1`, inclusion is equivalent to existence for `{A,B}`. For necessity, a minimal synchronized faithful subfamily from Theorem 1 must retain `A`, since `B` cannot distinguish the permutations. It cannot also need `B`: in a synchronized subfamily, a singleton-valued relation is determined by the emptiness of the other relation, so `B` contributes no further distinctions. Sufficiency follows by using `A` itself.
- If both palettes are singletons, the finite support test in §6 decides inclusion directly, using the implication `τ_A(S)=τ_A(T) ⇒ τ_B(S)=τ_B(T)`.

Thus a Q31 existence oracle decides pairwise kernel inclusion in every case.

### 4.2 Existence from pairwise kernel inclusion

Enumerate the nonempty subsets `J⊆{1,…,k}` and form the explicit subproduct `A_J`. It is faithful precisely when

\[
\ker A_J\subseteq\ker A_i\qquad\text{for every }i.
\tag{14}
\]

The reverse inclusion from the joint kernel into `ker A_J` is automatic. Theorem 1 guarantees that some `J` passes (14) exactly on positive inputs. There are finitely many subsets and finitely many pairwise tests per subset.

### 4.3 Exact synthesis from the existence oracle

First query existence for the original family. On a negative answer, report nonexistence. On a positive answer, use §4.1 and (14) to find one faithful subproduct `P`.

Enumerate alphabets of sizes `1,…,|D_P|` in increasing order, and every assignment of tables on each alphabet. A candidate `C` is faithful exactly when

\[
\ker P\subseteq\ker C
\quad\text{and}\quad
\ker C\subseteq\ker P.
\]

Both tests are supplied by the existence oracle. The first successful candidate is minimal, and `P` guarantees that the search succeeds. Conversely, a total decision-and-minimization algorithm directly decides existence. ∎

For the stronger promise of one supplied model, §12 gives a separate reduction to the minimum size.

## 5. Checks against the controls and useful positive cases

### 5.1 One supplied model

The supplied model itself is faithful. Theorem 1 gives the same upper bound as the request. It does not imply that this model is minimal.

### 5.2 Structural permutations alone

If every supplied palette is a singleton, the joint theory is thin and its minimum is one. Otherwise its equality is equality of wire permutations, and its minimum is two. A nonidentity permutation moves an input position; assigning one of two values to that position and the other value to all other positions distinguishes it from the identity. A singleton cannot distinguish a transposition.

### 5.3 Total functions, and a slightly larger positive class

If all generator tables in a model are total relations from inputs to outputs, every diagram is total, by induction on serial composition and tensor product. Since the palette is nonempty, every diagram relation is nonempty. Therefore a family of such models has synchronized nonemptiness, and its full Cartesian product is faithful.

This proves the total-function control and also covers nondeterministic total relations. The dual statement holds when every generator in each model is surjective onto its output tuples: evaluate backward through a topological order.

Merely requiring the individual generator tables to be nonempty is insufficient. Composing two nonempty partial relations may produce the empty relation.

### 5.4 Opposite scalar truth values

Let `s=(true,false)` and `t=(false,true)`. Take

\[
p=s,\quad a=\operatorname{id}_0,\quad b=s,
\quad c=\operatorname{id}_0,\quad d=t.
\]

Then `a≢b`, `p⊗a≡p⊗b`, and `p⊗c≢p⊗d`. This is a certificate of the form (3). It agrees with the four-joint-scalars versus two-single-model-scalars argument in the request.

### 5.5 Opposite empty unary relations

For the unary negative control, put `h=g∘f` and choose

\[
p=f,\quad a=\operatorname{id}_1,\quad b=f,
\quad c=\operatorname{id}_1,\quad d=h.
\]

The three tests in (3) again hold. Thus Theorem 1 detects the obstruction despite the absence of any nonidentity scalar diagram.

### 5.6 A subproduct need not minimize the alphabet

Take one unary generator `g`. Interpret it as a 2-cycle in the first model and a 3-cycle in the second. The full product uses six values.

A five-value interpretation, consisting of a disjoint 2-cycle and 3-cycle, has the same joint theory. In a model where `g` is a permutation of order `r` on at least two values, every unary diagram is a wire permutation together with a power of `g` on each input wire. Equality requires the same wire permutation and equality of the powers modulo `r`. Different wire permutations are distinguished by varying the independent input values. Hence the two supplied models jointly require exponents modulo six, exactly as the five-value interpretation does.

Five is minimal. The source satisfies `g⁶=id₁` and distinguishes `gʲ` from `id₁` for `1≤j<6`. Any faithful relational interpretation must therefore assign `g` an invertible relation of exact order six. An invertible relation is the graph of a bijection: from a two-sided relational inverse, existence and uniqueness of the image and preimage follow from the two identity equations. A permutation on at most four values has cycle-length partition of total at most four, so its order cannot be six. A 2-cycle and a 3-cycle realize order six on five values.

Thus the minimum is five, although the only faithful subproduct of the two supplied models uses six values.

## 6. Complete algorithm when every supplied palette is a singleton

Any faithful palette must then also be a singleton, because the source equates `id₂` and `swap₂`. Furthermore, if a faithful interpretation exists, one supplied model already is faithful. To see this, use Theorem 1. In a synchronized subfamily, all singleton interpretations have the same truth value on every diagram, so any one member has the subfamily's joint kernel. In the thin case, every supplied model is faithful already.

For each generator `g:m_g→n_g`, set

\[
\delta_g=n_g-m_g.
\]

For a set `S` of generator symbols, let

\[
\tau(S)_i=\bigwedge_{g\in S}A_i(g).
\tag{15}
\]

The empty conjunction is true. A singleton model evaluates a diagram as the conjunction of the truth values of its generator symbols; repetition does not change the result.

### When can two symbol sets occur at the same boundary?

There are parallel diagrams using exactly the symbol sets `S,T` if and only if positive integers `x_g` for `g∈S` and `y_g` for `g∈T` satisfy

\[
\sum_{g\in S}\delta_gx_g
=\sum_{g\in T}\delta_gy_g.
\tag{16}
\]

Necessity follows by counting the change in wire number. For sufficiency, sequentially apply the selected multiset of generators on a sufficiently large number `M` of initial wires, tensoring with identities on the unused wires. Choose the same `M` large enough for both sequences. Equation (16) makes the final arities equal. This construction covers generators with zero inputs, zero outputs, and zero total ports.

There is a particularly simple finite test for (16). Form the list

\[
C=(\delta_g:g\in S)\mathbin{+\!+}(-\delta_g:g\in T).
\]

A strictly positive solution to the homogeneous equation exists exactly when either all coefficients are zero or the list has both a positive and a negative coefficient.

For the mixed-sign case, put `P=sum of the positive coefficients` and `Q=sum of the absolute values of the negative coefficients`. Assign multiplicity `Q` to every positive coefficient, `P` to every negative coefficient, and one to each zero coefficient. The signed sum is `PQ−QP=0`. If there is only one nonzero sign, no strictly positive solution exists.

### The finite decision test

For each supplied model `i`, examine all pairs `S,T` passing the sign test. It is faithful exactly when

\[
\tau(S)\ne\tau(T)
\quad\Longrightarrow\quad
\tau(S)_i\ne\tau(T)_i.
\tag{17}
\]

There are only `2^{2|Σ|}` pairs of symbol sets. If a model passes, return its tables and the minimum one. If every model fails, no faithful interpretation exists on any alphabet.

The accompanying `q31_singleton.py` implements this test, returns explicit counterexamples for rejected input models, and has no external dependencies.

## 7. Complete algorithm for unary processes and scalar generators

Assume every generator has type `1→1` or `0→0`. Arbitrary finite input palettes and arbitrary unary relation tables are allowed.

### Theorem 3

For this signature class, equality and inclusion of the diagram kernels of supplied finite models are decidable. Consequently Q31 existence and exact minimum-palette synthesis are decidable.

### 7.1 Joint unary transition monoid

To compare `r` input models with one candidate, list all `q=r+1` models as `C₁,…,C_q`, with palette sizes `d₁,…,d_q`. Generate the finite monoid

\[
M=\left\langle
\bigl(C_1(g),\ldots,C_q(g)\bigr):g:1\to1
\right\rangle
\subseteq\prod_{j=1}^q\operatorname{Rel}(D_j).
\tag{18}
\]

Include the tuple of identities. Closure under relational composition computes `M`; write `K=|M|`. We have

\[
K\le 2^{\sum_jd_j^2}.
\]

A breadth-first search assigns to each monoid element a word of length at most `K−1`.

### 7.2 Normalize a pair of diagrams

Ignoring scalars temporarily, every diagram is a collection of unary paths followed by a wire permutation. Normalize a pair by applying the inverse output permutation of its first diagram to both. The pair then has relations

\[
L=\{(x,y):\forall j,\ R_j(x_j,y_j)\},
\]

\[
R=\{(x,y):\forall j,\ S_j(x_j,y_{\pi(j)})\},
\tag{19}
\]

where each `R_j,S_j` is a coordinate of an element of `M`. The cycles of `π` partition the boundary indices. Each cycle supplies a pair of relations, and the full pair is their tensor product after a simultaneous reordering of boundary ports.

For each model, record one of five statuses:

| Status | Left relation | Right relation | Equality |
|---|---|---|---|
| `00` | empty | empty | equal |
| `01` | empty | nonempty | unequal |
| `10` | nonempty | empty | unequal |
| `11=` | nonempty | nonempty | equal |
| `11≠` | nonempty | nonempty | unequal |

### 7.3 Equality on a nontrivial permutation cycle

For a cycle of length at least two, assume every unary factor is nonempty. The two cycle relations agree if and only if, at every cycle position `j`,

\[
R_j=\operatorname{dom}(R_j)\times\operatorname{ran}(R_j),
\quad
S_j=\operatorname{dom}(S_j)\times\operatorname{ran}(S_j),
\tag{20}
\]

\[
\operatorname{dom}(R_j)=\operatorname{dom}(S_j),
\quad
\operatorname{ran}(S_j)=\operatorname{ran}(R_{\pi(j)}).
\tag{21}
\]

To prove necessity, project (19) onto `(x_j,y_j)`. The left projection is `R_j`. On the right these two variables belong to different independent factors, so the projection is a Cartesian rectangle. Interchanging the two sides proves the same assertion for `S_j`. Projection onto individual variables gives (21). Conversely, (20) and (21) make both cycle relations the same product of unary marginal sets.

For a one-element cycle, directly compare the two unary relations. If some factor is empty, compute the two nonemptiness bits directly; no rectangle test is needed in that coordinate.

### 7.4 All cycle lengths are handled by a finite automaton

A cycle is a cyclic word over the finite alphabet `M×M`. For each fixed first letter, a finite scan stores:

- the most recent letter;
- one bit for whether the length has reached two;
- for each model, the conjunction of left nonemptiness tests, the conjunction of right nonemptiness tests, and the conjunction of the conditions in (20)–(21) checked so far.

The final transition checks the marginal condition from the last letter back to the first. There are at most `2K²8^q` scan states for a fixed first letter. Reachability therefore computes all attainable vectors of cycle statuses without imposing a guessed cycle-length cutoff. Every attainable vector has a witness cycle of length at most `2K²8^q`; one-element cycles are also checked directly.

### 7.5 Combine cycles by finite closure

Tensor combination of statuses is determined as follows. The left and right nonemptiness bits combine by conjunction. If both resulting products are nonempty, equality holds precisely when it held in every factor. If both are empty, the resulting relations are equal regardless of individual factor equalities. If exactly one is empty, they differ.

Thus vectors of statuses form a finite monoid of size at most `5^q`. Close the attainable cycle vectors under its multiplication. A discrepancy exists exactly when an attainable vector makes

\[
\left(\bigwedge_{i=1}^{r}\operatorname{Equal}(s_i)\right)
\not\Longleftrightarrow
\operatorname{Equal}(s_{r+1}),
\tag{22}
\]

where `Equal` holds for `00` and `11=`. Replace the biconditional with an implication to test kernel inclusion.

Scalar generators contribute a finite monoid of Boolean truth vectors under conjunction. Compute that monoid, allow independent scalar products on the two diagrams, and combine their statuses with the unary statuses. Every scalar product has a representative using each scalar symbol at most once.

All closures described here are finite and effective. This proves the candidate-verification part of Theorem 3.

A loose explicit counterexample bound is

\[
\boxed{\text{boundary width}\le 2K^2 40^q,}
\tag{23}
\]

with at most `K−1` unary generators on each path, plus the scalar products. The finite closure uses at most `5^q` cycle vectors, and each cycle needs at most `2K²8^q` positions. The implementation uses finite-state closure rather than enumerating everything up to (23).

### 7.6 Minimum synthesis

Use Theorem 1's bound `N`. Enumerate palettes `d=1,…,N` in increasing order and every assignment of unary and scalar tables on each. Apply the terminating verifier just proved. The first passing candidate has the minimum palette size. If every candidate fails, report nonexistence.

The accompanying `q31_unary.py` implements candidate verification, counterexample extraction, and this exhaustive minimization procedure. Its termination is proved above; its worst-case search may be large.

## 8. Why two tempting replacements for the general problem are invalid

### 8.1 Ordinary finite-algebra identities are different

Take the signature `μ:2→1`, with no copying or deletion generators, interpreted on `{0,1}` as AND in one model and XOR in another. Every diagram is a forest that partitions its input positions among its ordered output positions. Both interpretations equate two diagrams exactly when these ordered partitions agree:

- XOR distinguishes different input blocks by assigning one input value one and all the others zero;
- AND distinguishes them by assigning one input value zero and all the others one.

Yet their ordinary algebra identities differ: AND is idempotent and XOR is not. The repeated variable in `μ(x,x)=x` requires copying, which is not present in this signature. Replacing the specified diagram kernel with the ordinary equational theory of a finite algebra changes the problem.

### 8.2 A finite number of answers at each boundary does not give a stopping theorem

At a fixed boundary `m→n`, there are at most

\[
\prod_i2^{|D_i|^{m+n}}
\]

joint denotations. The boundary of an intermediate subdiagram can nevertheless be arbitrarily large, and new denotations at the fixed outer boundary can be reached through those intermediate boundaries. Finiteness of the outer answer set alone does not certify that an enumeration has found every reachable answer. The unary argument supplies an effective width and path-length bound. A computable counterexample size bound for arbitrary input families and candidate tables would decide candidate validity by finite search, then decide existence by (4), contradicting §11.

## 9. A precise reduction to a support-language problem

Scalar truth with freely available endpoints also gives a reduction to existence.

Suppose two finite models `A,B` have generators

\[
\eta:0\to1,\qquad\epsilon:1\to0
\]

interpreted in both models as all possible values. Ask whether every scalar diagram has the same truth value in the two models. Add a new scalar `z:0→0`, false in both, and supply the resulting two models as a Q31 instance.

Then

\[
\boxed{\text{the Q31 instance is positive}
\iff\text{the two original scalar languages agree}.}
\tag{24}
\]

If a scalar `w` differs between the models, the joint scalar denotations of `id₀,z,w` are three distinct Boolean pairs. One relational model has only two scalar relations, so it cannot be faithful.

Conversely, if all scalar truth values agree, close any diagram `f:m→n` by

\[
\widehat f=\epsilon^{\otimes n}\circ f\circ\eta^{\otimes m}.
\]

This scalar is true exactly when `f` is nonempty. Thus all diagram nonemptiness answers agree in the two models, including after adjoining `z`. Their Cartesian product is faithful by §2.3.

The construction in §11 also proves that this endpoint-completed scalar agreement problem is Π⁰₁-complete. Take its two models before adjoining `z`, with the drain as `ε`, and add a state `η` allowing every value in both models. In the absence of a tiled rectangle, cut each `η` out of a scalar diagram and regard its outgoing wire as a free input. The simultaneous assignment in §11 uses the boundary-error value on every such input, which each `η` can supply. Both models therefore accept every scalar. A tiled rectangle already gives a distinguishing scalar in the original signature. Enumeration of distinguishing scalars proves the upper bound.

## 10. What the automata literature does and does not establish

Scalar evaluations have the local semantics of ordered edge-state DAG automata: an edge is assigned a state, and each labelled vertex checks its ordered incident-state tuple. This is the model in Blum and Drewes, *Language theoretic properties of regular DAG languages*, Definition 2.3. They prove polynomial-time equivalence for their deterministic subclass, and explicitly ask in §8 whether equivalence of nondeterministic DAG automata is decidable. [1]

Theorem 4 below derives the Q31 lower bound directly from rectangle tileability. It uses ordered ports and tests all open boundaries and disconnected wirings allowed by this request.

Anantharaman, Narendran, and Rusinowitch prove an undecidability theorem for a term-DAG formalism with acceptance tested at a single root. Their definitions also identify equal ground subterms. [2,3] Chiang and coauthors explicitly distinguish that formalism from edge-state DAG automata. [4]

Identification of equal subterms alone is not enough to reject a universality reduction: an accepting assignment on the maximally identified quotient pulls back to a less identified term DAG. The missing step is a construction preserving the single-root final-state test when Q31 quantifies over every boundary and permits several final tests whose predecessor diagrams can be incident to the same earlier wires. No such construction is proved here. Therefore the term-DAG theorem is not used as an undecidability theorem for Q31.

The planar crossover result linked by the request has different input and semantics: it fixes a palette and asks for a planar implementation of a boundary relation. Q31 permits swaps structurally and asks for preservation and reflection of every equation while choosing the palette. No reduction between the two is supplied here.

### References

1. Johannes Blum and Frank Drewes, **Language theoretic properties of regular DAG languages**, *Information and Computation* 265 (2019), 57–76. Definition 2.3, Theorem 7.10, and §8. [Author PDF](https://people.cs.umu.se/drewes/biblio/ps-files/DAGLanguages-j.pdf); [DOI](https://doi.org/10.1016/j.ic.2017.07.011).
2. Siva Anantharaman, Paliath Narendran, and Michaël Rusinowitch, **Closure properties and decision problems of dag automata**, *Information Processing Letters* 94(5) (2005), 231–240. [DOI](https://doi.org/10.1016/j.ipl.2005.02.004).
3. The same authors, **Tree vs Dag Automata**, *UNIF 2005 proceedings*, printed pp. 93–104, especially Definition 1 and Remarks 3(iii). [Proceedings PDF](https://staff.fmi.uvt.ro/~mircea.marin/papers/XMLQuery.pdf).
4. David Chiang, Frank Drewes, Daniel Gildea, Adam Lopez, and Giorgio Satta, **Weighted DAG Automata for Semantic Graphs**, discussion of earlier DAG-automaton definitions. [Author PDF](https://www.cs.rochester.edu/u/gildea/pubs/chiang-cl18.pdf).

## 11. General existence is undecidable

**Theorem 4.** It is undecidable whether two explicit finite input models have a faithful single interpretation. Existence is `Π⁰₁`-complete under computable many-one reductions. The lower bound already holds when one supplied palette is a singleton and every generator has at most two inputs and two outputs.

We reduce existence of a finite tiled rectangle to **failure** of representability. A Wang tile has four oriented edge colors. The tiling problem asks whether a nonempty finite rectangle of unit squares admits a tiling with matching internal colors and white on all its exterior edges. Tile orientations are fixed. Yang's Lemma 3.2 maps a Post correspondence instance effectively to this problem with some horizontal strip tiles. Subdivide each strip into unit squares, giving each internal seam a fresh nonwhite color specific to that strip type and seam position. The new colors force every strip to reassemble, including at the boundary. A rectangle can be enumerated and checked, and the halting problem many-one reduces to Post correspondence. Hence white rectangle tileability is recursively enumerable complete. [Forster, Heiter and Smolka, *Verification of PCP-Related Computational Reductions in Coq*](https://www.ps.uni-saarland.de/Publications/details/ForsterEtAl:2017:PCP.html) · [Jed Yang, *Rectangular tileability and complementary tileability are undecidable*, Lemma 3.2](https://mathcs.bethel.edu/yang/papers/decide.pdf)

### The two finite tables

For each tile and each choice of four Boolean boundary flags left, right, top, bottom, introduce one cell generator. Its *label* consists of the tile and the four flags. It has a west input unless left is flagged and a north input unless top is flagged, in that order when both exist. Every cell has two output ports. The other generators are a drain and a test, both of type `1→0`, and a scalar `z:0→0`. Model A is a singleton with all tables true except `z`.

The palette of model B consists of a boundary-error value ⊥ and records with the following fields.

1. The cell label.
2. Its own color in a fixed set of 161 colors.
3. The west predecessor's own color, or a missing-value symbol.
4. The north predecessor's own color, or a missing-value symbol.
5. An error bit.

Given **any** tuple on its input ports, a cell chooses its own color freely and emits two copies of the same record. It writes its actual label and the predecessor colors read from its inputs, using the missing-value symbol for an absent port or ⊥. It sets its error bit exactly when at least one of the following holds.

- An input is ⊥ or carries an error bit.
- An exterior edge of its tile, as indicated by a flag, is not white.
- At its west input, a predecessor record has a different top or bottom flag, has its right flag set, or has east edge color different from the current west edge. At its north input the analogous conditions compare the left and right flags, forbid a bottom flag, and compare the predecessor's south edge with the current north edge.
- Both input ports exist and their records fail the following check. The north-predecessor field of the west record and the west-predecessor field of the north record must both be present and equal. An input of ⊥ fails this check as well.

The drain accepts every value. The test accepts every value except a record with bottom and right both flagged and error bit zero. The scalar `z` is false. All of these are finite explicit tables that can be listed from the tileset. In particular, an error can never prevent a cell from emitting a record.

### Every tiled rectangle yields an obstruction

For a tiled rectangle, place its cells with their actual boundary flags. Feed each required west or north port from one output of the corresponding neighbor. Two copies suffice for the neighbor to its east and the neighbor to its south. Feed one free output of the southeast corner to a test and every remaining free output to a drain. This is an acyclic scalar diagram. At every interior cell the two predecessor paths in the color check reach the same northwest cell, whose output copies carry its single chosen color. In topological order every error bit is zero under every assignment of cell colors. The test rejects the southeast record. Thus this scalar has joint value (true,false). The empty wiring and `z` give (true,true) and (false,false). At boundary `0→0` a single relational model has just two possible values. Thus no palette can distinguish all three joint values.

### An arbitrary failed test would give a tiled rectangle

For the converse, fix any finite wiring without `z`. Give each boundary input value ⊥, and suppress identity wires and structural permutations by following each wire to its incident ports. In the undirected graph on cell occurrences joined by a wire, each occurrence has at most four distinct neighbors. A radius-four ball contains at most `1+4+12+36+108=161` vertices. Greedily color the fourth power of this graph with 161 colors. Distinct cells at distance at most four now have different colors. Use these choices to compute all cell records in topological order, before checking the terminals. The same assignment serves every test and every connected component.

Call a cell *good* if its error bit is zero in this assignment. Every predecessor port of a good cell receives the record of an actual good cell. In particular a boundary input could only have supplied ⊥. Write W and N for the west and north predecessor functions where their ports exist. If a good cell v has both, the flag checks ensure that N(Wv) and W(Nv) both exist. They are at undirected distance at most four via v. Equality of their colors therefore forces the two paths to reach the same occurrence.

$$N(Wv)=W(Nv).$$

We prove in topological order that the predecessors of a good cell v furnish a finite rectangular array R(v) with v at its southeast corner. Its last-column deletion is R(Wv) if Wv exists, and otherwise its width is one. Its last-row deletion is R(Nv) if Nv exists, and otherwise its height is one. Neighboring entries meet along their actual W or N wire, so their tile colors match. With no predecessors take the single cell. With only W, the west predecessor has the same top flag, hence its array has height one. Append v to that row. With only N, append v to the single column by the same argument using the left flag. With both predecessors, R(Wv) with its last row omitted and R(Nv) with its last column omitted are the very same array R(N(Wv)) by induction and the displayed equation. The two predecessor arrays therefore form a rectangle missing exactly its southeast entry. Insert v there. This proof compares indexed arrays and allows an occurrence to appear at more than one index. Reading off the tile labels still gives matching tiles at each pair of adjacent positions.

The top and left flags coincide with the first row and first column by the predecessor rules. The bottom flag is constant along each row, and the right flag is constant along each column. A cell serving as a north predecessor cannot be bottom and a cell serving as a west predecessor cannot be right. If v has both bottom and right flagged, its last row and column are therefore the bottom and right boundaries of this array. All four exterior sides are white by the local check, including for width or height one. For example, a cell flagged on all four sides gives a one-cell rectangle precisely when its four edges are white. At a square whose northwest paths end at distinct cells, the chosen coloring sets the error bit even if those two cells have identical tile labels. A test rejecting under our assignment would receive a good southeast cell and certify a tiled rectangle.

If there is no tiled rectangle, every test accepts under this one assignment. Drains always accept, and unrestricted boundary outputs take their computed values. Thus **every** diagram without `z`, at every boundary, is nonempty in B. Every diagram with `z` is empty in both models. It follows that at a given boundary the A-answer is the single allowed tuple exactly when the B-answer is nonempty. Consequently B already realizes the joint kernel.

This gives a computable reduction from the complement of rectangle tileability to existence. Together with §3.1 it proves Theorem 4. In particular even the yes/no decision is uncomputable, and the total minimum-palette synthesis specified by the request is uncomputable as well. ∎

**Without scalar generators.** On the nonempty tile libraries produced by the reduction, replace `z` with an everywhere-empty effect `e:1→0` in both models. Compose a top-left cell of type `0→2` with `e⊗drain` to obtain the common false scalar. Every wiring using `e` is empty and the proof applies to all other wirings verbatim.

## 12. Minimization is undecidable even for one supplied model

**Theorem 5.** One can compute from each tileset a single finite model C and an integer d such that its minimum faithful palette is d if the tileset admits no white rectangle and d+1 otherwise. The input model itself witnesses existence in every case. Even deciding whether one state can be saved is therefore undecidable.

Call the tile, drain and test symbols of Theorem 4 the *old* symbols, and use their interpretation in B. Each old symbol has at least one port. We use two properties proved above. With no white rectangle, every old wiring has a nonempty B-relation. With a white rectangle, some closed old wiring w has empty B-relation.

Let S be the product of B's palette with the two-element set of tags {0,1}, and put d=|S|. Define a model R on S. An old generator permits exactly the tuples whose first coordinates are permitted by B and whose tags agree at every incident port. For a generator with a single incident port both tags are allowed whenever B permits its first coordinate. Add a state c_s of type 0→1 and an effect t_s of type 1→0 for each s in S, both with the singleton table {s}.

The **single supplied model** C has palette S together with one new value `★`. Each old table is its R-table together with the tuple having `★` at every port. The state and effect tables are the same singletons as in R. Write z for the composite of a named state with a differently named effect, a false scalar in both models (d ≥ 2). This specifies explicit tables.

### The equations force the only possible palette of size d

The scalar t_s composed with c_u is true exactly for s=u. A faithful interpretation preserves truth and falsity of each scalar because truth is equality with the empty identity wiring. Choose one witness from each intersection of the interpreted state c_s with the effect t_s. Off-diagonal falsity forces all d witnesses to be distinct. If the palette has exactly d elements, these witnesses exhaust it, and off-diagonal falsity forces each state and each corresponding effect to contain only its own witness. Identify that point with s.

For every old generator, feed named states to all its inputs and named effects to all its outputs. The resulting scalar observes exactly membership of that particular S-valued tuple in the generator's C-table. Since the generator has at least one port, that membership is precisely its R-table entry. Thus the only possible faithful interpretation on d points, up to renaming, is R. All smaller sizes are ruled out by the same witnesses. The remaining question is whether R has exactly the kernel of C.

If a white rectangle exists, the closed old witness w is true in C because every wire can carry `★`. It is false in R because every R-assignment would project to a B-assignment. Since z is false in both, R equates w with z while C separates them. Hence the minimum is d+1.

### Recovering the relation on the extra point when there is no rectangle

Assume now that no white rectangle exists. In a wiring f, take connected components of the undirected wire-and-port incidence graph, following identities and permutations as wires. A straight boundary wire alone is a component. A component containing an old generator either carries only S-values or only `★` in a C-assignment, since this holds at each generator. The same dichotomy holds for a bare wire. A component incident to a named state or effect must carry S-values.

Every component carrying `★` can be evaluated over S after freeing its boundary. Indeed, it contains no named state or effect, hence it is an old wiring. Its B-relation is nonempty by the no-rectangle case, and any one constant tag lifts a B-assignment to R. Changing these components independently gives the following two facts. The C-relation of f is nonempty exactly when the R-relation is, and its restriction to all-S boundary tuples equals the R-relation. For the restriction, only closed components could have carried `★` in a C-assignment with all-S boundary.

It remains to recover the mixed boundary tuples from the R-relation alone. Suppose R(f) is nonempty. Project every boundary tuple in R(f) to its tag vector. A boundary position has variable tag (it attains both tags) exactly when its component is free of named states and effects. Each component has a common tag, a named state or effect fixes it, and an unpinned component can change its tag independently of every other component while keeping its first coordinates. Among variable positions, two tags agree on every vector exactly when those positions belong to the same component. Thus the partition of all variable positions into unpinned components can be read from R(f), including components with just one boundary port.

Now a tuple over `S ∪ {★}` belongs to C(f) exactly when both conditions hold.

- Its `★` positions form a union of blocks of that partition.
- There is a tuple in R(f) agreeing with it at every position whose value lies in S.

A C-assignment implies the first condition by propagation throughout components and the second by replacing the components carrying `★` with S-assignments. Conversely take the R-assignment for the extension and change every selected component to `★` throughout. Its tables permit the change because the selected components contain no named states or effects. This realizes the tuple. The same argument applies to empty boundaries, with their empty partition.

Consequently equality of R-relations implies equality of C-relations, including the case of empty relations. Equality of C-relations implies equality of R-relations by restriction. R is faithful and realizes the lower bound d, proving the theorem. ∎

With the finite-candidate upper bound in §3.2, the decision “given a model and an integer r, does a faithful palette of size at most r exist?” is therefore Π⁰₁-complete already for single-model inputs. In this promise class the existence decision is always affirmative, while the requested minimum and minimum-table synthesis are both uncomputable.

## 13. Conclusions for Q31-request-01

| Requirement or issue | Result |
|---|---|
| Characterize when a single relational interpretation exists | Theorem 1: exact tensor-cancellation criterion |
| Determine whether infinite alphabets can help | No; every positive instance has a finite subproduct realization |
| Bound the palette required on positive inputs | At most `∏ᵢ|Dᵢ|` |
| Produce finite checkable evidence of nonexistence | Five diagrams satisfying (3); enumeration halts on every negative input |
| Distinguish existence decision from total exact minimization | Theorem 2: Turing-equivalent tasks |
| Decide singleton input families and synthesize a minimum | §6, executable solver, minimum one on positive inputs |
| Decide unary/scalar signatures and synthesize a minimum | §7, executable solver and finite verification bound |
| Verify the request's positive and negative controls | §5 |
| Decide existence for arbitrary arities | Undecidable, already for two models. Theorem 4 gives Π⁰₁-completeness. |
| Compute the minimum on inputs guaranteed to admit a solution | Undecidable even for one model and two consecutive possible minima, by Theorem 5. |
| Synthesize minimum tables in general | Uncomputable even with a supplied faithful model, since the output gives the minimum size. |

## 14. Executable files and verification

The two Python programs implement the terminating algorithms of §§6–7. Each documents its JSON input and uses only the standard library. Run the following commands from the directory containing the response. [Singleton palettes](q31_singleton.py) · [Unary processes and scalars](q31_unary.py)

Run their built-in checks with:

```bash
python3 q31_singleton.py --self-test
python3 q31_unary.py --self-test
```

The singleton suite has 12 tests. The unary suite has 22 tests, including exhaustive checks of the nontrivial cycle criterion for all 65,536 width-two pairs of Boolean relation factors, direct evaluation of returned counterexamples, the two negative controls, structural minimum two, and equivalence of the five- and six-value interpretations in §5.6. A separate case requires the tensor-status closure to find a discrepancy after every individual cycle and scalar test passes. These finite checks test the implementations; Theorem 3 supplies the proof for arbitrary widths.

For a complete unary/scalar minimization example:

```bash
python3 q31_unary.py minimize - <<'JSON'
{
  "models": [
    {"size": 2, "unary": {}, "scalars": {}},
    {"size": 3, "unary": {}, "scalars": {}}
  ]
}
JSON
```

This returns a faithful interpretation with minimum size two. To run the unary negative control through the singleton solver:

```bash
python3 q31_singleton.py <<'JSON'
{
  "signature": {"f": [1, 1], "g": [1, 1]},
  "models": [
    {"f": true, "g": false},
    {"f": false, "g": true}
  ]
}
JSON
```

This returns nonexistence and explicit parallel-diagram counterexamples for both supplied models. By §6, rejecting both models proves that no alphabet of any size can realize this joint theory.
