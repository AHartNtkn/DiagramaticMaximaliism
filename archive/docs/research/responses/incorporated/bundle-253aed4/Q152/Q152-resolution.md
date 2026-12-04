# Q152 · Clarification derived from native laws

## Resolution

The relevant question is a **native contrast that can exclude an otherwise feasible design**. Ask it only while the surviving requirements lack a common adequate design at the stated resources. The intended use need not be identified uniquely.

This report supplies:

1. A terminating construction from finite native descriptions, with explicit use and conversation languages. It generates requirements, concrete comparisons, answer consequences, encoders, decoders, and a complete clarification policy.
2. An exact stopping theorem and an exact obstruction theorem. An obstruction can require a family of indistinguishable intentions; an incompatible pair need not exist.
3. Two independently specified action families: stacks and consumable resources. The same native compiler derives their success capabilities. For growing stacks it gives a compressed joint encoder and an exact exponential comparison bound; for resources it gives a linear number of questions without enumerating all requirements.
4. Exact solutions of both requested controls, including the constant-reading exception on finite threshold domains.
5. A meaning-changing alteration, an invariant change of presentation, inspectable figures, a complete dialogue, and runnable verification.
6. A proof that a total exact procedure cannot cover arbitrary computable native descriptions. Effective semantic finiteness is a substantive hypothesis.

The construction makes no claim about which capability a person prefers or which layout people find easier to read. Those claims would require evidence beyond the native mathematics.

## 1. Input, meanings, and resources

### 1.1 What is supplied and what is derived

The input consists of the native model or laws, a partial brief, a use language, a conversation/access language, and a resource contract. The language choices can be design assumptions, but they must be stated.

| Supplied description | Example used below | Derived result |
|---|---|---|
| Native states and operations | Finite states with partial commands | Legal executions and success sets |
| Partial brief | One nonconstant completion-status reading is required | All distinct readings consistent with the brief |
| Use language | Words over the native commands, optionally restricted by a finite automaton | A native program witnessing each derived reading |
| Permitted conversation | Construct and show two allowed states; ask whether the required reading differs | Realizable contrasts and their answer functions |
| Later access | The intended program is named after a state has been encoded | A separate decoder for each later named reading |
| Resources | At most `b` retained bits per selected state, plus the stated public implementation allowance | Common designs, policy leaves, or certified failures |

There is no input list of aims, scores, diagnostic questions, answers, or recommended figures. The finite tables in this report are outputs of the native construction.

Let `X` be the set of states that can be selected for encoding. Let `h` denote an intended use and

$$
f_h:X\longrightarrow Y_h
$$

its required deterministic readback. Distinguish three equivalences:

- Two program descriptions may be different strings but define the same function.
- Two different functions may have the same equality relation on states. For example, a binary predicate and its complement have the same equality relation.
- Two requirements with different equality relations may still admit a common design if enough storage is available.

The later name `h` is available to the decoder. A design is an encoder

$$
e:X\to M
$$

and decoders `d_h` satisfying

$$
d_h(e(x))=f_h(x)\qquad(x\in X).
\tag{1}
$$

The public design is independent of the selected state. A record's location, name, color, or connection to another retained record cannot disclose additional state-dependent information unless the resource contract charges it. In the worked one-bit figures, the retained message is just the displayed bit. The table of construction examples is the public specification of the encoder.

### 1.2 Assumptions about the conversation

One fixed intention satisfies the partial brief, so the semantic family is nonempty. If compilation finds no consistent reading, the procedure reports an inconsistent brief instead of returning a vacuous design. Replies are correct and use the declared meaning:

> Must the required reading return different results on these two native states?

For the success language this becomes:

> Must the intended continuation complete on exactly one of these two initial states?

“No” means that this distinction is not required; it does not forbid a more informative display. The formal answer is nevertheless determined by the intended reading. If the person cannot answer, the survivor set is unchanged. If the person requires several uses, or changes the requirement with context, the brief must admit that conjunction or context dependency. A theorem for a single stable reading does not prove progress under arbitrary replies.

No probability distribution over intentions or numerical value of a person's preferences is assumed.

### 1.3 Public implementation costs

The closed-form storage theorems below permit arbitrary finite encoders and decoders, with enough public description and construction time to implement them. A finite quotient can be implemented by an encoder table of `|X|` labels and decoder tables, or by a native formula or trie when available. These public tables are not free under a contract that charges their size. Query counts charge one binary reply per permissible comparison; generating and presenting its state descriptions is a separate cost. For example, a displayed length-`n` stack has `n` letters.

For a richer resource contract `R`, let `D_R` be the implementations allowed by a bounded program grammar, including their encoders, decoders, public data, source accesses, and time limits. Assume `D_R` can be generated finitely and each implementation can be checked. The exact stopping condition is then

$$
\mathcal A_R(H)
=\{d\in D_R:\ d\text{ serves every }h\in H\}
\ne\varnothing.
\tag{2}
$$

The policy theorem in Section 4 uses (2) unchanged. The partition formula in Section 3 is the exact specialization to a retained alphabet with unrestricted finite public implementation. It is not a claim that every quotient has a cheap circuit or a convenient physical layout.

## 2. Derive capabilities from native commands

### Theorem 1 — finite native completion-language compilation

Let `Z` be a finite set of ambient native states, let `X ⊆ Z` be the selected initial states, and let

$$
\delta_a:Z\rightharpoonup Z\qquad(a\in\Sigma)
$$

be the native partial commands. Let the permitted use language `L` be given by a finite automaton. The required reading for a word `w ∈ L` is whether its execution completes. The partial brief can, for example, exclude constant readings on `X`.

There is a terminating algorithm that derives all distinct allowed success readings, with an actual native word witnessing each reading. No list of readings is required as input.

**Construction.** Write

$$
E_w=\{z\in Z:\text{execution of }w\text{ is defined at }z\}.
$$

Native execution gives the recurrences

$$
E_\epsilon=Z,
\qquad
E_{aw}=\operatorname{pre}_a(E_w),
\qquad
\operatorname{pre}_a(S)
=\{z:\delta_a(z)\text{ is defined and belongs to }S\}.
\tag{3}
$$

Let the use automaton have states `Q`, initial state `q₀`, accepting states `F`, and transitions `q —a→ q′`. Maintain pairs `(q,E)` with native witnessing words:

1. For each `q ∈ F`, insert `(q,Z)` with witness `ε`.
2. From `(q′,E)` and `q —a→ q′`, insert `(q,pre_a(E))`, retaining witness `aw` when `w` witnesses `(q′,E)`.
3. Repeat to closure.
4. At `q₀`, restrict each extent to `X`, merge equal resulting functions, and apply the brief. A nonconstant-success brief retains exactly the nonempty proper extents on `X`.

There are at most `|Q| 2^|Z|` pairs. Queue-based saturation terminates, and breadth-first insertion gives a shortest witnessing word for each inserted pair. With explicit action tables, each preimage takes `O(|Z|)` table inspections. This is a finite bound, not a general polynomial bound in the number of native states.

**Proof of soundness.** Each seed describes an accepted empty suffix. A transition rule prepends a legal command and uses exactly its operational preimage. Induction on insertion derives both acceptance and the correct execution domain for every recorded word.

**Proof of completeness.** For an accepted word `aw`, its suffix `w` is accepted starting at the corresponding successor automaton state. Induction on word length supplies its domain there, and the preimage rule supplies the domain of `aw`. Thus every accepted word contributes its actual extent. Restriction to `X` is performed only after the ambient derivation, so intermediate states reached during execution are not discarded. ∎

The distinction between `Z` and `X` is necessary. A length-two stack is selected initially, but after one pop its length is one. Closing only on the initial states would compute the wrong continuation semantics.

For each allowed pair `(x,y)`, compute the derived reply

$$
a_{x,y}(h)=[f_h(x)\ne f_h(y)].
\tag{4}
$$

Both the capability and its answer consequences have now been derived from the native laws. The question is rendered by showing native constructions of `x` and `y`; the retained word witnesses explain exactly which capability each answer admits or excludes.

### Other effective native languages

The same finite mechanism applies to a finite typed term grammar: store each grammar state together with an extensional map from `X` to the finite result type; close under the native operations. Grammar states must be retained when equal maps admit different syntactic continuations. If the brief instead specifies an unknown map by finite equations, solve those equations over the finite model. Section 7 derives the binary-linear readings this way.

These alternatives are explicit ways to produce the finite semantic family required by the policy theorem. They do not assert that every informal use of a subject is expressible in the chosen language.

Completion status is also a specific output contract. It does not promise reconstruction of the final native state, physical resumption from the retained mark, or local updating of a display after each command. Those contracts require the corresponding state-valued readbacks or transition-compatible encoders. In particular, an enabledness quotient for an arbitrary restricted continuation language need not support local command updates.

## 3. Exact common-design stopping

For a nonempty surviving family `H`, define the equivalence relation

$$
x\sim_H y
\quad\Longleftrightarrow\quad
\forall h\in H,\ f_h(x)=f_h(y).
\tag{5}
$$

Equivalently, its equivalence classes are the nonempty inverse images of the joint readback

$$
x\longmapsto(f_h(x))_{h\in H}.
$$

### Theorem 2 — exact retained-message bound

A common design with at most `B` retained symbols exists exactly when

$$
\boxed{|X/{\sim_H}|\le B.}
\tag{6}
$$

For `b` bits, set `B=2^b`.

**Necessity.** If `e(x)=e(y)`, every decoder in (1) receives the same retained message, same public design, and same named use. Therefore every required output is equal. Each encoding class is a subset of one `~_H` class, so at least `|X/~_H|` messages are necessary.

**Sufficiency.** Encode the `~_H` class. For each code choose a public native representative `r`. The decoder for named `h` returns `f_h(r)`. Equation (5) proves that this result equals `f_h(x)` for every state assigned that code. Thus one encoding serves all surviving readings, with different decoders permitted. ∎

This is a necessity theorem for arbitrary encoders, not merely encoders from a chosen list of linear or geometric views.

### Portfolios and already-covered requirements

If existing views are `e₁,…,e_k`, their joint retained message is the tuple

$$
E(x)=(e_1(x),\ldots,e_k(x)).
$$

A proposed additional readback `g` requires no additional information exactly when

$$
E(x)=E(y)\ \Longrightarrow\ g(x)=g(y).
\tag{7}
$$

Then a decoder is obtained from one representative for each attained tuple. For example, on the length-two stacks below, the two views `[s=AA]` and `[s=AB]` already recover “pop A succeeds” by Boolean disjunction. Asking whether that latter capability is wanted cannot alter adequacy of the existing pair of views.

The cost of a joint design is not necessarily the sum of the separate output widths. Encode only the attained tuples. The stack trie construction in Section 5 makes this compression explicit on a growing family.

### Witness-valued requests

If the required output is a particular deterministic witness, it is another function and Theorem 2 applies. If the requirement instead permits **any** `y ∈ R_h(x)`, an encoded class `C` is adequate exactly when

$$
\forall h\in H,\quad\bigcap_{x\in C}R_h(x)\ne\varnothing.
\tag{8}
$$

The decoder chooses an element of this intersection. Equality kernels must not replace (8): the sets `{1,2}`, `{2,3}`, and `{1,3}` have nonempty pairwise intersections but empty three-way intersection. For finite native relations, enumerate partitions with at most `B` classes and check (8), or solve the equivalent finite constraint problem. This extends the stopping test; the allowed clarification language must still be specified independently. The deterministic theorem does not assume that binary state contrasts reveal every relational witness requirement.

## 4. Clarification, complete policies, and obstructions

Let `P` be the finite set of realizable native pairs generated under the access contract. Define conversational equivalence of intentions by

$$
h\equiv_P h'
\quad\Longleftrightarrow\quad
\forall p\in P,\ a_p(h)=a_p(h').
\tag{9}
$$

### Theorem 3 — constructive decision principle

Assume finite effective native compilation, finite realizable questions, stable correct replies, and the retained-alphabet implementation contract of Theorem 2. Then the procedure returns one of the following:

- **A common adequate design**, with decoders, when the stopping condition holds.
- **A concrete decision-changing native question and a complete continuation policy**, when a finite guaranteed policy exists.
- **An obstruction to guaranteed success**, with a conversationally indistinguishable family that has no common adequate design.

Under the retained-alphabet contract, a guaranteed finite policy exists exactly when

$$
\boxed{
\text{for every }C\in H/{\equiv_P},\quad |X/{\sim_C}|\le B.
}
\tag{10}
$$

Under the richer implementation contract, the common-design test, complete-policy criterion, and obstruction theorem remain true with each inequality replaced by `A_R(C) ≠ ∅`. The result then promises a native question in a guaranteed finite policy. The stronger collision-based feasible-view exclusion below additionally requires an available quotient encoder; arbitrary restricted implementation grammars need not supply one.

**Necessity.** All intentions in one class `C` give the same replies to every permitted question. Induction over an adaptive dialogue shows that they follow the same branch. Its final design must serve all of `C`.

**Sufficiency.** Ask every distinct permitted question. The answers determine a class `C`, and its common design is available by hypothesis. To stop earlier, test common adequacy after each reply and omit any question that does not split the current survivor set. Every nonterminal split strictly reduces that finite set. ∎

An obstruction certificate under (6) can list an indistinguishable family `C` and `B+1` native states from different `~_C` classes. For each pair of those states, supply a derived reading that separates them. The pigeonhole principle then excludes every `B`-symbol encoding. The separating reading can differ between pairs.

### What makes a question decision-changing?

Suppose every individual reading fits the budget, and a realizable pair `p=(x,y)` has both replies possible. Derive witnesses `h₀,h₁` with

$$
f_{h_0}(x)=f_{h_0}(y),
\qquad
f_{h_1}(x)\ne f_{h_1}(y).
$$

The feasible view `e₀=f_h₀`, or its equality-class code, merges `x` and `y`. A Yes reply excludes this actual view. A No reply leaves it possible because `h₀` survives. This proves a consequence on feasible designs; it is not merely separation of two names.

“Remains possible” does not mean “already safe for every remaining intention.” Either answer can require further questions. The full policy certifies when the final choice becomes safe. With a restricted implementation grammar, use an actual feasible implementation in this witness; do not assume the simple quotient meets its time or description bound.

### A policy for every allowed reply

For a survivor set `H`, put `H_p,a={h∈H:a_p(h)=a}`. The minimum worst-case number of further binary questions satisfies

$$
T(H)=
\begin{cases}
0,&\text{a common adequate design exists},\\
1+\displaystyle\min_{p\text{ splitting }H}
\max_{a:H_{p,a}\ne\varnothing}T(H_{p,a}),&\text{otherwise},
\end{cases}
\tag{11}
$$

with minimum over an empty set equal to infinity. A split has two strict subsets, so the finite recursion has no cycles. Infinite child values propagate. At a finite-valued node, retain a minimizing native pair; for each possible answer attach its recursively synthesized design or next question. A hard question limit `q` is met exactly when `T(H)≤q`.

The generic recursion is finite decision-tree synthesis. Its contribution here is that its semantic inputs and implementation certificates are generated from native descriptions, and its leaves demand adequacy rather than unique intention identification. No generic speedup over an already supplied finite answer table is claimed.

Under the retained-alphabet contract, if a class violates (10), a nonempty finite source admits an attainable repair: increase storage to `ceil(log₂|X|)` bits and retain the native-state index, or weaken the requested output. When each requirement is individually feasible, allowing all constructible pair comparisons is another repair: with full pair access, conversationally equivalent deterministic readings have equal kernels, so an individually feasible representative serves the entire class. An individual requirement that already exceeds the budget instead requires a resource or output change. For restricted implementation grammars, changed public data, construction, and decoding costs must also pass (2). More economical repairs are computed in Section 7.

### Collective incompatibility

Pairwise feasibility is insufficient for (10). Three independent binary coordinate readings have a common design for each pair at two bits, while all three need three bits. Section 7 derives a conversationally indistinguishable instance from additive laws, without supplying those three aims as an input menu.

## 5. First native family: pop programs and stack views

### 5.1 Independent specification

Fix `n≥1`. The ambient states are

$$
Z_n=\{A,B\}^{\le n}.
$$

The initial selected states are exactly

$$
X_n=\{A,B\}^{n}.
$$

The top is written at the left. Native commands are

$$
\operatorname{pop}_A(Au)=u,
\qquad
\operatorname{pop}_B(Bu)=u,
$$

undefined elsewhere. The brief requires the nonconstant success reading for one unknown word of commands. All finite command words are admissible; the native laws and nonconstancy automatically exclude the empty word and words longer than `n`.

By induction on execution length, Theorem 1 specializes to

$$
f_w(s)=[w\text{ is a prefix of }s].
\tag{12}
$$

This family of capabilities was not supplied as a menu. It follows from pop execution.

### 5.2 Construct the comparison from the laws

Let `C_w` be the length-`n` states beginning with `w`. For two surviving words whose equality kernels differ, exchange their names if needed so the shorter prefix is called `u` in the first case:

- If `u` is a proper prefix of `v`, construct a state `s` beginning with `v`. Construct `t` beginning with `u` but disagreeing with `v` at the next position. Fill unused positions with `A`. The program `u` completes on both, whereas `v` completes only on `s`.
- If neither word prefixes the other, their success sets are disjoint. Construct `s` beginning with `u` and `t` outside both success sets, using their two-word prefix trie. Then `u` separates the pair and `v` does not.

The second construction fails precisely when the two success sets cover `X_n`. For two nonempty binary prefixes, this is the pair `A,B`. Their readings are complements. They have the same kernel, and a single top-symbol bit already serves both. The method therefore suppresses the proposed clarification between them.

These constructions discover both the displayed pair and the capability changed by the answer. They do not use a distinction matrix as input.

### 5.3 Candidate figures and native readbacks at n=2

Native compilation produces the following functions. `1` is a filled retained cell and `0` an unfilled retained cell.

| Later named program | Initial `AA` | Initial `AB` | Initial `BA` | Initial `BB` |
|---|---:|---:|---:|---:|
| `A` | 1 | 1 | 0 | 0 |
| `B` | 0 | 0 | 1 | 1 |
| `AA` | 1 | 0 | 0 | 0 |
| `AB` | 0 | 1 | 0 | 0 |
| `BA` | 0 | 0 | 1 | 0 |
| `BB` | 0 | 0 | 0 | 1 |

There are five one-bit requirement classes, since `A` and `B` use complementary decoders on one top-symbol bit. The candidate figures and the common two-bit figure are in [Q152-stack-views.svg](Q152-stack-views.svg). [Q152-figures.html](Q152-figures.html) permits state selection, encoder selection, later program naming, and inspection of a collision when a proposed decoder cannot exist.

For example, the top-symbol display assigns the same bit to `AA` and `AB`. The native execution `AA` completes on the former and fails on the latter. That concrete collision proves that this view cannot answer the two-pop capability. The singleton view `[s=AA]` does answer it.

### 5.4 Complete worked dialogue

Each question asks whether the intended continuation must complete on exactly one of the two displayed stacks.

| Current replies | Show this native pair | Yes licenses or asks | No licenses or asks |
|---|---|---|---|
| None | `AA`, `AB` | Ask `AA`, `BA` | Ask `BA`, `BB` |
| First Yes | `AA`, `BA` | Store `[s=AA]` | Store `[s=AB]` |
| First No | `BA`, `BB` | Ask `AA`, `BA` | Store `[s starts with A]` |
| First No, then Yes | `AA`, `BA` | Store `[s=BA]` | Store `[s=BB]` |

On the first-No, second-No branch, `A` and `B` both survive. If the retained bit is `[s starts with A]`, the later decoder returns that bit for `A` and its complement for `B`. The intended action remains unresolved at the valid stopping point.

The worst depth is three. Five incompatible one-bit kernel classes require at least five leaves, hence at least `ceil(log₂5)=3` binary questions in the worst case. The displayed policy attains it. The executable derives this policy by (11); its quotient labels may complement a displayed bit, with the decoder changed accordingly.

At two bits, retain both stack letters. Every derived success reading becomes readable immediately, so the initial stopping test suppresses the entire dialogue.

### 5.5 Joint compression on growing stacks

For a finite surviving set `S` of programs, let `p_S(s)` be the longest selected prefix of `s`, or a null label if no program in `S` prefixes `s`. Then

$$
\forall w\in S,\ f_w(s)=f_w(t)
\quad\Longleftrightarrow\quad
p_S(s)=p_S(t).
\tag{13}
$$

**Proof.** The programs in `S` that prefix `s` are exactly those that prefix its longest selected prefix. Equal labels therefore give equal readbacks. If two nonnull labels differ, the longer label in the prefix-comparable case, or either appropriate label in the incomparable case, separates the states. A nonnull label also separates its state from a null-labelled state. ∎

With `k=|S|`, at most `k+1` labels are possible. Omit labels with no length-`n` extension avoiding a deeper selected prefix. A trie computes those nonempty residues without listing all `2^n` initial states: below a selected node, an unfilled branch before depth `n` witnesses an extension, while deeper selected nodes are excluded from that node's residue. The encoder reads a state along the trie and remembers its deepest marked node. The decoder tests whether the later word prefixes that stored label; the null label gives false.

Thus the exact number of retained bits is

$$
\left\lceil\log_2\#\{p_S(s):s\in X_n\}\right\rceil
\le\left\lceil\log_2(k+1)\right\rceil.
\tag{14}
$$

The public trie has at most `1+Σ_{w∈S}|w|` nodes, with the corresponding child references and code labels charged as public data. This can replace `k` separately stored view bits. For `S={A,B}`, only two labels are attained and one bit suffices.

### 5.6 Exact comparison cost for full-length programs

If the brief promises `|w|=n`, then `f_w(s)=[s=w]`. For `n≥2`, there are `N=2^n` pairwise incompatible one-bit requirements. A pair comparison returns Yes for at most the two named candidates.

The exact optimal worst-case question count is

$$
\boxed{2^{n-1}.}
\tag{15}
$$

**Lower bound.** Follow No replies. Each question excludes at most two candidates. After `N/2−1` questions at least two remain. Their singleton predicates have different kernels because `N≥4`, so one bit cannot serve both.

**Upper bound.** Ask disjoint pairs through the first `N−2` candidates. A Yes leaves its two names; compare one with any third state, now known not to be the target, to decide which. If all those pair questions return No, compare one of the last two candidates with an excluded state. At most `N/2` questions are used.

A binary counter can generate those state pairs. The policy needs `O(n)` working bits for candidate indices and does not materialize the exponential requirement table. It still requires exponentially many questions: this is a restriction of the permitted conversation, proved from the native answer rule. Storing the `n` stack bits removes every clarification question.

## 6. Second native family: consumable resources

Fix `n≥1`. Independently specify states `S ⊆ {1,…,n}` and native commands

$$
\operatorname{take}_i(S)=S\setminus\{i\}
\quad\text{when }i\in S,
$$

undefined otherwise. All such states can be selected. The same brief asks for one nonconstant completion-status reading of an unknown command word.

A repeated resource index makes the word fail everywhere. Otherwise, induction over the word derives

$$
f_K(S)=[K\subseteq S]
\qquad(\varnothing\ne K\subseteq\{1,\ldots,n\}),
\tag{16}
$$

where `K` is the set of consumed resources. Native commutation of distinct consumptions makes different orders define the same reading. The empty word gives a constant and is excluded by the brief.

Let `U={1,…,n}`. Construct the comparison `(U,U\{i})` by applying `take_i` to the full inventory. Equation (16), rather than an input answer table, proves

$$
a_{U,U\setminus\{i\}}(K)=[i\in K].
\tag{17}
$$

This discovers a concrete missing-resource comparison and the capability it changes. A Yes says that a continuation requiring resource `i` remains possible and an encoder that ignores that requirement can fail; No removes that necessity.

For `n≥2`, distinct nonempty `K` give distinct noncomplementary binary functions: all are true at `U`, and a set belonging to one principal filter but not the other witnesses distinctness. Therefore one retained bit requires identifying `K`. There are `2^n−1` possibilities, so `n` binary questions are necessary in the worst case. Equation (17) gives an attaining policy. An all-No transcript for the first `n−1` resources forces the last resource to be required and can stop early. For `n=1`, the brief already determines the sole nonconstant requirement and no question is needed.

For example, with three resources, replies Yes, No, Yes to the missing-1, missing-2, missing-3 comparisons derive `K={1,3}`. Store the bit

$$
[1\in S\ \land\ 3\in S].
$$

The later native program can be `take₁;take₃` or `take₃;take₁`; both decode to that bit. The order remains unresolved and has no design consequence under the native law.

Alternatively, retain all `n` membership bits of `S`. Every reading in (16) is then a conjunction of named stored bits, so no elicitation is required. The `n`-question construction stores only `K` as public data and computes its conjunction when encoding a state. It avoids enumerating the `2^n−1` readings or all pairs of the `2^n` source states.

The executable's stack, resource, and altered-bag specifications supply only states, operations, selected-state sets, a use automaton, and the nonconstant-success brief. The generic compiler does not inspect their domain names to derive capabilities.

## 7. Binary-linear control

Let `V=F₂^d`, `d≥2`. The promised reading is additive, binary, and nonconstant.

### 7.1 Derive requirements and comparison answers

Choose a basis `e₁,…,e_d` for computation. Additivity implies `f(0)=0` and

$$
f(x)=\sum_{i=1}^d x_i f(e_i).
$$

Thus the alternatives are derived as

$$
f_\alpha(x)=\alpha\cdot x,
\qquad
\alpha\in\mathbf F_2^d\setminus\{0\}.
\tag{18}
$$

For a comparison of native states `x,y`, addition gives

$$
a_{x,y}(\alpha)
=f_\alpha(x)+f_\alpha(y)
=f_\alpha(x+y).
\tag{19}
$$

A comparison at difference `v` therefore learns `α·v`.

### 7.2 Exactly what one bit requires

If a nonconstant binary function factors through a binary encoding `e`, its decoder must be a bijection on the two used messages. Hence `e=f` or `e=1−f`. Distinct nonzero additive readings cannot be complements because both are zero at the native zero vector. A common one-bit design therefore exists exactly when a single functional survives. This proof allows different decoders for different later names.

After queried differences span a subspace `W` of rank `r`, the replies determine a restriction `a∈W*`. The surviving set is

$$
S=\{f\in V^*\setminus\{0\}:f|_W=a\},
\qquad
|S|=2^{d-r}-\mathbf 1_{a=0}.
\tag{20}
$$

Restriction has kernel `W^⊥` of dimension `d−r`; its nonempty fibres are affine translates of that kernel. Excluding zero yields (20).

If `a≠0`, one-bit adequacy requires `r=d`. If every answer is zero, `r=d−1` already leaves the unique nonzero annihilator. Rank `d` with all-zero replies contradicts the promise. Asking a basis attains worst-case depth `d`, and the binary-leaf bound `ceil(log₂(2^d−1))=d` proves optimality.

### 7.3 General retained-bit allowance

For arbitrary survivors `S`, let

$$
s=\dim\operatorname{span}(S).
$$

The joint equality classes are the cosets of `span(S)^⊥`, so there are `2^s` classes. Exactly `s` retained bits are necessary and sufficient by Theorem 2, even for nonlinear encoders. Store the values of a basis of `span(S)` and decode each named functional by its basis coefficients.

For the transcript in (20), when `r<d`,

$$
s=d-r+\mathbf 1_{a\ne0}.
\tag{21}
$$

When `a=0`, all nonzero elements of `W^⊥` span `W^⊥`. When `a≠0`, the survivors are `f₀+W^⊥`, and their linear span is `W^⊥+span{f₀}`.

For `1≤b<d`, the optimal worst-case number of comparisons for a common `b`-bit design is

$$
\boxed{d-b+1.}
\tag{22}
$$

Ask independent differences, stopping on an all-zero rank-`d−b` transcript or otherwise at rank `d−b+1`. For a lower bound, a possible intention can give a nonzero answer at the first informative comparison. On that branch rank `r` requires `d−r+1` retained bits, so `d−b` questions cannot suffice. For `b≥d`, store all coordinates and ask nothing. For `b=0`, no promised nonconstant reading is feasible.

### 7.4 Restricted differences

Suppose comparisons have differences only in a proper subspace `W`. Pick `0≠k∈W^⊥`, choose `f∉{0,k}`, and put `g=f+k`. Both are nonzero, distinct, and agree on every allowed difference. They are conversationally indistinguishable and cannot share one retained bit.

The ambiguity is not present on every branch: when `W` is a hyperplane and the restriction is zero, the sole survivor is its nonzero annihilator. Equations (20) and (21) give the exact answer for every restriction and storage allowance.

To separate the exhibited pair, allow a difference `v` with `k(v)=1`. Extending allowed differences to a basis permits full identification. Increasing storage to `d` bits permits every reading immediately, even if no additional differences become realizable.

### 7.5 An indistinguishable family with no incompatible pair

Take `d=3`, two retained bits, and allowed differences

$$
W=\operatorname{span}\{111\}.
$$

If the reply at `111` is one, additivity derives precisely

$$
x_1,\quad x_2,\quad x_3,\quad x_1+x_2+x_3.
\tag{23}
$$

They give identical replies on all permitted comparisons. Every pair fits two bits; the family needs three because it includes the three coordinates. Thus a two-intention incompatibility certificate does not exist at this budget, although a genuine obstruction does.

An attainable access repair is one comparison at difference `e₁`:

| Reply at `111` | Reply at `e₁` | Surviving readings | Adequate two-bit encoding |
|---|---:|---|---|
| 1 | 0 | `x₂`, `x₃` | `(x₂,x₃)` |
| 1 | 1 | `x₁`, `x₁+x₂+x₃` | `(x₁,x₂+x₃)` |
| 0 | Unneeded | `x₁+x₂`, `x₁+x₃`, `x₂+x₃` | `(x₁+x₂,x₁+x₃)` |

Every leaf leaves multiple uses unresolved. Every named readback is nevertheless a linear combination of the retained bits. The third row is an explicit instance where the initial reply already makes further clarification unnecessary.

## 8. Threshold control

This control uses exact ordered comparisons. A later named threshold must support comparisons with the public selected settings, or supply the equivalent finite cut index when the read domain is finite. The lower bound grants this exact public comparison ability; it arises from what the clarification transcript and retained message omit.

Let

$$
f_t(x)=\mathbf 1[x\ge t],
\qquad x\in[0,1],\ t\in(0,1).
\tag{24}
$$

For `x<y`, a pair comparison has answer

$$
a_{x,y}(t)=1\quad\Longleftrightarrow\quad x<t\le y.
\tag{25}
$$

The upper-side equality convention determines the closed right endpoint.

### 8.1 No finite transcript is adequate on the continuum

Every full-domain threshold reading is nonconstant and zero at `0`. Two distinct thresholds give different, noncomplementary functions, so the binary-decoder argument of Section 7 shows that one bit cannot serve both.

More strongly, fix any finite adaptive transcript followed by a true threshold `t`. Let

$$
\ell=\max\bigl(\{0\}\cup\{p:p\text{ was shown and }p<t\}\bigr).
$$

There are finitely many shown settings, so `ℓ<t`. Choose `s` with `ℓ<s<t`. Every shown setting below `t` is below `s`; every shown setting at or above `t` is also at or above `s`. All shown side bits, and therefore all pair answers, agree for `s` and `t`. Adaptivity chooses the same questions because preceding replies agree.

The two full-domain requirements are incompatible with one retained bit. Hence **no finite transcript is an adequate stopping point**, even if the policy is permitted an unbounded but finite number of questions on each run.

The same transcript leaves all thresholds in a nontrivial interval immediately to the left of `t`. Arbitrarily many selected settings in that interval are pairwise separated by surviving thresholds. Their common quotient is infinite. Increasing storage to any fixed finite number of bits still cannot solve this exact full-continuum problem after finitely many comparisons.

This is not permanent indistinguishability under all comparisons: for any fixed `s<t`, the pair `(0,s)` separates those intentions. The obstruction has the quantifiers “for every finite dialogue, some incompatible intentions share its transcript,” not “one fixed incompatible pair agrees on every possible question.”

An attainable output change is the finite-setting restriction below. Another access change is to keep access to the original setting until the threshold is named; that directly changes the one-side-bit/no-source-access contract. Merely requesting more finite comparisons does not remove the exact continuum obstruction.

### 8.2 Restrict the read domain to a finite set

Let

$$
A=\{x_1<\cdots<x_n\}\subseteq[0,1],
\qquad
r(t)=|\{i:x_i<t\}|.
$$

The required reading on `A` is exactly `r(t)` zeros followed by `n−r(t)` ones. For an interior cut `1≤r<n`, its threshold cell is

$$
(x_r,x_{r+1}]\cap(0,1).
\tag{26}
$$

An all-one cell `(0,x₁]∩(0,1)` exists if `x₁>0`; an all-zero cell `(x_n,1)` exists if `x_n<1`. If `m=|A∩(0,1)|`, there are `m+1` distinct readings. Crossing an interior selected setting changes the reading; an unselected threshold movement within one cell does not. When `A` is empty there is one empty reading.

The two possible constant readings require no state information. A decoder can return zero or one regardless of the message. Therefore identifying the threshold cell is stronger than necessary for one-bit adequacy.

For `n≥2`, there are exactly `n−1` nonconstant cuts. Two different nonconstant cuts cannot share one bit: they differ, and both are zero on `x₁` and one on `x_n`, so they are not complements. A one-bit leaf may retain any constant readings and at most one nonconstant cut.

**Example.** On `{0.2,0.5,0.8}`, the possible readings are `111,011,001,000`. Ask whether `0.2` and `0.5` must differ.

- Yes leaves `011`; retain that bit.
- No leaves `111,001,000`; retain `001`. The later decoder is respectively constant-one, identity, or constant-zero.

One question suffices, and three different required functions can remain at an adequate leaf.

### 8.3 Exact finite-setting bounds

If `k` distinct nonconstant cuts survive, their joint quotient on nonempty `A` has exactly `k+1` classes. Each cut separates one new adjacent boundary, and no other boundary is separated. Thus

$$
\boxed{\text{common }b\text{-bit adequacy}\iff k+1\le2^b.}
\tag{27}
$$

For `n≥2`, put `N=n−1` and, for `b≥1`, `L=2^b−1`. The exact optimal worst-case number of pair comparisons is

$$
\boxed{
q^*(n,b)=\left\lceil\log_2\left\lceil\frac{N}{L}\right\rceil\right\rceil.
}
\tag{28}
$$

**Lower bound.** Each adequate leaf admits at most `L` nonconstant cuts. A depth-`q` binary tree has at most `2^q` leaves, so `N≤2^qL`.

**Upper bound.** Group the ordered cuts into consecutive groups of at most `L` cuts and binary-search the group. The realizable pair `(x₁,x_{j+1})` returns Yes precisely for nonconstant cut indices `r≤j`. It realizes every required group-boundary test. Constant intentions always reply No and can remain with the final group. ∎

At one bit, the optimum is `ceil(log₂(n−1))`, including zero questions for `n=2`. If `n≤1`, no questions and no retained bits are needed. If `b=0` and `n≥2`, a nonconstant intended cut is individually infeasible. Retaining the index of the selected setting uses `ceil(log₂n)` bits for `n≥1` and serves every threshold without clarification.

When both endpoints `0,1` belong to `A`, every reading is nonconstant; ordinary bracketing of the threshold cells then coincides with one-bit adequacy. When constant readings are possible, stopping at common adequacy can be earlier.

## 9. Meaning change and presentation invariance

### 9.1 Change the native law: stacks to bags

Replace top-matching removal by removal of any available symbol from a multiset. States are pairs of counts, and the same command grammar now gives

$$
f_w(a,b)
=[\#_A(w)\le a\ \land\ \#_B(w)\le b].
\tag{29}
$$

The strings `AB` and `BA` now denote the same native state. Programs `AB` and `BA` have identical success readings. In the stack subject, `AB` completes on `AB` and fails on `BA`; that difference motivated a valid clarification. In the bag subject the alleged pair is not two distinct native states, so that clarification disappears.

For two symbols selected in total, the bag states are `AA`, `AB=BA`, `BB`. The success reading for `A` is true on the first two, the success reading for `B` on the last two; they are no longer complements because both are true at the mixed state. Thus the former top-symbol one-bit stop for the pair of requirements fails: their joint quotient has three classes. The compiler detects both the identification of the order-sensitive readings and this changed one-bit requirement.

### 9.2 Change only the presentation

Reverse each displayed stack word and designate the right end as its top. Let `ρ` be reversal and transport each pop by

$$
\delta'_a=\rho\circ\delta_a\circ\rho^{-1}.
$$

Induction over execution gives

$$
f'_w(\rho(s))=f_w(s).
\tag{30}
$$

Transport selected states, permissible pairs, and costs by the same bijection. All answers, joint class counts, decoder obligations, and achievable policy depths are preserved. A deterministic tie-break can choose a different equivalent question after renaming; the theorem preserves the set of valid transported policies, not an arbitrary lexical preference.

### 9.3 Change the selection contract

If shorter initial stacks, including empty, become selectable, the readings for `A` and `B` have signatures `(1,0)`, `(0,1)`, and `(0,0)`. They need three symbols, hence two bits. The original one-bit stopping branch depended on the explicit exact-length initial-state promise. This is a genuine contract change, not a drawing change.

## 10. Why the effectivity hypotheses cannot be removed

There is no total exact native procedure of the requested kind for arbitrary computable descriptions, even when each possible reading is individually feasible with one bit.

Given a machine `M`, define a total computable bounded-simulation function

$$
s_M(0)=0,
\qquad
s_M(n+1)=[M\text{ halts within }n\text{ steps}].
$$

Use native states `(n,z)∈N×F₂` and a binary use parameter `i`. The native expression

$$
f_i(n,z)=z\mathbin\oplus i\,s_M(n)
\tag{31}
$$

generates the two allowed readings. Both are nonconstant binary functions. Allow all constructible pair comparisons.

If `M` never halts, both readings equal `z`. A common one-bit design exists; no decision-changing question or genuine access obstruction exists.

If `M` halts, choose `n` with `s_M(n)=1`. At `(0,0)` both readings are zero, while at `(n,0)` they differ. Their kernels are different and they are not complements, so no common one-bit design exists. The displayed pair is a valid decision-changing question. Full pair access leaves no permanent obstruction.

A total algorithm that always returns a valid common design, a genuinely decision-changing clarification, or a genuine impossibility certificate could therefore decide halting from the kind of result returned. This contradicts undecidability of machine halting; equivalently, a putative halting decider yields a machine that halts exactly when that decider predicts it will not halt on its own description. The reduction is specific to the present design contract. The underlying computability obstruction is the classical one [4].

An unrestricted total procedure is therefore impossible. Finite effective semantic closure supplies one explicit sufficient restriction; other infinite families require separate decision and synthesis arguments. The exact threshold example separately shows that even a simple effective parametric family can fail through its finite-answer access contract.

## 11. What this adds and when another question has value

### 11.1 Comparison with the relevant baselines

| Baseline | What remains to be supplied there | Work done here |
|---|---|---|
| Preference or utility elicitation | Which outcomes are being compared, the query semantics, and a preference model | Native laws generate the capability functions, concrete legal comparisons, and consequences on readback designs |
| Exhaustive search on a finite aims/replies table | The table itself | Native semantic compilation and witness extraction produce it when finite; the generic policy recursion then uses the standard finite search |
| Show every view when affordable | A correct account of total resources and coverage | Test the attained joint partition first; use compressed joint encodings when cheaper; suppress questions already rendered irrelevant |
| Identify the hidden intention | Complete identification, even when several uses admit one design | Stop exactly when the surviving family admits a common adequate implementation |

Decision-focused stopping is not new to preference elicitation. For example, minimax-regret elicitation explicitly seeks useful decisions without recovering a full utility function [1]. Query learning likewise studies what a specified query interface can identify [2]. The present result does not claim to originate either principle. Its distinct obligation in this request is deriving the questions and required distinctions from native operations, then stopping at exact readback adequacy.

The counterexample character is also related to synthesis methods that alternate candidate implementations and concrete failure witnesses [3]. Here a failure witness has two roles that must stay separate: the mathematics establishes what a proposed design loses; the person establishes whether that loss violates the intended use. The source alone cannot answer the latter.

The three project antecedents have compatible but different roles. Q124 derives readings before choosing a task; Q128 constructs and prices linked views; Q141 checks coverage of a declared purpose [5–7]. The added step here is a conversation about the still-unknown purpose, with native witnesses and a resource-sensitive stopping theorem. This report uses the named summaries at commit `1de9bbe`, not unexamined claims about their linked implementation bundles.

The growing-family contributions are explicit:

- Consumable-resource equations yield the missing-resource comparisons and an optimal `n`-question policy without the exponential menu.
- The prefix laws yield native separating stacks and a joint trie encoder using at most `ceil(log₂(k+1))` retained bits for `k` surviving programs.
- Full-length pop programs admit a policy with `O(n)` working storage but require exactly `2^(n−1)` pair comparisons at a one-bit output budget.
- The linear and finite-threshold formulas quantify when a larger common display makes clarification unnecessary.

These are proved properties of the declared languages and access contracts. They are not claims of universal automatic diagram invention or measured reader performance.

### 11.2 Conditions for further clarification to have value

For correctness at a fixed resource cap, another question has value only relative to an unresolved design decision. The following distinctions are exact:

1. If `A_R(H)≠∅`, clarification is unnecessary for adequacy. It can still matter for a separately stated aim such as reducing storage or choosing among layouts, but no such aim should be silently invented.
2. If `A_R(H)=∅` and the policy value is finite within the conversation budget, clarification can make the requested design feasible. A minimizing policy supplies every next question and every terminal implementation.
3. If an indistinguishable class is incompatible, the present conversation cannot guarantee an adequate result. Some answers on other branches can still help; they do not remove the certified bad branch.
4. If a finite question budget fails despite full eventual distinguishability, change that budget or the requested output. Do not misreport a transcript-relative obstruction as a globally indistinguishable pair.
5. If replies are unreliable, the intention changes, or the language excludes a required use, the stated guarantees do not apply. Error models, revision rules, or a larger language must become explicit inputs.

Without a probability model for intentions and a cost or utility for the exchange, no numerical expected value of asking is determined. The results here establish guaranteed feasibility, worst-case question counts, and specific changes in admissible designs.

## 12. Reproducibility and claim checks

The complete executable is [q152_check.py](q152_check.py). It uses the Python standard library and accepts a new native JSON specification; no aim table is required. Run:

```sh
python3 q152_check.py --out evidence.json
python3 q152_check.py --model stack-source.json --bits 1
node q152_figures_check.cjs
```

The first command writes the derived evidence and the three independent source specifications. The second derives the stack alternatives and complete policy from its native specification. The generated [evidence.json](evidence.json) records views, decoder tables, policies, and obstruction certificates.

The replay performed for this submission passed:

| Verification | Cases |
|---|---:|
| Every two-command partial transition model on two states, with unrestricted and exact-length-two grammars, compared with direct forward word execution | 162 |
| A total-action source with no nonconstant success reading is reported as an inconsistent brief | 1 |
| Every subset of the six derived length-two stack readings, checked against all 16 binary encoders on four states | 64 |
| Longest-selected-prefix equality checked against joint readback equality for every stack-reading subset | 64 |
| Native law change, transported presentation, and selected-domain alteration | 3 |
| Resource specifications for `n=1,…,5`, with native compilation checked against the proved conjunction formula | 5 |
| Every realized restriction class for every subspace in dimensions `2,3,4`, checked against the linear formulas | 366 |
| Every subset of `{0,1/4,1/2,3/4,1}` at bit allowances `1,2,3`, checked against the threshold bound and actual policy decoders | 96 |
| Pairwise but not collective compatibility for the three relational witness sets | 1 |

Additional checks verify the exact full-length-stack policy depths for `n=2,3`, the collective two-bit linear obstruction and its one-question repair, and every decoder at every returned policy leaf. Native closure certificates are independently checked by forward execution, seed inclusion, and closure under every native preimage. The first establishes attainability; the latter two establish completeness by induction on words.

The separate [q152_figures_check.cjs](q152_figures_check.cjs) reads the HTML's actual script and passed 204 exact native/encoder/policy assertions plus eight DOM-handler simulation assertions. The SVG was rasterized and visually inspected. The DOM simulation does not test browser layout; no real-browser layout test is claimed.

Finite checks validate these implementations and examples. The arbitrary-dimension, arbitrary-length, continuum, and undecidability conclusions rest on the proofs above, not on finite tests.

## 13. Disposition of the request

| Requested issue | Resolution |
|---|---|
| Derive requirements without a supplied aim menu | Native preimage/grammar compilation; additive-law derivation; Sections 2, 5–8 |
| Generate an actual comparison and show its design consequence | Native word witnesses, prefix-state construction, missing-resource construction, and feasible-view exclusion; Sections 4–6 |
| Give a next action for every allowed reply | Exact policy recurrence and complete worked dialogue; Section 4 and Section 5.4 |
| Recognize that several views may already cover a requirement | Joint equality criterion and compressed trie; Sections 3 and 5.5 |
| Stop while identifying unresolved uses | Common-adequacy theorem; complementary pops, resource order, linear repair leaves, and constant-threshold example |
| Exhibit failure and an attainable change | Restricted-subspace family and explicit access repair; exact continuum failure and finite-domain change |
| Go beyond the supplied controls | Independent native stack/resource specifications, compressed growing policies, and exact lower bound |
| Exercise a semantic alteration and harmless presentation change | Bag law, stack reversal with transported top, and their readbacks; Section 9 |
| State the limit of a universal procedure | Halting reduction; Section 10 |
| Compare with standard elicitation and exhaustive search | Section 11; no claim that generic finite decision-tree search is new |

The positive theorem is complete under its stated hypotheses. The unrestricted total-algorithm extension is impossible by Section 10. Choosing an actual person's preference, or claiming a human advantage for a layout, is not determined by the supplied mathematical subject and has not been fabricated.

## References

1. Tianhan Wang and Craig Boutilier, *Incremental Utility Elicitation with the Minimax Regret Decision Criterion*, IJCAI 2003. [Proceedings and primary paper](https://ijcai.org/proceedings/2003/46).
2. Dana Angluin, *Learning Regular Sets from Queries and Counterexamples*, Information and Computation 75 (1987), 87–106. [Primary paper](https://people.eecs.berkeley.edu/~dawnsong/teaching/s10/papers/angluin87.pdf).
3. Armando Solar-Lezama, *Program Sketching*, International Journal on Software Tools for Technology Transfer 15 (2013), 475–495. [Author manuscript and bibliographic record](https://dspace.mit.edu/entities/publication/ba8c3c2f-ab29-4334-bcb1-abcb8da0f6a9).
4. A. M. Turing, *On Computable Numbers, with an Application to the Entscheidungsproblem*, Proceedings of the London Mathematical Society, series 2, 42 (1936–1937), 230–265. [Paper text](https://theory.stanford.edu/~trevisan/cs172-07/turing36.pdf).
5. *Q124 · Discovering readings before selecting a task*, project summary at `1de9bbe`. [Source](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1de9bbe/archive/docs/research/addressed/Q124.md).
6. *Q128 · Discover collections of related views and carry their witnesses*, project summary at `1de9bbe`. [Source](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1de9bbe/archive/docs/research/addressed/Q128.md).
7. *Q141 · Deriving gaps in the readings of a diagram family*, project summary at `1de9bbe`. [Source](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1de9bbe/archive/docs/research/addressed/Q141.md).
