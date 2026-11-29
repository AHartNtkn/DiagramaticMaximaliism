# Q42-request-01 · Recognizing finite intrinsic depictions is undecidable

**Existence of a finite code is decidable for each specified quotient. The guarantee for all quotients of one subject is co-recursively enumerable complete under the input promise.** A negative subject eventually yields an explicit tuple orbit, equivalence relation and finite obstruction. On a positive subject the same fixed-quotient algorithm constructs the requested formula and bounds for any quotient supplied to it.

Sections 2–5 compute the real elements algebraic over a quotient class and check whether fixing them fixes the class. Section 6 enumerates failures. Sections 7–8 give a binary decision under trivial real algebraic closure and the benchmark examples. Section 10 proves the matching lower bound by reducing periodic tiling to failure of weak elimination of imaginaries. Every output of the reduction has strong amalgamation and trivial real algebraic closure.

## 1. Setting and notation

Let `L` be the input finite relational signature, let `F` be the finite list of forbidden induced structures, and write

\[
\mathcal K=\operatorname{Forb}_{\mathrm{ind}}(\mathcal F).
\]

Assume exactly the original promises: joint embedding, amalgamation for embeddings preserving and reflecting every relation, and finite members of arbitrarily large size. Let `M` be the countable Fraïssé limit, and put

\[
G=\operatorname{Aut}(M).
\]

For a finite set `A` of elements of `M`, write

\[
G_{(A)}=\{g\in G:\forall a\in A,\ g(a)=a\},
\qquad
G_{\{A\}}=\{g\in G:g[A]=A\}.
\]

These are respectively the pointwise and setwise stabilizers. For a tuple `a`, `G_a` means the pointwise stabilizer of all its coordinates.

The algebraic closure used throughout is the real algebraic closure:

\[
\operatorname{acl}(A)
=\{z\in M:|G_{(A)}z|<\infty\}.
\]

At each finite tuple length, homogeneity and finiteness of the signature give finitely many orbits, each described by a realized complete atomic diagram. In particular, there are finitely many one-element orbits over any finite `A`. The union of those that are finite is finite, so `acl(A)` is finite. The finite-orbit formulation of algebraicity is also stated in [6, §5].

The input already provides the effective operations needed here: list the realized diagrams, test finite induced structures against the forbidden list, eliminate quantifiers, and decide first-order sentences. A finite parameter tuple is specified by its complete atomic diagram; homogeneity makes each such computation independent of the chosen realization.

No strong amalgamation, exchange law for algebraic closure, or independence relation is assumed in Sections 2–6.

## 2. Deciding whether a one-element orbit is infinite

Set

\[
r=\max\bigl(\{1\}\cup\{\operatorname{arity}(R):R\in L\}\bigr),
\]

\[
b=\max\bigl(\{1\}\cup\{|F|:F\in\mathcal F\}\bigr),
\qquad h=\max(r,b).
\]

Fix a finite induced structure `A` in `M`, and a realized complete atomic one-element type `p(z/A)`. First handle a type asserting `z=a` for a named `a` in `A`: its number of realizations is one. In the remaining case, `p` asserts that `z` is distinct from every element of `A`.

### Proposition 2.1: finite template criterion

The set of realizations of `p(z/A)` is infinite if and only if there is an allowed structure

\[
B=A\cup\{c_1,\ldots,c_h\}\in\mathcal K
\]

with the following properties:

- The `c_i` are distinct and do not belong to `A`.
- Each `c_i` realizes `p(z/A)` in `B`.
- For each `1 ≤ t ≤ r`, all increasing `t`-tuples selected from `(c_1,…,c_h)` have the same complete atomic type over `A`.

The last condition compares ordered tuples in the indicated increasing index order. It does **not** require invariance under arbitrary permutations. For example, an increasing sequence in a linear order is permitted.

#### Proof: infinite orbit implies a template

Choose a sequence of distinct realizations of `p`. For each `t` from one through `r`, color each `t`-element set of indices by the complete atomic type over `A` of the corresponding increasing tuple. There are finitely many colors because both the signature and `A` are finite.

Repeated applications of the infinite Ramsey theorem produce an infinite subsequence homogeneous for every one of these finitely many colorings. Its first `h` elements give `B`. The Ramsey theorem used here is Theorem A of [2].

#### Proof: a template implies infinitely many realizations

For every integer `N ≥ h`, define a structure

\[
B_N=A\cup\{d_1,\ldots,d_N\}
\]

with all `d_i` distinct and outside `A`.

Keep all relations on `A`. To evaluate a relation on a tuple involving new elements, list the distinct new indices used by that tuple in increasing order. If there are `t` such indices, replace them, in that order, by `c_1,…,c_t`, keep the entries from `A` fixed, and use the resulting truth value in `B`. Repeated entries remain repeated. Since each relation has arity at most `r ≤ h`, this specifies every relation value. The template's homogeneity makes every increasing selection of at most `h` new elements induce the same structure over `A` as the corresponding initial segment of the `c_i`.

If a forbidden induced structure embedded into `B_N`, its image would use at most `b ≤ h` new elements. Fix the old elements of its image and send those new elements in increasing order to an equal-length initial segment of the `c_i`. This would give an induced copy of the same forbidden structure in `B`, a contradiction. Hence `B_N` belongs to `K`.

Embed `B_N` into `M`. Homogeneity lets us adjust the embedding to fix the specified copy of `A`. Thus `p(z/A)` has at least `N` distinct realizations in `M`, for every `N`. Its realization set is infinite. ∎

### Effectivity and exact finite cardinalities

The criterion is a finite decision: enumerate all structures on the named set `A ∪ {c_1,…,c_h}`, and test the displayed requirements and avoidance of the forbidden list.

If no template exists, the orbit is finite. Its exact cardinality is then computable by testing, for `t=1,2,…`, whether an allowed extension of `A` has `t` distinct realizations of `p`. The first failed test returns the cardinality as `t−1`. This search terminates because infinitude has already been ruled out by Proposition 2.1.

It follows that the finiteness and, when finite, the exact cardinality of any unary set definable over a fixed finite tuple are decidable: eliminate quantifiers, decompose the set into the finitely many one-element orbits, and apply the preceding procedure to each orbit.

This is where the finite forbidden list supplies more than a decidable first-order theory. Deciding each proposed finite bound separately would not itself decide whether some bound exists.

## 3. Computing the real algebraic closure of a tuple

Let `D(x)` be one realized orbit of `n`-tuples. List all realized complete atomic diagrams `p_i(x,z)` whose restriction to `x` is `D`. For each one, apply Proposition 2.1 to determine whether its fiber over a tuple in `D` is finite.

Define

\[
P_D(x,z)=\bigvee_{i:\,p_i(x,M)\text{ finite}}p_i(x,z).
\tag{3.1}
\]

Then, for every `a ∈ D`,

\[
P_D(a,M)=\operatorname{acl}(a).
\tag{3.2}
\]

Here `acl(a)` means the algebraic closure of the set of coordinates of `a`. Repeated coordinates are accounted for by the equality pattern of `D`; they do not introduce extra parameter elements.

The exact size

\[
N_D=|\operatorname{acl}(a)|
\]

is computable by adding the finite orbit cardinalities. It is independent of the choice of `a ∈ D`.

## 4. The finite set that every possible code must use

Let `E` be a parameter-free definable equivalence relation on `D`. Fix `a ∈ D`, write `e=a/E`, and set

\[
H=G_e=\{g\in G:E(a,ga)\}.
\]

Define

\[
S_e=\bigcap_{u\in D:\,E(a,u)}\operatorname{acl}(u).
\tag{4.1}
\]

### Proposition 4.1: all real elements algebraic over the class

\[
\boxed{
S_e=\{z\in M:|Hz|<\infty\}
=\operatorname{acl}^{\mathrm{eq}}(e)\cap M.
}
\tag{4.2}
\]

In particular, `S_e` is finite.

#### Proof

If `z` has finite `H`-orbit and `u` is a representative of `e`, then `G_u ≤ H`. Therefore the `G_u`-orbit of `z` is finite, so `z ∈ acl(u)`. This proves one inclusion in (4.2).

For the converse, `S_e` is a subset of the finite set `acl(a)`. Every element of `H` permutes the representatives of `e` and sends `acl(u)` to `acl(gu)`. Consequently, `H` preserves `S_e` setwise. Every member of `S_e` therefore has finite `H`-orbit. ∎

Formula (4.1) is effective. Using (3.1), put

\[
S_E(x,z)=D(x)\land
\forall u\Bigl(
D(u)\land E(x,u)\ \longrightarrow\ P_D(u,z)
\Bigr).
\tag{4.3}
\]

For `x ∈ D`, its fiber is exactly `S_{x/E}`. Eliminate the quantifiers in (4.3) using the effective theory. All fibers have one common size `s`, because `D` is a single orbit, and

\[
0\le s\le N_D.
\]

Thus `s` is computable by testing the finitely many possible cardinalities.

### Proposition 4.2: exact obstruction to a finite depiction

The quotient `D/E` admits the requested code if and only if

\[
\boxed{G_{(S_e)}\le H.}
\tag{4.4}
\]

Equivalently, every automorphism fixing every element of `S_e` fixes `e`.

#### Necessity

Suppose `K_e ⊆ M^m` is a nonempty finite code for `e`, with the stipulated equivariance and exact equality test. Since `H` preserves `K_e`, it preserves the finite union of all coordinates of its tuples. Each such coordinate has finite `H`-orbit, so Proposition 4.1 puts it in `S_e`.

An automorphism fixing `S_e` pointwise fixes every tuple of `K_e`, hence fixes the code set. Exactness of the code implies that it fixes `e`. This proves (4.4), for all possible `m` and `k` at once.

#### Sufficiency

Let `t=(t_1,…,t_s)` list `S_e` without repetitions, and suppose (4.4) holds. The finite nonempty set

\[
K_e=H\cdot t
\tag{4.5}
\]

has at most `s!` members, since each member is an ordering of the same finite set `S_e`.

Its setwise stabilizer is exactly `H`. Certainly `H` preserves it. Conversely, if `g` preserves it, then `gt=ht` for some `h ∈ H`. Hence `h^{-1}g` fixes `t` pointwise and belongs to `G_(S_e) ≤ H`; therefore `g ∈ H`.

This is an exact finite depiction. The next section constructs its defining formula uniformly, without choosing any named elements of `M` in the output. ∎

The finite set `S_e` by itself need not be an exact code: its setwise stabilizer can be larger than `H`. The orbit (4.5) records which orderings are related by elements of `H`, and retains that additional information.

## 5. A terminating algorithm for one specified quotient

Define `Enum_E(x,y)` to say that `y=(y_1,…,y_s)` lists the fiber `S_E(x,M)` without repetitions:

\[
\operatorname{Enum}_E(x,y)=
D(x)\land
\bigwedge_{i<j}y_i\ne y_j
\land
\forall z\left(S_E(x,z)\leftrightarrow\bigvee_{i=1}^s z=y_i\right).
\tag{5.1}
\]

For `s=0`, the disjunction is false and `y` is the unique empty tuple.

Choose a realized complete atomic diagram `θ(x,y)` implying (5.1). Such a diagram exists. It can be found by listing the finitely many diagrams at length `n+s` and testing them against the quantifier-eliminated formula (5.1). Its projection onto the `x` coordinates is all of `D`: this follows from homogeneity and the fact that `D` is one orbit.

Now decide the single first-order sentence

\[
\boxed{
\forall u\,v\,y\;
\bigl(\theta(u,y)\land\theta(v,y)\longrightarrow E(u,v)\bigr).
}
\tag{5.2}
\]

### Why this sentence is the right test

Take any realization `(a,t)` of `θ`. The tuple `t` lists `S_e`. If (5.2) holds and `g` fixes `t`, then both `θ(a,t)` and `θ(ga,t)` hold, so `E(a,ga)`. Thus (5.2) implies (4.4).

Conversely, suppose (4.4), and let `θ(u,y)` and `θ(v,y)` hold. Because these are the same complete atomic diagram, the coordinate map from `(u,y)` to `(v,y)` is an isomorphism of the finite induced structures. Homogeneity extends it to an automorphism fixing `y` pointwise. Since `y` lists `S_{u/E}`, the corresponding instance of (4.4) gives `E(u,v)`. Hence (5.2) holds.

### Positive output

If (5.2) is true, return

\[
m=s,\qquad k=s!,
\]

and the parameter-free formula

\[
\boxed{
C(x,y)=D(x)\land
\exists u\bigl(D(u)\land E(x,u)\land\theta(u,y)\bigr).
}
\tag{5.3}
\]

It is permissible to return a quantifier-free equivalent by effective quantifier elimination.

For a realization `(a,t)` of `θ`, its fiber is exactly `H·t`: an automorphism sending `(a,t)` to a witness `(u,y)` fixes `e` precisely because `E(a,u)`. Conversely every automorphism in `H` gives such a witness. Consequently every fiber is nonempty and has at most `s!` tuples.

If `E(x,x')`, the formulas in (5.3) range over the same class, so the code sets agree. Conversely, suppose the code sets for `a` and `ga` agree. Equivariance says that `g` preserves `H·t` setwise. The stabilizer calculation in Proposition 4.2 gives `g ∈ H`, and therefore `E(a,ga)`. Since every `x' ∈ D` is `ga` for some `g`, code equality implies equivalence throughout `D`.

This verifies every part of the requested code definition: uniform nonemptiness, a uniform finite bound, parameter-free definability, exact equality of quotient classes, and equivariance under all automorphisms.

The permitted case `m=0` is used when `s=0` and (5.2) passes. Then `0!=1` and the code set is `{()}`. If `s=0`, test (5.2) passes exactly when `E` is universal on `D`.

### Negative output

If (5.2) is false, enumerate realized complete diagrams on `(u,v,y)` until one satisfies

\[
\theta(u,y)\land\theta(v,y)\land\neg E(u,v).
\tag{5.4}
\]

This is a finite search and a witness exists by the failed test. Return `D`, `E`, the computed formula `S_E`, and this diagram.

Homogeneity extends the coordinate map `(u,y) ↦ (v,y)` to an automorphism fixing `S_{u/E}` pointwise but moving `u/E`. Proposition 4.2 proves that no finite depiction exists. This rules out codes of every finite tuple length and every finite cardinality bound, rather than merely rejecting an inspected list of candidates.

### Complete algorithm, in order

1. Compute the relevant orbit tables and verify that `D` is one realized orbit and `E` is an equivalence relation on it. Invalid quotient data can be rejected separately.
2. Compute `P_D` and `N_D` by Sections 2–3.
3. Compute and eliminate the quantifiers in `S_E` from (4.3).
4. Determine its fiber size `s` by testing `0,…,N_D`.
5. Choose a complete diagram `θ` satisfying (5.1).
6. Decide (5.2).
7. If it holds, output (5.3), `m=s`, and `k=s!`. Otherwise output a diagram satisfying (5.4) and the obstruction just proved.

Every step terminates under the original promises. No algorithm for recognizing whether the promises hold is required.

## 6. What this gives for all tuple lengths

For each `n`, list the finitely many realized `n`-tuple orbits `D`. A parameter-free relation on `D × D` is a union of some of the finitely many realized `2n`-tuple orbits whose two projections lie in `D`. Enumerate all these finite unions.

Reflexivity, symmetry, and transitivity are decidable from the effective theory, or directly from the relevant diagrams of lengths at most `3n`. Thus all definable equivalence relations on `D` can be enumerated without redundant searches over arbitrary formula syntax.

Apply Section 5 to every resulting `(D,E)` and proceed through `n=0,1,2,…`.

### Corollary 6.1

On every promised input that fails the requested property, this procedure terminates with an explicit orbit, equivalence relation, and finite no-code obstruction.

On a positive input, each individual test terminates, but the enumeration of tuple lengths continues indefinitely. Therefore global failure is semidecidable relative to the promise. Equivalently, on promised inputs the positive property can be written as

\[
\forall n\;Q(\mathcal F,n),
\]

where `Q` is a computable finite test of all quotients of arity at most `n`.

Section 10 proves that the complementary subject-wide positive semidecision is impossible.

## 7. An additional finite decision theorem for binary signatures

This section supplies a finite cutoff for a restricted problem. Its restriction is stated explicitly because it does not resolve the full input class.

A finite set `A` supports an element `e` in a `G`-set if `G_(A) ≤ G_e`. The action of `G` on `M` has **least supports** if, for every `G`-set `X` and every `e ∈ X` admitting a finite support, there is a finite support included in every other finite support of `e`.

Bojańczyk–Klin–Lasota give the following equivalent condition [3, Theorem 9.3]: for every finite `A` and every two distinct `u,v ∉ A`,

\[
\langle G_{(A\cup\{u\})},G_{(A\cup\{v\})}\rangle
\quad\text{acts transitively on}\quad G_{(A)}u.
\tag{7.1}
\]

With trivial real algebraic closure, least supports are equivalent to WEI. Without that hypothesis they are different properties; see [1, Proposition 6.6.12].

### Theorem 7.1: binary finite cutoff

Suppose all relation symbols have arity at most two. Let

\[
s_2=\#\{R\in L:\operatorname{arity}(R)=2\},
\]

and retain `b=max({1} ∪ {|F|:F∈F})` from Section 2. Define

\[
B=(b-1)2^{4s_2}+1.
\tag{7.2}
\]

Then least supports are decidable by finite tests on structures of size at most `B+3`.

Consequently, for the subclass additionally satisfying

\[
\operatorname{acl}(A)=A
\quad\text{for every finite }A,
\tag{7.3}
\]

this decides the subject-wide finite-depiction property. The hypothesis (7.3) is an additional restriction, not part of the original input promise.

#### Proof, part 1: a finite bipartite graph for a fixed base

Fix `A,u,v` as in (7.1), and put

\[
O=G_{(A)}u,\quad
P=G_{(A\cup\{u\})},\quad
Q=G_{(A\cup\{v\})}.
\]

Make a bipartite graph whose left vertices are the `P`-orbits on `O`, whose right vertices are the `Q`-orbits on `O`, and whose edges record nonempty intersections of the corresponding subsets of `O`.

Its connected components correspond to the orbits of the generated subgroup `⟨P,Q⟩` on `O`. A generator moves a point within one of the specified orbits, so cannot leave a connected component. Conversely, along a graph path, choose points in successive intersections. Consecutive points lie in a common `P`-orbit or a common `Q`-orbit and hence are related by one generator. Their product realizes the path. Thus (7.1) holds exactly when this finite graph is connected.

#### Proof, part 2: a fixed number of possible extension patterns

Let `p(z/A)` be the complete atomic type of `u` over `A`. By homogeneity, its realization set is `O`.

For `z ∈ O` distinct from `u,v`, its complete type over `A,u,v` is determined by `p` and the `4s_2` truth values

\[
\alpha(z)=\bigl(R(z,u),R(u,z)\bigr)_{R\in L_2},
\qquad
\beta(z)=\bigl(R(z,v),R(v,z)\bigr)_{R\in L_2}.
\tag{7.4}
\]

Unary predicates and all binary diagonal facts are already determined by `p`. There are at most `2^(4s_2)` pairs `(α,β)`.

For each pair, construct the unique finite structure on `A ∪ {u,v,z}`, with `z` new, that preserves the given structure on `A,u,v`, gives `z` the profile `p` over `A`, and gives it the relations (7.4) to `u,v`. Binarity is what makes these data specify every relation tuple.

The pair `(α,β)` is realized precisely when this finite structure belongs to `K`. Indeed, membership gives an embedding into `M`, which homogeneity adjusts to fix `A,u,v`.

These pairs determine all graph edges arising from `z` distinct from `u,v`. Add the equality cases separately. The point `z=u` gives an edge from a special left vertex `⋆_u` to the ordinary right label `β(u)=(R(u,v),R(v,u))` indexed by the binary symbols. If `p(v/A)` holds, the point `z=v` gives an edge from the ordinary left label `α(v)=(R(v,u),R(u,v))` to a special right vertex `⋆_v`. Retain ordinary labels appearing on these edges even if they have no realization at a new `z`. Only after adding these equality edges, delete labels with no incident edge. This is exactly the orbit-intersection graph from part 1.

#### Proof, part 3: retain witnesses to every absent pattern

For each absent pair `(α,β)`, its specified extension has an induced forbidden structure. Choose one. Its image must use `z`, since the structure on `A,u,v` was already allowed. Retain all vertices of its image that lie in `A`; there are at most `b−1` of them.

There are at most `2^(4s_2)` absent pairs. In addition, retain at most one parameter distinguishing the one-element types of `u` and `v` over `A`, if these types differ and that difference is not already a unary or diagonal fact. One parameter suffices because the signature is binary.

Let `A_0` be the retained set. Then `|A_0| ≤ B`.

After restricting from `A` to `A_0`, every present pair stays present by restriction of its allowed extension. Every absent pair stays absent because its selected forbidden induced structure is still present in the specified extension. The edge for `z=u` is unchanged, and the edge for `z=v` is unchanged by the retained type separator.

The entire bipartite graph is therefore unchanged under the same labels. Although `G_(A_0)u` can be larger than `G_(A)u`, its extra elements cannot realize any previously absent pair: the retained forbidden structure excludes that pair. Thus a failure of (7.1) at any finite base already occurs at a base of size at most `B`.

#### Proof, part 4: the finite procedure

Enumerate the allowed labeled structures of size at most `B+2`, choose distinct marked vertices `u,v`, and use the remaining vertices as `A`. Build each graph by the preceding finite extension tests, which use structures of size at most `B+3`. Test connectivity of each graph.

Return that least supports hold exactly when every graph is connected. The compression proof establishes completeness of this finite test. Combining it with (7.3) gives the stated decision procedure for WEI in that subclass. ∎

Nullary relations, if present, keep their fixed values throughout. Equality is handled by the two separate marked-vertex cases. An empty forbidden list causes no problem because `b` was defined to be at least one.

### Why this proof does not extend as written

With a ternary relation, facts such as `R(z,u,c)` for `c ∈ A` are additional parts of the type over `A,u`. Their number grows with `|A|`; the constant list (7.4) no longer specifies a complete extension. Retaining one forbidden witness per absent pattern then yields no uniform bound on the base.

With arbitrary algebraicity, (7.1) characterizes least supports rather than WEI. Replacing bases by their algebraic closures does not establish the required induction or a finite cutoff: intersections of those closures need not be the literal intersections used in the least-support argument.

Section 10.6 rules out a computable failure-arity cutoff for the full input class.

## 8. Controls and boundary cases

### 8.1 Pure infinite set: unordered pairs

Take `D(x_1,x_2)` to be `x_1 ≠ x_2`, with

\[
E(x,x')\iff
\bigl(x_1=x'_1\land x_2=x'_2\bigr)
\lor
\bigl(x_1=x'_2\land x_2=x'_1\bigr).
\]

An exact code is

\[
m=1,\qquad k=2,\qquad
C(x,y)\iff y=x_1\lor y=x_2.
\]

The finite set of singleton tuples is precisely the unordered pair.

The general algorithm can instead return the two orderings of the pair, with `m=2,k=2`. It is not an optimization procedure for the shortest code. Here `S_e={x_1,x_2}`, and fixing both elements fixes the class, so the criterion passes.

### 8.2 Infinitely many infinite equivalence classes

For the structure from the request, `acl(a)={a}`. Points in `a`'s class other than `a` form an infinite orbit under `G_a`, as do points in the other classes. Therefore, for the imaginary `e=[a]`,

\[
S_e=\bigcap_{u\in[a]}\{u\}=\varnothing.
\]

Since an automorphism can send `[a]` to a different class, `G_(S_e)=G` does not fix `e`. The criterion rejects the quotient. The unique nonempty set of empty tuples is `{()}` and cannot distinguish its different classes.

### 8.3 Finite equivalence classes

If instead every equivalence class has a fixed finite size `q`, the class quotient has the direct code

\[
m=1,\qquad k=q,\qquad C(x,y)\iff E(x,y).
\]

Its code is the finite set of singleton tuples of all members of the class. This illustrates why finite orbits, rather than individually fixed elements or a selected representative, are the relevant condition.

### 8.4 The universal equivalence on a tuple orbit

For `E(x,x')` true for all `x,x' ∈ D`, the code `m=0,k=1,C(x,())=D(x)` is valid. The original permission to use zero-length tuples covers this case without choosing a distinguished real element.

## 9. The exact general structural criterion and its limit

A standard equivalent characterization of WEI is

\[
\boxed{
\forall A,B\subseteq_{\mathrm{fin}}M\quad
\left[
\operatorname{acl}(A)=A\ \land\ \operatorname{acl}(B)=B
\ \Longrightarrow\
\langle G_{(A)},G_{(B)}\rangle=G_{(A\cap B)}
\right].
}
\tag{9.1}
\]

See [1, Lemma 6.6.4 and Proposition 6.6.8]. The subgroup on the left is already open, because it includes `G_(A)`, and hence closed; taking its topological closure would not weaken this condition.

Condition (9.1) is an exact structural characterization, but it still quantifies over finite sets of unbounded size. Without an additional cutoff or other terminating recognition method, restating (9.1) does not resolve the decision demanded by the request.

Conant proves WEI for free amalgamation theories [4, Theorem 5.6], including the free relational amalgamation setting [4, Theorem 1.1(a)]. The original input promises general amalgamation, so this sufficient theorem does not cover every input under consideration.

Rydval studies recognition of amalgamation and homogenizability [5]. The reduction below uses a computable family for which amalgamation holds on every instance. The property that varies is weak elimination in the visible limit.

## 10. Undecidability on the promised presentations

**Theorem.** There is a computable map from finite Wang tile sets to finite relational signatures and lists of forbidden induced structures. Every resulting age has strong amalgamation, joint embedding and arbitrarily large members. Its limit has weak elimination of imaginaries if and only if the tiles admit **no periodic tiling**. Consequently the subject-wide decision in Q42-request-01 is undecidable even with trivial real algebraic closure. Sections 5–6 give uniform code synthesis for each specified quotient that admits a code and an obstruction search that terminates on every negative subject.

The source problem asks whether the tiles, with fixed orientations and matching edge colours, tile some finite square torus. Tiling a torus gives a periodic plane tiling by repetition. Two independent periods generate a subgroup of finite index in the integer lattice, so there is an integer $n>0$ for which both $(n,0)$ and $(0,n)$ are periods. Repetition allows the common side length to be at least three. Jeandel’s proof of the periodic domino theorem [7, Theorem 4] maps empty-input machine halting to existence of such a tiling.

The construction uses triangle bits to describe a marker. The subject exposes only the sum of the four triangle bits on a tetrahedron. Around a tiled cycle, two markers can compare their parities from these sums, although the cycle alone cannot name either class. The proof for a subject without a tiled cycle must cover every other definable quotient too. It does this by proving that any two finite supports of an object have an intersection that still supports it.

### 10.1 Recording a torus on a finite clique

Use two unary predicates partitioning the universe into *parameters* and *markers*. On parameters put a simple undirected graph $U$, a directed relation $S$, and a binary predicate $T_t$ for each tile $t$. Require $S$ edges to have distinct $U$-adjacent endpoints. A tile predicate on distinct parameters likewise requires adjacency. Markers have no base relations beyond their sort. Impose the following universal requirements on each $U$-clique, including singletons.

* The relation $S$ is a partial injection, with at most one incoming and one outgoing edge per vertex and no directed two-cycle.
* Each ordered pair $(i,j)$, including $(i,i)$, carries exactly one tile. If $S(i,i')$, the tiles at $(i,j)$ and $(i',j)$ match horizontally. If $S(j,j')$, the tiles at $(i,j)$ and $(i,j')$ match vertically.

For each pair of parameter variables $a,b$ in a clique axiom, use the guard $a=b\lor U(a,b)$. This also enforces the matching rules when a row and a column index coincide. This gives a finite universal specification. The base class amalgamates freely. Take the disjoint union over the common induced substructure and give no relation to a tuple meeting both new sides. Each clique then lies in one old side, including every clique tested by an axiom.

On a clique, the undirected graph underlying $S$ has a cycle exactly when it has a directed cycle. Each vertex of an undirected cycle must use one incoming and one outgoing edge. A directed cycle $i_0,\ldots,i_{n-1}$ therefore yields an $n$-by-$n$ torus with tile $T(i_p,i_q)$ in position $(p,q)$. Conversely a tiled torus of side $n\ge3$ gives an allowed clique of $n$ parameters by using the same cyclic successor in both coordinates. Thus a cycle in some allowed clique is equivalent to the source yes-instance.

### 10.2 The finite complex attached to a base

For each finite base $A$, take the undirected successor graph on its parameters as a **one-dimensional simplicial complex**. Even a cycle of length three has no filled triangle. Adjoin one vertex for each marker and one formal vertex for each unordered pair of distinct parameters in $A$ that are nonadjacent in $U$. Call these the cone vertices. Define $J(A)$ by taking every simplex consisting of any set of cone vertices together with an empty face, a vertex or an edge of the successor graph. An empty graph permits the empty face.

All vertices and simplices here are indices for relation bits. Only parameters and markers are elements of the structure. A vertex index uses at most two real elements. An index belongs to $J(A)$ exactly when its supporting real elements lie in $A$ and its defining diagram holds. Taking induced substructures therefore gives inclusions of complexes and
$$
J(P)\cap J(Q)=J(P\cap Q)
$$
inside the complex on the ambient structure. This holds also when the union creates extra cone vertices.

Write $C^j(J)$ for bit assignments to the $j$-simplices, with coefficients in $\mathbb F_2$. The coboundary $\delta$ sums the values on the codimension-one faces. Each codimension-two face is counted twice, so $\delta^2=0$. Vanishing of $H^j$ means every assignment with zero coboundary is itself a coboundary. With any cone vertex $v$, this holds in positive degrees. For a closed assignment $c$, take its primitive on a face $s$ to be $c(s\cup\{v\})$ if $v\notin s$, and zero otherwise. The coboundary identity verifies this on faces containing $v$ and on faces disjoint from it. Without cone vertices the complex is a graph, so all cochains in degrees two and above are zero. On a forest, integrating edge bits along the unique paths from a root in each component gives a vertex assignment with the specified coboundary. Thus its first cohomology vanishes.

It follows that **$H^2$ and $H^3$ vanish on every finite base for every tile input**. When there is no periodic tiling, $H^1$ vanishes on every finite base as well. Indeed a base without a cone vertex consists entirely of a parameter clique, whose successor graph must then be a forest.

### 10.3 Two finite relational presentations

In the first presentation take the base and an arbitrary bit $h$ on each triangle of $J(A)$. Call this the expanded structure. In the presentation supplied to Q42 take the base and a bit $c$ on each tetrahedron, subject to the single scheme
$$
\delta c=0\qquad\text{on every four-dimensional simplex.}
$$
Call these the visible structures. The map from expanded to visible structures keeps the base and sets $c=\delta h$.

Here is an explicit relational encoding for both schemes. A vertex tag specifies a parameter, a marker or an unordered pair of distinct parameters nonadjacent in $U$. For each list of three tags (four for the visible presentation) introduce a predicate on the concatenated real coordinates. It records bit one. Require false on invalid indices, including repeated *vertices*. Underlying real coordinates in different vertices may coincide. Require agreement under every permutation of the vertices with its corresponding tag list and under reversal of each pair index. Validity and agreement are finite quantifier-free tests with universal closure. The visible parity axiom has one version for each five-tag list and sums the five face bits modulo two. Each version uses at most ten real variables. To compute the forbidden list, enumerate all labelled structures of size at most the largest number of variables in any universal axiom and forbid those violating an axiom. Any violation in a larger structure is witnessed on such an induced substructure.

The expanded class amalgamates freely on the real elements. Use the free base amalgam, retain the old triangle bits and set the bits of all other triangles to zero. A triangle supported in either old side was already present there. This is the ordinary free amalgam of the relational encodings. Its Fraïssé limit $N$ has trivial real algebraic closure and weak elimination by the free-amalgamation theorem [4]. Trivial real algebraic closure also follows directly by freely amalgamating arbitrarily many copies of a one-point extension over its base.

The visible class is precisely the finite image of the expanded class. Since $H^3(J(A))=0$, every allowed $c$ has a lift $h$. Lifts can be aligned over any common finite base $A$. Two lifts there differ by a closed two-cochain, hence by $\delta q$ for some one-cochain $q$, since $H^2(J(A))=0$. Extend $q$ by zero on all other edges of a larger complex and add its coboundary to the larger lift. This changes the restriction to the desired lift and preserves all visible bits.

Given two visible structures over $A$, align lifts and freely amalgamate them. Taking the visible structure yields a strong amalgam. Amalgamation over the empty structure gives joint embedding, and pure marker sets with zero bits give arbitrarily large members. The visible structure on the domain of $N$ is its Fraïssé limit $M$. Indeed, lift any prescribed finite visible extension and align its lift with the existing expanded structure on the finite base. The extension property of $N$ realizes that lift over the base. In particular $\operatorname{Aut}(N)\leq\operatorname{Aut}(M)$, and strong amalgamation gives $\operatorname{acl}_M(A)=A$ for finite real $A$. All these assertions hold for both answers to the tiling problem.

### 10.4 No periodic tiling implies finite codes for all quotient kinds

Fix any visible quotient class $e$. A finite real set supports $e$ if its pointwise stabilizer in $G=\operatorname{Aut}(M)$ fixes $e$. Its representative tuple supplies one such set. We prove that the intersection of any two supports $P,Q$ again supports $e$. Write $A=P\cap Q$ and $L=\operatorname{Aut}(N)$.

First $L_{(A)}$ fixes $e$. Here is a direct free-amalgamation argument. For any ordered copy of $P$ under $L$, its image of $e$ is well-defined because $P$ supports $e$. Freely amalgamate two copies of $P\cup Q$ over $Q$ and realize them in $N$ over the first copy. The two ordered copies of $P$ have equal images of $e$ because an automorphism fixing $Q$ takes the first to the second. Their joint diagram is the free amalgam of the two copies of $P$ over $A$. By homogeneity, equality of the images holds for every ordered pair with this diagram.

Given $l\in L_{(A)}$, freely amalgamate $P\cup lP$ with a fresh ordered copy of $P$ over $A$. Both $P$ and $lP$ form that same free pair with the fresh copy. Their images of $e$ agree, as required.

Now take any $g\in G_{(A)}$. Pull the expanded diagram on $gP$ back along $g$ to $P$. This gives the same visible diagram on $P$ and the original expanded diagram on $A$. The difference of the two triangle assignments on $P$ is $\delta q$ for a one-cochain $q$ by $H^2(J(P))=0$. Its restriction $q|_{J(A)}$ is closed. By $H^1(J(A))=0$ write this restriction as $\delta p$. Extend the zero-cochain $p$ from $J(A)$ to $J(P)$ and add its coboundary to $q$. Now $q$ vanishes on $J(A)$ and still has the same coboundary on $J(P)$.

Extend $q$ by zero from $J(P)$ to $J(P\cup Q)$. The intersection identity in §10.2 ensures it vanishes on $J(Q)$. Add $\delta q$ to the triangle bits on $P\cup Q$. The resulting expanded diagram agrees with the original on $Q$, with the pullback from $gP$ on $P$, and with the original visible diagram on the whole union. Realize it in $N$ fixing $Q$. By homogeneity of $M$, some $m\in G_{(Q)}$ takes $P$ to its realized copy, with the prescribed labelling. By homogeneity of $N$, some $n\in L_{(A)}$ takes that copy to $gP$ with the labelling induced by $g$. Then $nm$ agrees with $g$ on $P$. Both $m$ and $n$ fix $e$, and $(nm)^{-1}g$ fixes its support $P$ pointwise. Thus $ge=e$.

Intersecting supports inside any initial finite support gives a least finite support $S$. More explicitly, for each of its elements that some support omits, intersect with one such support. The result lies in every support. The stabilizer of $e$ preserves $S$ setwise by uniqueness and contains its pointwise stabilizer. Its orbit on a listing of $S$ is the required finite code, as in §4. This argument includes $S=\varnothing$. Section 5 constructs the code formula uniformly from the visible input.

### 10.5 A periodic tiling gives a quotient without a code

Choose the parameter clique $P=(a_0,\ldots,a_{n-1})$ from a tiled torus, with the directed cycle as its entire successor graph. Take the visible orbit $D$ of $(P,x)$ for a marker $x$, recording the ordered base diagram. Every marker over this same listing gives a member of $D$. The complex on the clique and one marker is the cone on the cycle, of dimension two, so there are no visible tetrahedron bits to distinguish these tuples.

Compare two descriptions only if their ordered parameter tuples are equal. Declare identical markers equivalent. For distinct markers $x,y$ above the same tuple declare them equivalent exactly when
$$
\sum_{i=0}^{n-1}c(\{x,y,a_i,a_{i+1}\})=0
\qquad(a_n=a_0).
$$
Parity of a fixed finite list is a Boolean formula, so this gives a parameter-free visible definition. To verify transitivity, in the expanded limit put
$$
s_P(x)=\sum_i h(\{x,a_i,a_{i+1}\}).
$$
Expanding the displayed tetrahedron bits as face sums gives $s_P(x)+s_P(y)$. The faces $\{x,y,a_i\}$ occur twice and cancel. Thus the formula partitions each ordered-clique fibre by equality of a bit. Both values occur with arbitrarily many markers. In an expanded extension of $P$, prescribe the triangle bits on each fresh marker cone with either chosen sum. The values individually use the expansion, whereas their equality uses only the visible structure.

Fix a class $e$ over $P$ and two distinct same-class markers $x,y$. Every coordinate of a finite code would have finite orbit under each of the pointwise stabilizers of $P\cup\{x\}$ and $P\cup\{y\}$. Trivial real algebraic closure puts all its coordinates in their intersection $P$. Yet an automorphism fixing $P$ pointwise sends $x$ to a marker of opposite bit, by homogeneity and the one-marker orbit calculation. It would fix the code and move the class. This contradiction rules out every permitted arity and bound, including the empty-tuple code.

### 10.6 Consequences for recognition and synthesis

A total recognizer on the Q42 promise would decide periodic tiling by reversing its answer on the constructed presentations. A semidecision affirming every positive subject would also suffice, since enumerating finite tiled tori detects the other outcome. More precisely, composing Jeandel’s halting reduction with §§10.1–10.5 gives recursively enumerable hardness for failure under computable many-one reductions whose outputs all satisfy the promise. Section 6 gives the matching upper bound and exhibits a failing quotient with its finite obstruction. Hence the positive property is co-recursively enumerable complete relative to the promise. For any supplied quotient the test in §5 terminates on either outcome. In particular a designer can implement one procedure for intrinsic depictions on every positive subject, and can request individual verdicts on other subjects as well. No computable bound on the arity of a first failure can hold uniformly as a function of the promised presentation, since testing up to such a bound would decide the subject-wide property.

## References

1. Manuel Bodirsky, *Automorphism Groups*, lecture notes, June 13, 2026. In particular §§3.1–3.4, Lemma 6.6.4, Proposition 6.6.8, and Proposition 6.6.12. [Author's PDF](https://wwwpub.zih.tu-dresden.de/~bodirsky/Automorphism-Groups.pdf). The notes identify themselves as a draft; the finite algorithms and cutoff proved in this document are not attributed to the notes.
2. F. P. Ramsey, “On a Problem of Formal Logic,” *Proceedings of the London Mathematical Society* s2-30 (1930), 264–286, Theorem A. [DOI](https://doi.org/10.1112/plms/s2-30.1.264); [scan of the original paper](https://gwern.net/doc/math/1930-ramsey.pdf).
3. Mikołaj Bojańczyk, Bartek Klin, and Sławomir Lasota, “Automata theory in nominal sets,” *Logical Methods in Computer Science* 10(3:4), 2014, Theorem 9.3. [Journal PDF](https://lmcs.episciences.org/1157/pdf).
4. Gabriel Conant, “An axiomatic approach to free amalgamation,” *Journal of Symbolic Logic* 82(2), 2017, 648–671; corrected arXiv version v5, 2023. [Full text](https://arxiv.org/html/1505.00762v5). The general WEI theorem in this version is Theorem 5.6.
5. Jakub Rydval, “Homogeneity and Homogenizability: Hard Problems for the Logic SNP,” *ICALP 2024*, LIPIcs 297, 150:1–150:20. [Publisher page and paper](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ICALP.2024.150). See also the later manuscript *Finitely Bounded Homogeneity Turned Inside-Out*, [arXiv:2108.00452](https://arxiv.org/abs/2108.00452).
6. Todor Tsankov, *Unitary representations of oligomorphic groups*, §5, especially the discussion preceding Lemma 5.1. [Author's PDF](https://math.univ-lyon1.fr/~tsankov/papers/oligomorphic-reps.pdf).
7. Emmanuel Jeandel, “The periodic domino problem revisited,” *Theoretical Computer Science* 411 (2010), 4010–4016, Theorem 4. [Author’s paper](https://homepages.loria.fr/EJeandel/publis/undec.pdf) · [DOI](https://doi.org/10.1016/j.tcs.2010.08.017).
