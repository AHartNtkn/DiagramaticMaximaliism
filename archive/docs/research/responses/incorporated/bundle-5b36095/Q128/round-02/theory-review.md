# Q128-02 · Independent proof and scope review

## Status and exact claim under review

The proposed construction is mathematically sound under the contract stated below. Its exact scope is **faithful, uniform, site-local Boolean realizations of finite native algebras**, followed by a separately specified layout objective and separately checked physical shortcuts. It does not establish completeness for arbitrary graphical conventions, arbitrary Boolean circuits, or human aesthetic preferences.

The construction determines native mark meanings and native-operation programs. It does not receive a native-to-bit assignment or a native-operation-to-Boolean-gate assignment. The registered binary medium, the ability to reuse intermediate boards, the NAND primitive, the permitted extent operation, and the cost model are assumptions. The final report states these assumptions explicitly.

The source is a finite set `A`, with identity equality and total binary operations `o_1,...,o_m` supplied by complete tables or equivalent bounded evaluators. The main statements below assume `|A| >= 2`. A one-member source needs zero separating sites and should be handled as a trivial case. No claim here requires extrapolating a finite sample of a larger, unspecified algebra.

A convention consists of an ordered family of predicates

\[
P=(p_1,\ldots,p_k),\qquad p_i:A\to\{0,1\},
\]

and, for each native operation `o_j`, one two-input Boolean function `f_j`. The encoding is

\[
E_P(a)=(p_1(a),\ldots,p_k(a)).
\]

The required equations are

\[
p_i(o_j(a,b))=f_j(p_i(a),p_i(b))
\quad\text{for every }a,b\in A,\ i,\ j.
\tag{1}
\]

The same `f_j` is used at every site. Each site receives only the two input bits at that site. In particular, the local native-operation program cannot read a neighboring site, choose a different truth function at a different site, consult an uncharged native lookup table, or secretly decode the entire board. These restrictions define the encoding class.

Faithfulness means that `E_P` is injective. An intermediate physical board need not be in `E_P(A)`; that distinction is addressed below.

## 1. Scalar factorization, synthesis, and exact completeness

### 1.1 A nonconstant predicate determines at most one signature

Fix a nonconstant predicate `p:A -> {0,1}` and a native operation `o`. For each bit pair `(u,v)`, consider

\[
V_{p,o}(u,v)=
\{p(o(a,b)):p(a)=u,\ p(b)=v\}.
\]

Because `p` is nonconstant, it attains both bits. Since `a` and `b` vary independently, every one of the four sets above is nonempty.

Consequently, a Boolean function `f` satisfying

\[
p(o(a,b))=f(p(a),p(b))
\]

exists exactly when each `V_{p,o}(u,v)` is a singleton. If it exists, it is unique. If it does not, the checker can return native pairs `(a,b)` and `(a',b')` with the same input-bit pair and different output bits. That is a complete counterexample to every proposed two-input Boolean function at that site, not just to AND or OR.

Apply the test to every native operation. A successful predicate has a unique signature

\[
\sigma(p)=(f_1,\ldots,f_m).
\]

For a signature `sigma`, let `H_sigma` be the set of all its nonconstant compatible predicates.

### 1.2 Exact realization criterion

**Theorem 1.** A faithful convention with signature `sigma` exists if and only if `H_sigma` jointly separates `A`:

\[
\forall a\ne b\quad\exists p\in H_\sigma:\ p(a)\ne p(b).
\tag{2}
\]

**Proof.** If a convention exists, each of its nonconstant coordinates passes the scalar test and belongs to `H_sigma`. Injectivity supplies a coordinate distinguishing every pair of distinct native values, so (2) holds. Conversely, take any separating subfamily of `H_sigma`. Its joint encoding is injective, and each coordinate satisfies (1), so every native operation is implemented by its common site-local truth function. This is exactly the required convention. ∎

There are `2^|A|-2` nonconstant predicates. They can all be enumerated and checked. Grouping them by their complete signatures and testing (2) therefore decides existence in this class. If a signature fails, a pair not distinguished by any predicate in that group certifies its failure. If every signature fails, the finite enumeration is an exact nonexistence certificate for this class.

The minimum-site problem is also exact. Let the universe of demands be the unordered unequal native pairs. Predicate `p` covers precisely the pairs it separates. A minimum separating family is a minimum cover by these predicate-defined sets, computed independently within each signature group. Exhaustive subset enumeration is sufficient for effectiveness; no efficiency claim follows from this observation.

### 1.3 Constant coordinates

A constant coordinate separates no native pair. Removing it preserves injectivity and preserves all equations at the remaining sites. Under a positive site charge, it cannot occur in a minimum-site faithful encoding. Constant coordinates therefore do not rescue a group whose nonconstant predicates fail (2).

This does not say that physical constant boards are unavailable. Availability of free constant inputs is a separate circuit-language choice. If constants are admitted as zero-cost circuit inputs, circuit costs must be recomputed under that language. The factorization and separation theorem is unchanged.

### 1.4 All fresh native terms

Let a term be constructed from native variables and the declared operations. Interpret it in `A`, and compile it recursively by replacing each `o_j` with its synthesized site-local program.

**Theorem 2.** For every native valuation and every finite term `t`, compiled evaluation returns `E_P(value(t))`.

**Proof.** A variable is supplied with its declared encoding. If the claim holds for two subterms, equation (1), applied coordinatewise, proves it for their parent operation. Structural induction proves the result for all finite terms. ∎

This theorem covers new expressions of arbitrary finite size over the fixed finite source algebra. It does not establish behavior on native elements outside the supplied source model. It also computes semantic values, not the identity of the original expression or its actual construction history.

## 2. What NAND synthesis establishes

Assume the circuit language has the two input bits `x,y`, reusable previously computed outputs, and only two-input NAND gates. The same value may feed both inputs of a gate. There are no initially free constants in the gate counts below.

Represent a Boolean function by its four-bit truth table, with input order `00,01,10,11`. A search state is the set of truth functions already available. A gate adds

\[
\operatorname{NAND}(f,g)=\neg(f\land g).
\]

It is enough to consider gates adding a previously unavailable truth function. A gate whose truth function is already available can be removed and all its uses redirected to that earlier value. This argument assumes reuse and fan-out are permitted.

Breadth-first search over these finite states gives the minimum number of NAND gates for every output function, including sharing between subexpressions. It is not valid to minimize the two child expressions independently and add their costs: that can miss sharing.

The following complete program independently verifies the relevant minimum counts and the claim that five gates suffice for all sixteen functions.

```python
from collections import deque
from itertools import combinations_with_replacement

# Bit i is the output on input pair (i // 2, i % 2).
X, Y = 0b1100, 0b1010
start = frozenset((X, Y))
seen = {start}
queue = deque([start])
minimum = {X: 0, Y: 0}

while queue and len(minimum) < 16:
    available = queue.popleft()
    depth = len(available) - 2
    for left, right in combinations_with_replacement(sorted(available), 2):
        result = 0b1111 ^ (left & right)
        if result in available:
            continue
        successor = available | {result}
        minimum.setdefault(result, depth + 1)
        if successor not in seen:
            seen.add(successor)
            queue.append(successor)

assert len(minimum) == 16
assert max(minimum.values()) == 5
assert minimum[0b1000] == 2  # AND
assert minimum[0b1110] == 3  # OR
assert minimum[0b0110] == 4  # XOR
assert minimum[0b1001] == 5  # XNOR
assert minimum[0b0000] == 3  # constant zero
assert minimum[0b1111] == 2  # constant one
print({mask: minimum[mask] for mask in range(16)})
```

These are gate-count minima. They are not automatically minima for wire length, maximum simultaneously retained boards, per-site inspections, or human task completion time. A physical NAND acting on an entire registered board and a person manually applying NAND to each site have different tariffs. The final report distinguishes primitive gate counts from its explicit fresh-input tariff, which charges registration, per-site reads and writes, encoding, and native readback.

## 3. Exact theorem for every finite distributive lattice

Let `L` be a finite distributive lattice with native meet and join. They need not be called AND or OR in the input. The proofs in this section explain what the generic scalar tests must discover; they are not an extra lattice-recognition branch in the synthesis procedure.

### 3.1 Only two nonconstant scalar signatures are possible

Every nonconstant scalar map is surjective onto the two bits. Therefore all native identities descend to its induced Boolean operations: for an identity in several variables, choose native preimages independently for the desired input bits.

Commutativity and idempotence force a two-input Boolean operation to be either AND or OR. Its diagonal entries must be `f(0,0)=0` and `f(1,1)=1`, and its two off-diagonal entries must agree, leaving exactly two choices.

Absorption rules out assigning the same one of these functions to both native operations. For example, if both were AND, the putative equation `x meet (x join y) = x` would fail on `(x,y)=(1,0)`. If both were OR, it would fail on `(0,1)`.

Thus the only nonconstant signatures are

\[
(\text{meet}=\text{AND},\ \text{join}=\text{OR})
\]

and its complemented dual

\[
(\text{meet}=\text{OR},\ \text{join}=\text{AND}).
\]

No assumption assigning a native operation to a Boolean gate was used.

### 3.2 All positive predicates are determined by join-irreducibles

Call `j` join-irreducible if `j != 0` and `j = a join b` implies `j=a` or `j=b`. Write `J(L)` for these values.

In a distributive lattice, a join-irreducible is join-prime. If `j <= x join y`, then

\[
j=(j\wedge x)\vee(j\wedge y),
\]

so join-irreducibility gives `j <= x` or `j <= y`.

Consequently each predicate

\[
p_j(x)=[j\le x],\qquad j\in J(L),
\tag{3}
\]

preserves meet as AND and join as OR.

Conversely, suppose `p` is a nonconstant predicate with that signature. It preserves order. Its one-fiber is nonempty and closed under finite meets. Let `j` be the meet of all its members. Then `p(j)=1`, and

\[
p(x)=1\quad\Longleftrightarrow\quad j\le x.
\]

Since `p` preserves join, `j <= x join y` implies `j <= x` or `j <= y`. Thus `j` is join-prime and hence join-irreducible. This proves that (3) is the complete list of positive predicates. The negative signature has exactly their complements.

### 3.3 The exact minimum is `|J(L)|`

Every native value is the join of the join-irreducibles below it. Prove this by finite induction: zero is the empty join; a nonzero value is either join-irreducible or the join of two strictly smaller values, to which induction applies. Therefore the predicates in (3) jointly separate `L`.

Each is also necessary. For `j in J(L)`, put

\[
j_* = \bigvee\{x:x<j\}.
\]

Finiteness and join-irreducibility imply `j_* < j`. For any `k in J(L)` different from `j`, the predicates `p_k` take the same value on `j` and `j_*`: if `k <= j`, then `k < j` and hence `k <= j_*`; otherwise neither comparison holds. Only `p_j` separates this pair.

**Theorem 3.** Every faithful convention in the stated local class for a finite distributive lattice needs at least `|J(L)|` nonconstant sites. Exactly all the predicates `p_j` attain this bound; the complementary convention also attains it. Apart from coordinate order and the global polarity choice, the minimum predicate family is determined.

This is stronger than an upper bound for an encoding. For example, four native chain values need three local sites even though two arbitrary bits could identify four labels.

### 3.4 The allowed masks are derived, too

The positive encoding is

\[
E(x)=\{j\in J(L):j\le x\}.
\]

These sets are exactly the order ideals of `J(L)`. They are ideals by definition. Conversely, for an ideal `D`, let `x` be the join of its members. Join-primeness shows that a join-irreducible below `x` lies below some member of `D`, so belongs to `D`. Thus `E(x)=D`.

This determines which mark combinations are meaningful native descriptions. It also derives the implications between sites:

\[
p_j(x)=1\Longrightarrow p_k(x)=1\text{ for every }x
\quad\Longleftrightarrow\quad k\le j.
\]

An intermediate physical mask violating these constraints has no denotation in this native convention.

## 4. When a chain becomes a prefix extent

Take a chain with native values

\[
x_0<x_1<\cdots<x_{n-1}.
\]

Its positive predicates are the `n-1` thresholds `p_j(x)=[x_j <= x]`. The code of `x_r` therefore has exactly `r` lit sites.

The physical sites have distinct positions `1,...,n-1` measured from a fixed left origin. For a mask `b`, define its extent by

\[
\ell(b)=\max(\{i:b_i=1\}\cup\{0\}).
\]

The proposed objective is a positively weighted sum of extents over the native members. This is an additional physical optimization criterion, not a native law.

For any arrangement, a mask with `r` lit sites has extent at least `r`. Consequently

\[
\sum_{r=0}^{n-1}w_r\ell(E(x_r))
\ge\sum_{r=0}^{n-1}w_r r.
\]

Place threshold `p_j` at position `j`. Every support is then the first `r` positions, and equality holds for every row simultaneously. If every relevant weight is strictly positive, any optimum attaining this bound must give every `x_r` extent `r`; its `r` lit sites must therefore be precisely the first `r`. This forces the threshold order and the prefix code.

For the complementary convention, arrange the thresholds in the opposite order. The code of `x_r` then has a lit prefix of length `n-1-r`.

**Conditional scope.** This is the optimum among arrangements of the minimum faithful predicate family, under the stated fixed-origin extent objective. It is not a theorem that every possible drawing of a chain must be a bar. With zero weights, some order constraints may disappear. With another objective or additional physical primitives, another arrangement or another encoding class may win.

The resulting length represents native rank. A source giving only order, meet, and join does not warrant metric claims about distances, ratios, or native numerical differences between adjacent levels.

### 4.1 A structural criterion for choosing an entire input by extent

A physical shortcut that returns one of its two input boards is conservative. If the encoding is injective and the shortcut exactly implements a native operation `o`, then `o(a,b)` must be one of `a,b`.

For a join-semilattice,

\[
a\vee b\in\{a,b\}\text{ for every }a,b
\quad\Longleftrightarrow\quad
\text{its native order is total}.
\]

The forward implication follows because `a join b=b` means `a<=b`, and the other possibility means `b<=a`. The reverse implication follows from comparability. The analogous statement holds for meet.

On the positive prefix convention, lengths strictly increase with native rank, so selecting the longer input implements join and selecting the shorter implements meet. On the complementary prefix convention, these assignments reverse.

This is an independently checkable warrant derived from the native operation. An incomparable pair refutes every selector that merely returns an input, regardless of how it compares their extents. Conservativity alone is not sufficient for arbitrary binary algebras; the equivalence above is restricted to semilattice operations. Nor does total order validate a bad layout whose extents fail to distinguish or order the native values. The final shortcut must still be checked on every native pair.

### 4.2 Extent operations genuinely enlarge the language

The exact existence theorem concerns the uniform site-local language. Testing extent actions as shortcuts on its admitted conventions does not establish completeness for every encoding that could use an extent action.

Here is an explicit counterexample to such an enlarged completeness claim. Let `A={c,a,b}` have a binary operation selecting the higher-priority input, with priorities `c < a=b` and ties selecting the first input. Thus `o(c,a)=a`, `o(c,b)=b`, `o(a,b)=a`, and `o(b,a)=b`.

The faithful encoding

\[
E(c)=00,\qquad E(a)=01,\qquad E(b)=11
\]

realizes this operation exactly by selecting the longer occupied extent, ties selecting the first strip. The two high-priority codes both have extent two.

Nevertheless, no scalar homomorphism into any binary Boolean operation separates `a` and `b`. Suppose, without loss of generality, that `p(a)=0` and `p(b)=1`. The two products `o(a,b)=a` and `o(b,a)=b`, together with idempotence, force the induced function to be the first projection. If `p(c)=0`, the product `o(c,b)=b` contradicts that function. If `p(c)=1`, the product `o(c,a)=a` contradicts it. Thus every compatible predicate identifies `a` and `b`, and Theorem 1 refuses every faithful site-local convention.

The final report restricts its completeness claim to local NAND realizations and verifies extent shortcuts on the retained realizations. It explicitly excludes completeness for arbitrary extent-only encodings and arbitrary programs mixing local gates with nonlocal extent actions. Its separate mixed-language counterexample demonstrates that this exclusion is substantive.

## 5. Why the Boolean lattice gives independent marks

For the Boolean lattice on `r` atoms, the join-irreducibles are precisely those atoms. The minimum code has `r` sites and attains every one of the `2^r` bit patterns.

Thus site combinations are independent, rather than constrained to prefixes. For `r>=2`, a prefix family on `r` sites has only `r+1` members and cannot identify all `2^r` native values. More fundamentally, incomparable native values must remain incomparable by inclusion under a lattice embedding.

With a uniform sum of extents, every site permutation has the same cost. Exactly `2^(t-1)` masks have extent `t`, so

\[
\sum_b\ell(b)=\sum_{t=1}^{r}t2^{t-1}=(r-1)2^r+1.
\]

An asymmetric workload or physical access cost can break this tie. The native Boolean algebra with symmetric uses does not select a unique left-to-right order of its atoms.

Native meet and join are still executable on the actual marks using their synthesized NAND programs. Unlike a chain selector, they can construct a mask different from both inputs. For example, OR of `100` and `010` is `110`; neither a longer-input selector nor a shorter-input selector can construct that result.

## 6. The M3 refusal and its exact recovery when only join is promised

Let `M3` have bottom `0`, top `1`, and three incomparable atoms `a,b,c`. Distinct atoms meet at `0` and join at `1`.

### 6.1 Both native operations

Any nonconstant scalar signature is AND/OR or its complemented dual, by the lattice-identity argument in section 3. Under the positive orientation, bottom must map to zero and top to one. The three atom bits would have to satisfy both:

- No two are one, because distinct atoms meet at bottom.
- No two are zero, because distinct atoms join at top.

Among three bits some two agree. Agreement at one violates the first condition; agreement at zero violates the second. Hence no nonconstant scalar predicate exists. Complementing the bits cannot avoid this contradiction.

Therefore no faithful local Boolean convention supports both operations, regardless of which NAND programs are proposed. This is a theorem about the declared encoding class. It is not a theorem that `M3` cannot be drawn or computed with Boolean hardware.

### 6.2 Join only

For a finite join-semilattice, a nonconstant predicate preserving join as OR has a nonempty proper zero-fiber which is a downset closed under join. Its join is its greatest member `d`, so its zero-fiber is exactly `downarrow d`. Conversely, each such principal ideal defines a predicate

\[
p_d(x)=[x\not\le d]
\]

preserving join as OR.

In `M3`, the four positive predicates correspond to `d=0,a,b,c`. The three atom predicates give

| Native value | `p_a` | `p_b` | `p_c` |
|---|---:|---:|---:|
| `0` | 0 | 0 | 0 |
| `a` | 0 | 1 | 1 |
| `b` | 1 | 0 | 1 |
| `c` | 1 | 1 | 0 |
| `1` | 1 | 1 | 1 |

This is faithful and join is bitwise OR. Each coordinate is necessary: among all positive join predicates, only `p_a` distinguishes `a` from `1`, and likewise for the other atoms. Hence three sites are exactly necessary and sufficient. Complements give the dual AND convention.

Adding meet invalidates the local-operation promise. For example, `p_a(b)=p_a(c)=1`. The native input pairs `(b,b)` and `(b,c)` therefore present the same local input bits `(1,1)`, but

\[
p_a(b\wedge b)=1,\qquad p_a(b\wedge c)=0.
\]

No two-input Boolean function can satisfy both. Under the displayed positive code, bitwise AND of `a=011` and `b=101` is `001`, which is not a native code; the actual native meet is `000`.

The encoding still identifies all five native values. A nonlocal decoder followed by a native meet-table lookup could therefore compute meet, at its charged cost. What fails is the promised site-local graphical operation, not the retained information about which native value was encoded.

## 7. Klein four and the local limitation for S3

### 7.1 Two-element images of groups

Suppose a nonconstant scalar predicate factors a group operation. Its induced two-element algebra is a group: associativity and identity descend by surjectivity, and the source inverse supplies an inverse of each image value.

Let `c` be the image of the source identity. Identity determines all truth-table entries except the product of the other bit with itself; invertibility forces that remaining entry to be `c`. Thus the only possibilities are XOR when `c=0` and XNOR when `c=1`.

### 7.2 Klein four

Write the native group as `{e,a,b,c}`, where `c=a+b`, every nonidentity value has order two, and addition commutes. With identity bit zero, the three nonconstant homomorphisms have value vectors, in native order `e,a,b,c`,

\[
\chi_1=(0,1,0,1),\quad
\chi_2=(0,0,1,1),\quad
\chi_3=(0,1,1,0).
\]

Every two distinct characters jointly attain all four bit pairs, and hence separate the native group. One bit cannot distinguish four members. The minimum is therefore two sites, with three unordered positive basis choices. Their complements have the XNOR signature.

The NAND search gives four gates for XOR and five for XNOR under the stated circuit language. Whether that makes one complete convention cheaper depends on input encoding, output reading, retained intermediates, and workload costs; a gate count alone is not a complete deployment comparison.

The automorphisms of Klein four permute the three nonidentity values and, correspondingly, the three nonzero characters. No invariant rule can select exactly two of those three characters without a symmetry-breaking premise. Returning all tied bases, returning their orbit, or retaining the invariant three-character family are distinct legitimate responses with different costs. A label-based tie break must be called a convention, not an algebraic consequence.

### 7.3 The complete minimum-site reading comparison

Write the three distinct balanced native questions as

\[
x=\chi_1,\qquad y=\chi_2,\qquad z=\chi_3=x\oplus y.
\]

For the action by the two disjoint transpositions, these can be read respectively as tracking starting position zero, tracking starting position two, and reading the parity of the whole permutation. The native action, rather than the graphical convention, defines those questions.

Assume that the selected native identifier is hidden, the convention is known, and the reader may inspect a chosen site at unit cost. The complete comparison among the three minimum positive bases is:

| Faithful two-site view | Read `x` | Read `y` | Read `x XOR y` |
|---|---:|---:|---:|
| I: `(x,y)` | 1 | 1 | 2 |
| II: `(x XOR y,y)` | 2 | 1 | 1 |
| III: `(x,x XOR y)` | 1 | 2 | 1 |

**Theorem 4.** These are all possible inspection-cost vectors for faithful two-bit encodings of the four native values. In particular, no faithful two-bit encoding answers all three questions with one inspection each.

**Proof.** A faithful two-bit encoding of four native values attains all four bit patterns. Each coordinate therefore partitions the native values into two sets of size two. There are exactly three such unordered partitions of a four-element set: choose one two-element side in six ways and identify it with its complement. They are precisely the partitions induced by `x`, `y`, and `x XOR y`.

The two coordinates must have different partitions. If they were equal or complementary predicates, at most two distinct codewords could occur, contradicting faithfulness. A nonconstant binary question can be answered by one inspected site exactly when its answer partition equals that site's partition, allowing exchange of the two answer labels. Two distinct coordinate partitions therefore give one-inspection access to precisely two of the three questions. Either first inspection for the remaining question leaves two native values with different answers. Its worst-case cost is at least two, and reading both sites suffices. This proves the three vectors and the lower bound. ∎

This lower bound applies even to faithful two-bit encodings outside the uniform group-operation encoding class. Within the emitted family, swapping sites or complementing both predicates does not change the inspection vector. A duplicate predicate or its complement cannot provide a new faithful two-site basis.

The three displayed vectors are pairwise incomparable when all three native questions are retained as separate cost coordinates. **For the two-question workload containing only `x` and `x XOR y`, View III has vector `(1,1)` and strictly dominates both I and II.** Comparing I and II alone would miss an already emitted superior convention and would not establish a frontier. Their complementary versions do not repair that omission.

A three-site convention `(x,y,x XOR y)` answers all three questions with one inspection each. It uses more sites and is outside the minimum-site comparison above. Thus the lower bound and frontier are conditional on two sites; they are not claims about arbitrary-size encodings. A broader storage-versus-reading comparison may retain this three-site alternative.

### 7.4 S3

Use the adjacent-transposition presentation with generators `s,t` satisfying

\[
s^2=t^2=e,\qquad (st)^3=e.
\]

For an XOR image `q`, the last relation gives

\[
q(s)\mathbin{\oplus}q(t)=0,
\]

so `q(s)=q(t)`. The nonconstant possibility sends both to one. This is the unique nontrivial two-element quotient; its kernel identifies `e,st,ts`. XNOR predicates are its complements and have the same kernel.

Thus the full `S3` multiplication does not have a faithful convention in the proposed local Boolean class. If the diagnostic is mentioned, this must be an explicit scoped refusal. It cannot be replaced by a secretly supplied permutation renderer.

Allowing arbitrary cross-site Boolean circuits changes this result. Any finite algebra with `n` members can be injectively assigned `ceil(log2 n)` bits; its native operation tables can then be extended arbitrarily to invalid codes and implemented by Boolean circuits. Those circuits have multiple input sites and are outside equation (1). NAND universality must not be confused with universality of the restricted site-local interpretation scheme.

### 7.5 Actual history remains a separate source of evidence

In Klein four, the empty history and the history `a,a` have the same effect. Every faithful effect depiction therefore gives the same native effect code to them. It cannot determine which actual history occurred.

For the single question whether a last command exists in these two cases, one additional bit distinguishing the two histories is sufficient and necessary. For arbitrary repeated actual undo, the entire reverse transcript must be recoverable; that transcript determines the original word, so an exact summary must distinguish all distinct words. With unbounded histories, a finite summary domain cannot do that. Original history data or equivalent distinguishing provenance must be retained and charged.

Even one exact history-valued pop is different from recovering only the preceding effect. Histories `u` and `u,u,u`, with `u` of order two, have the same current effect, the same last generator, and the same preceding effect `e`. Their actual prefixes are the empty word and `u,u`. A last-generator/prior-effect record therefore does not recover the exact prior history. It is adequate only for the narrower action-label or preceding-effect question.

The effect code, the stored word, and a trace of the physical NAND implementation have different equalities. In particular, minimizing a Boolean program by reusing equal truth functions does not reconstruct the identity of the original native computation steps.

## 8. Same native member, quotient member, and joint source witnesses

### 8.1 Complementary depictions

If `P=(p_i)` is a faithful convention, define its complementary code by

\[
\overline E(a)=(1-p_i(a))_i.
\]

The induced truth function is

\[
\overline f(u,v)=1-f(1-u,1-v).
\]

Both codes have the same native decoder after applying bitwise NOT. They are depictions of the same native member, not different native values. A bit flip between these two conventions does not change the native value.

In contrast, the single-coordinate map `a -> p_i(a)` has equality

\[
a\sim_i b\quad\Longleftrightarrow\quad p_i(a)=p_i(b).
\]

Its target is a two-member quotient kind. It is not a faithful depiction of the full native member unless this coordinate alone separates the source. In Boolean `B3`, each quotient member has four native preimages.

### 8.2 Exact transport

Maintain a relation `Sigma` of assignments to explicitly named native and physical variables. A new display relation or gate constraint extends `Sigma` by natural join. Variables intentionally denoting the same native input retain their names; other variables are fresh. Displaying a projection does not erase the larger relation.

By induction, after any finite sequence the retained assignments are exactly those satisfying the initial constraints and every joined relation. The possible original source witnesses are the projection to the original variable names. Erasing a variable is existential quantification and cannot later be reversed without potentially enlarging the witness set.

For a function `q`, this loss has the precise form

\[
S\subseteq q^{-1}(q(S)),
\]

with equality exactly when `S` is a union of complete `q`-fibers. Passing a selected native member through a quotient and returning is exact only if the original selection binding is retained or the task explicitly permits that enlargement.

### 8.3 The 48-versus-64 test

Take Boolean `B3`, a discovered atom predicate `p`, and the native join relation `z=x join y`. Selecting output `p(z)=1` requires

\[
(p(x),p(y))\in\{(1,0),(0,1),(1,1)\}.
\]

Each bit has four native preimages. Therefore the exact original native-pair relation has

\[
3\cdot4\cdot4=48
\]

members. Each of its two unary marginals is the entire eight-member native source. Replacing it by the product of those marginals yields 64 pairs and introduces precisely the 16 false pairs whose two selected bits are both zero.

One explicit two-correspondence traversal is:

1. Quotient output bit one corresponds to all complementary full codes whose selected site is zero: four native `z` values.
2. Join incidence relates each retained `z` to its native input pairs `(x,y)` with `x join y=z`.

Keeping `z,x,y` bindings gives exactly the 48 pairs above. Keeping only their independent highlights does not.

The synthesized OR-from-NAND program gives a reader an additional local witness: negate the two selected input bits with NAND, then NAND those results. An output one excludes the input-bit pair `(0,0)` and permits exactly the other three pairs. The witness is recoverable from the displayed inputs and gate stages, rather than being an explanation retained only by the synthesizer.

## 9. Intermediate boards and graphical honesty

A physical NAND program operates on `Bit^k`. The native image `E(A)` can be a proper subset of that physical state set. The final output of a compiled native operation is guaranteed to belong to `E(A)` by (1); its internal gate outputs are not.

Every displayed intermediate board therefore needs one of these interpretations:

- An untyped physical program state, with no claim that it is a native member.
- A code under another declared convention, with its own checked decoder; the complementary convention is one example.
- A derived image of several native inputs, with equality of its bit vectors and a retained relation of input witnesses.

For the third case, a board `b = NAND(E(x),E(y))` can have native input-pair witnesses even when no native `a` satisfies `E(a)=b`. These are different denotations. The single-native-value preimage may be empty while the pair-witness relation is nonempty.

A figure of a new native computation should supply its input codes, the actual gate or extent operations the reader can execute, and a decoder or native witness sufficient for the promised answer. Merely printing the final mask beside an answer label does not demonstrate that capability. Encoding inputs, locating any legend, reading the result, and retaining selections belong in the usage cost.

## 10. Symmetry, comparison, and scope conditions

### 10.1 What is and is not determined

The method determines predicates, their induced operation signatures, their minimum separating families, and the permitted mask patterns. A stated layout criterion can determine more. It cannot derive an arbitrary aesthetic preference or a native metric that was not in the source.

A source automorphism transports predicates by precomposition. It preserves signatures and adequacy. If native usage weights, physical costs, candidate bounds, and label costs are also invariant, it preserves the objective. An equivariant selector cannot choose a single member of an orbit on which an automorphism acts without a fixed point. It must return the tied alternatives or use an explicitly supplied symmetry breaker.

For a finite distributive lattice, positive and complementary conventions may also have different operation costs: the native meet/join gate-count vectors are `(2,3)` and `(3,2)`. Neither vector dominates the other. If all other costs tie, knowing which operation is used more is sufficient to choose between them. Without that information, selecting one as universally better is unwarranted.

### 10.2 Recipe libraries and direct symbolic work

If a supplied recipe already includes exactly the same native predicate assignment, physical program, and reader procedure, its usage cost ties the synthesized convention. Its finding cost may be lower. No universal strict advantage over that baseline is possible.

The defensible contribution is that the native-to-mark assignment and native-to-program assignment are derived and certified from the native tables. A comparison must separately charge the search or fitting cost, the construction of dictionaries and figures, and the reader's actual operations. With finding costs `D` and `L` and per-use costs `u` and `v`, the relevant comparison is `D + N*u` against `L + N*v`, with declared tariffs. A native indexed lookup table may win some or all numerical workloads; that is an admissible result.

A library containing the general synthesis algorithm itself is extensionally the same method. The claim should not be framed as defeating every conceivable program library.

### 10.3 Verified conditions in the final report

No unresolved mathematical defect was found. The final report meets the following scope and accounting conditions:

1. It names the uniform, site-local restriction and limits the M3 and S3 refusals accordingly.
2. It derives source predicates and native-operation signatures by the finite tests, rather than assigning AND, OR, XOR, thresholds, or atoms through source-name branches.
3. It separates gate-count optimality, minimum-site optimality, and conditional layout optimality, and states their respective comparison domains.
4. It states the circuit resources, including reused strips and repeated inputs, and starts the truth-function search with only the two input projections. The explicit usage tariff charges registration, reads, writes, and readback.
5. It distinguishes intermediate physical states from masks with a native decoder.
6. It requires one native-operation program at every site of a convention and excludes nonlocal or mixed-site programs from the existence theorem.
7. It checks extent selection as a shortcut on retained layouts and does not infer its correctness from conservativity alone.
8. It retains joint source assignments through selection transfer and rejects the 16 false pairs introduced by independent marginals.
9. It accounts separately for convention finding, input encoding, physical calculation, reading, source retention, dictionaries, and inverse-code access.
10. It identifies native-ID ordering as a reproducibility convention rather than a source-invariant ordering of symmetric native values.
11. It proves fresh-expression correctness by structural induction and explicitly separates a preceding effect from an exact prior history, even for one history-valued pop.
12. It presents the binary medium and its locality bias as premises, while deriving native mark meanings and operation assignments within that medium.
13. It states that the selected native ID is hidden in the one-versus-two site-inspection experiment and excludes a free native-action lookup from that observation contract.
14. It distinguishes the local existence theorem from the extended physical language with extent actions, and supplies a separate mixed-language counterexample.
15. Its Klein reading comparison uses all three minimum predicate bases. For the original two questions, it selects the third basis that reads both directly; with all three distinct native questions, the exact two-site frontier consists of the three vectors in Theorem 4. Site permutations and complementary depictions add no better inspection vector.

The independent derivations above support these conclusions. The reviewed figures show the actual NAND stages, the native meaning of the selected sites, the four-way quotient ambiguity, and the convention under which an empty M3 mask denotes its native top value.
