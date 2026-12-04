# Q145 resolved: correspondences that survive identification of labels

## Result and scope

The requested device can be constructed for an effective language of finite-support native presentations. It has three outcomes:

1. **An intrinsic reversible reader:** a bijection natural under every finite label map, with native decoding in both directions.
2. **An obstruction:** actual native items and label maps whose requirements contradict one another.
3. **A precise retained reader or fibre relation:** when an intrinsic reader fails, it retains exactly the information required by a stated observation policy, or displays every compatible partner.

The structural result beyond the controls is a uniform rule for iterated native triple constructors. It derives a recursive system of role switches, then derives reusable unordered subtree types and exact output codes. These codes decide agreement, absorb dependent switches after a merger, recover actual native items, and update under every further label map. No complete list of role permutations is needed.

For a tree with \(N=2^h\) expanded leaf coordinates, there can be \(2^{N-1}\) promised partners. The producer uses at most \(2N-1\) type records. Its exact metadata requirement is

\[
\left\lceil\log_2 C(\tau)\right\rceil,\qquad
C(\{\alpha,\beta\})=
\begin{cases}
2C(\alpha)C(\beta),&\alpha\ne\beta,\\
C(\alpha)^2,&\alpha=\beta.
\end{cases}
\]

Here \(\tau\) is inferred from the current native item. Equal child types reuse one codebook; their independently chosen output codes remain separate.

Two qualifications are part of the result. First, the minimum metadata depends on what the reader promises to recover: a native item, a selected label, and a historical trial identity are different observations. Second, two colors naming generators of a large group do not themselves realize every group element in a one-step constructor. The exact lower bound counts reachable promised partners.

The package supplies the complete producer, an independent checker, a standalone interactive figure, static figures, native input files, and generated certificates. All claims below either have proofs here or executable checks in those files. Finite tests supplement the proofs; they do not replace the all-size arguments.

## 1. Input language, equality, and the reader

### 1.1 Native syntax and admitted maps

The label domain is any finite set \(X\). Labels have equality and can be supplied as interned handles. They have no required ordering. Every function \(f:X\to Y\) is admitted.

The implemented constructor language has:

- labels;
- finite ordered records with named positions;
- partitions of those positions into nonempty blocks, with distinct labels assigned to different blocks;
- singletons, ordered pairs of distinct entries, and colored unordered triples of distinct entries;
- finite tagged sums and products;
- finite nesting through the record, block, triple, sum and product constructors, and explicitly bounded iteration;
- the colored-multiset primitive of Section 5 over the original labels, with its integer parameter and finite color-permutation specification.

A record, block, triple, product or sum entry can itself be an item of another constructor. For example, an unordered triple of three pair records compares the complete pair records for equality. Equality is structural, except that unordered finite sets, blocks, and multisets use the equality specified in their native descriptions. A singleton and an ordered pair are different native kinds; an ordered pair with equal entries is normalized to a singleton by the native map law.

The language is effective: the constructors enumerate their finite items over a finite alphabet, decide equality, evaluate every label map, compute support, and decode their own native items. In the implementation, Native.parse, Native.items, Native.act, Native.support, and the control constructors provide these operations. Binary sums provide arbitrary finite tags. Explicitly naming a finite set of colors is part of the source data.

For each fixed constructor expression there is a computable support bound \(B\). Atomic labels have bound 1; a \(k\)-position record multiplies the bound by \(k\); the triple constructor multiplies it by 3; products add bounds; sums take the maximum. The multiset primitive has bound \(k(k+1)/2\).

All admitted constructors have exact support:

\[
\operatorname{supp}(F(f)(a))=f(\operatorname{supp}(a)).
\tag{1}
\]

Inclusions act injectively. These facts follow by structural induction: every constructor uses all labels in the union of its entries, and its collision rules preserve that union of image labels. The primitive triple and multiset composition laws are proved below. Thus the claims are about this explicit language, not unrestricted computable functors.

### 1.2 What the reader may do

The reader may inspect native constructor tags, equality of labels, position names, block membership, and the inferred marks. It may select a complete item, inspect a specified native path in either recovered item, apply a specified label map, and decode the partner in native syntax. It transports a selected identity when that identity is part of the declared observation policy. A whole-item code alone does not identify a unique corresponding target address when repeated labels make several historical role maps yield the same native item.

A retained reading may additionally record a finite code. Its meaning and size are visible. A separately retained historical identifier is treated as additional data; it is not silently identified with a surviving native position.

“Reversible” means that the reader can exchange the two readings at the same label set and return to the original reading. It does not mean that a many-to-one label map can be inverted.

## 2. Exact finite synthesis and a structural descent test

### 2.1 The finite support compiler

For \(0\le n\le B\), enumerate

\[
A_n=\{a\in F([n]):\operatorname{supp}(a)=[n]\}.
\]

For every surjection \(q:[n]\twoheadrightarrow[m]\), compute the table \(A(q):A_n\to A_m\). Permutations are among these surjections. Do the same for the second native description, obtaining \(D_n,D(q)\). All enumeration, equality tests, and native-map evaluations are charged to compilation.

These tables determine the functor on every finite set:

\[
F(X)\cong
\coprod_{n=0}^{B}
\bigl(\operatorname{Inj}([n],X)\times A_n\bigr)/{\sim},
\quad
(u\sigma,a)\sim(u,A(\sigma)a).
\tag{2}
\]

The class of \((u,a)\) denotes the native item \(F(u)(a)\). Its support is the image of \(u\). To apply \(f\), factor \(fu=vq\) with \(q\) surjective and \(v\) injective, and return \([v,A(q)a]\). A different enumeration of the image changes \(v,q\) by inverse permutations; the equivalence in (2) gives the same native item. Composition follows from the composition of the native surjection tables.

This is a finite-support instance of the surjection-based functor presentation studied for semi-analytic functors; the argument above supplies what is needed here without relying on an external characterization [R4].

### Theorem 1 — complete isomorphism test

A natural bijection respecting the declared native distinctions exists exactly when there are bijections

\[
h_n:A_n\longrightarrow D_n
\]

respecting those distinctions and satisfying

\[
h_m A(q)=D(q)h_n
\quad\text{for every }q:[n]\twoheadrightarrow[m].
\tag{3}
\]

**Proof.** A natural isomorphism preserves exact support. An item supported on a subset is an image of the corresponding inclusion; naturality sends it to an item supported there. Applying the same reasoning to the inverse gives equality of supports. Restricting the isomorphism therefore gives the \(h_n\) and (3).

Conversely, set \(H_X[u,a]=[u,h_n(a)]\). Equation (3) for permutations makes this independent of the support enumeration. For arbitrary \(f\), use \(fu=vq\):

\[
H_YF(f)[u,a]
 =[v,h_mA(q)a]
 =[v,D(q)h_n(a)]
 =G(f)H_X[u,a].
\]

The inverses \(h_n^{-1}\) define the inverse reader. Native decoding uses (2) and the original constructor decoders. ∎

Enumerating candidate bijections and testing (3) is a complete baseline. The executable finite_alignment does this, including permutations, with optional preservation of declared constructor/color types and named record positions. FiniteReader validates a returned table against every surjection square and lifts it to forward and backward operations on actual native items. The type policy compares constructor trees and color tags, allowing the order of pair branches to change. The named-position policy used for the record control compares the native value at each given position.

An unsuccessful search is a finite refutation of all candidates; a failure need not always have a two-item witness. The controls below do have smaller witnesses. The baseline has no polynomial resource guarantee. In particular, a large finite-support bound does not make its compilation free.

This theorem is uniform in the size of \(X\) for each input expression. It is not an algorithm deciding an arbitrary assertion “every expression emitted by an arbitrary program has an isomorphism.” The growing family in Section 6 has a separate uniform structural proof.

### 2.2 Histories are computed, not supplied as a common intermediate

The constructor derives candidate initial comparisons from native shapes, their declared types, and their permutation actions. It then evaluates actual native identification laws from those comparisons. Thus a history is a computed seed comparison followed by native maps or construction steps. No table of allowed cross-pairs is an input.

For a fixed consistent choice of initial comparisons, let \(P(X)\) be these histories and let

\[
e_F:P(X)\to F(X),\qquad e_G:P(X)\to G(X)
\]

be their two native evaluations. When necessary, add identity histories for native items not generated from a larger shape. The finite compiler can identify histories by their finite reachable states; the structural method below avoids that enumeration.

### Theorem 2 — agreement, exact descent, and least retained state

Assume both evaluations are onto the claimed source and target families.

1. A function from source items to promised target items descends exactly when
   \[
   \ker e_F\subseteq\ker e_G.
   \]
2. A reversible correspondence descends exactly when
   \[
   \ker e_F=\ker e_G.
   \tag{4}
   \]
3. The least refinement retaining both current native evaluations is
   \[
   P/(\ker e_F\cap\ker e_G)\cong
   \operatorname{im}(e_F,e_G).
   \tag{5}
   \]
4. Over a fixed current source item \(a\), if exactly \(M_a\) distinct promised target items are reachable, exact recovery without rereading discarded history requires \(M_a\) metadata values and is attained by one code for each such target.

**Proof.** A reading is well defined on a source equality class precisely when its target value is constant on that class. It is injective precisely when the converse implication holds. Two histories have the same pair of evaluations precisely when they lie in the intersection in (5). If an encoder gave the same retained value to histories with the same source and different required targets, the decoder would have to return two different targets from identical available data. Conversely, the target class itself is a sufficient code. ∎

Because native evaluations commute with the admitted operations, the descended reader in (4) does too. If (4) fails, the diagram shows the two histories with equal evaluation on one side and unequal evaluation on the other. If the designer accepts a visible choice, it selects a reachable class rather than pretending the choice was intrinsic.

A choice can restrict unresolved initial comparisons before a promise is made. Once two different partners have already been promised for two histories reaching the same visible source, choosing one partner cannot honor both promises. The attainable repairs are to distinguish the histories by retained state or to weaken the observation policy so their answers agree.

The common quotient formed by the join of the two kernel equivalences, closed under admitted operations, gives a weaker statement: both readings agree after that quotient. It does not generally prove equal original cardinalities.

### 2.3 Future observations and the actual operation exposing a loss

For a stated selection policy, include the current visible source, promised native target, transported marker if any, and finite query state. On the resulting finite reachable state set, define

\[
c\equiv_{\mathrm{future}}c'
\quad\Longleftrightarrow\quad
o(wc)=o(wc')\text{ for every legal future operation/query word }w.
\tag{6}
\]

The empty word is included. Operation availability must depend on the public frame; otherwise availability is itself an observation.

Start with equality of the current public frame and observation. Split a class whenever an allowed next operation reaches different classes. Repeat to a fixed point. Each split increases the number of classes, so this terminates. Record the splitting operation and the earlier distinguishing suffix. This gives an executable future word exposing every distinction that must be retained.

The quotient in (6) is the exact minimum deterministic state. Equal classes have equal observations and successor classes by prepending an operation to every future word. Conversely, equal retained encoder states under the same public inputs must produce the same future answers. Thus the minimal quotient map factors through every sufficient encoder. If there are \(m_a\) classes above visible frame \(a\), the fixed-width minimum is \(\lceil\log_2m_a\rceil\).

This is behavioral minimization, not a new state-count improvement over finite automata [R5]. Its executable version is observation_partition. The advance supplied here is a structural computation and decoder for a growing family, avoiding the explicit history product.

For native role sets \(R_v\) with derived transport maps \(t_e:R_v\to R_w\), the same test can run on roles rather than complete histories. Derive those maps by evaluating native constructors on tagged formal inputs; do not assume a cross-source role alignment. With native observations \(o_v\), the reusable role marks are the coarsest partitions \(\Pi_v\) satisfying

\[
\Pi_v\preceq\ker o_v,\qquad
\Pi_v\preceq t_e^{-1}(\Pi_w).
\tag{7}
\]

Here \(\Pi\preceq\Lambda\) means every \(\Pi\)-class is a subset of a \(\Lambda\)-class. Equality of the resulting mark maps after every generator proves agreement after every composite. If \(\mu_v\) is the quotient map, two derived alignments \(\phi,\psi\) agree for every permitted selectable role and continuation exactly when \(\mu_v\phi=\mu_v\psi\) on those roles. A split gives an actual exposing operation. If transport depends on the complete native state, that state must be included in \(v\); dropping it would make this test unsound.

For reachable alternatives forming a group \(\Gamma\le\operatorname{Sym}(R_v)\), and all roles selectable, the number of different marked readings is

\[
\left[\Gamma:\Gamma\cap
        \prod_{A\in\Pi_v}\operatorname{Sym}(A)\right].
\tag{8}
\]

Indeed \(\mu_vg=\mu_vh\) exactly when \(hg^{-1}\) preserves every partition class setwise. For a single selected role use its distinct observed images instead. Formula (8) must not be applied to group elements that are not reachable histories.

## 3. Named trials and kernel blocks

Let \(P=\{1,\ldots,k\}\) be the named trial positions. The two native families are

\[
F_k(X)=X^P,\qquad
G_k(X)=\coprod_{\pi\in\operatorname{Part}(P)}
                    \operatorname{Inj}(\pi,X).
\]

A block of \(\pi\) is an actual subset of \(P\). A block label is a label of \(X\); distinct blocks have distinct labels.

Define

\[
H_X(a)=(\ker a,\lambda_a),\qquad
\lambda_a(B)=a(i)\quad(i\in B).
\tag{9}
\]

The value is independent of \(i\), and distinct blocks have distinct values. Conversely,

\[
H_X^{-1}(\pi,\lambda)(i)=\lambda(B_i),
\]

where \(B_i\) is the unique block with \(i\in B_i\). These formulas are inverse.

For every label map \(f\),

\[
i\sim_{\ker(fa)}j
\quad\Longleftrightarrow\quad f(a(i))=f(a(j)).
\tag{10}
\]

Thus the new kernel unites exactly the old blocks whose labels have the same image. This is precisely the second native map law, proving
\(H_YF(f)=G(f)H_X\) for all \(k,X,Y,f\).

### Figure rule and a fresh selection

Draw one endpoint for each named trial. Join it to the hub bearing its outcome label. The endpoints remain named when hubs unite. Selecting trial \(i\) follows its incident edge to the label hub; the inverse reads that same label into position \(i\).

For example, take the record

\[
(a,b,a,c,b,c).
\]

Its blocks are \(a:\{1,3\}\), \(b:\{2,5\}\), \(c:\{4,6\}\). Select trial 5 now. Under the fresh map \(a,b\mapsto u,\ c\mapsto v\), the first two blocks unite into \(u:\{1,2,3,5\}\); trial 5 remains a distinct named endpoint incident to \(u\). Any newly selected trial has the same guarantee.

The figure proves

\[
|X|^k=\sum_{j=0}^k S(k,j)(|X|)_j.
\tag{11}
\]

Choose the \(j\) nonempty blocks and an injective assignment of labels to them. The conventions \(0^0=1\), \(S(0,0)=1\), and \((n)_0=1\) handle empty positions and empty label sets.

### Removing trial identities

The records \((u,u,v)\) and \((u,v,u)\) have the same histogram but disagree at trial 2. Removing the position subsets from the blocks identifies those records. The fibre over multiplicities \(m_x\) has

\[
\frac{k!}{\prod_xm_x!}
\]

members: choose the subsets of named positions assigned to each label, successively. The ordinary multinomial expansion is

\[
\left(\sum_{x\in X}z_x\right)^k
=
\sum_{\sum_xm_x=k}
\frac{k!}{\prod_xm_x!}\prod_xz_x^{m_x}.
\tag{12}
\]

It proves weighted counting equality. A monomial and its coefficient do not specify which original trial had which label. A diagram promising trial recovery must retain the position subsets or an equivalent code for the histogram fibre.

### Comparison with arbitrary rank pairing

For \(k=2\), order the labels \(0<1\). List records as \(00,01,10,11\), and list block items by their decoded records as \(00,11,01,10\), putting one-block partitions first. Equal-rank pairing sends \(00\) to the blocks of \(00\), but \(11\) to the blocks of \(10\).

For the label transposition \(s(0)=1,s(1)=0\),

\[
H^{\mathrm{rank}}(s(00))=H^{\mathrm{kernel}}(10)
\ne G(s)H^{\mathrm{rank}}(00)
=H^{\mathrm{kernel}}(11).
\]

Thus sizewise ranking can fail even a renaming. Ranking is valid as an implementation technique only when the resulting native map has the required naturality; equality of ranks alone does not establish it.

With interned label handles, the incidence figure and the complete inverse take \(O(k)\) expected dictionary work and space. An indexed trial lookup takes \(O(1)\). A complete arbitrary merger takes \(O(k)\) work, including inspecting every trial if the whole new record is required. With only equality tests and no dictionary interface, direct grouping uses \(O(k^2)\) equality tests. No free ordering of labels is assumed.

## 4. The two-color triple control

Write \(S(x)\) for a singleton, \(P(x,y)\) for an ordered pair with \(x\ne y\), and \(C_c\{x,y,z\}\) for a colored unordered triple.

Both descriptions have cardinality

\[
n+n(n-1)+2\binom n3
\]

on an \(n\)-label set. Their permutation and injection actions are identical. For a triple, an image of size three retains its color and unordered triple; an image of size one becomes a singleton. An image of size two has one repeated image and one single image.

In \(T_+\), both colors emit \(P(\mathrm{repeated},\mathrm{single})\). In \(T_m\), red does that and blue emits the reverse.

These laws compose. If the first map is injective on the triple, the original multiplicity test is unchanged. If its image has size two, a further map either preserves the two labels and transports the emitted order, or makes a singleton. If its image has size one, every later image is a singleton. These cases agree with direct evaluation. Pairs and singletons compose directly.

### A single-map impossibility proof

Take \(X=\{a,b,c\}\), \(Y=\{u,v\}\), and

\[
f(a)=f(b)=u,\qquad f(c)=v.
\tag{13}
\]

A color-preserving equivariant bijection fixes each colored triple on \(X\): each preserved color has just one such triple. Under \(T_+(f)\), both colored triples become the same \(P(u,v)\). Under \(T_m(f)\), their required partners are respectively \(P(u,v)\) and \(P(v,u)\).

Naturality would require

\[
H_Y(P(u,v))=P(u,v)
\quad\text{and}\quad
H_Y(P(u,v))=P(v,u).
\tag{14}
\]

Since \(u\ne v\), no such reader exists.

Independent per-frame matching, or a test of every permutation at any fixed size, gets the exact same native descriptions and succeeds: the constructor identity is equivariant. Even all those permutation tests at every size miss (13). The surjection table adds the missing constraint.

### A genuine change of law

Change the target red rule so that **both** colors reverse. Call the new functor \(T_-\). There is then a natural involution

\[
J(S(x))=S(x),\qquad
J(P(x,y))=P(y,x),\qquad
J(C_cA)=C_cA.
\tag{15}
\]

For triples with two images, reversal changes the source's repeated-first pair to exactly the target's single-first pair. Three-image and one-image cases are fixed. A pair either keeps distinct images, when reversal commutes with relabelling, or becomes a singleton. Thus (15) is natural under every map.

This is a change in the identification law, not a new display of the same law.

### Keeping only an uncolored pair

For runs starting at triples, the source pair \(P(u,v)\) has promised target fibre
\(\{P(u,v),P(v,u)\}\). An unannotated reader must display this fibre or a quotient, unless an orientation choice was retained.

The common quotient forgets the order of a pair while preserving singleton and colored-triple kinds. Both native descriptions map naturally to

\[
Q(X)=X+\binom X2+\{\mathrm{red},\mathrm{blue}\}\times\binom X3.
\]

The relation “have the same \(Q\)-value” is closed under every label map. It proves equality of that unordered reading. It does not claim the image of an entire old fibre is the entire new fibre: a red triple has one partner before (13), while its later uncolored pair has two possible partners in the relation.

Exactly one orientation bit, equivalent here to the erased color, recovers the promised ordered partner. When \(u,v\) later merge, both targets become the same singleton; for whole-native-item recovery that bit becomes unnecessary. A natural reversible retained reader keeps the bit on both sides and reverses blue pairs. The label map remains irreversible.

In this particular quotient, both sides have fibre size two over a two-label support and size one elsewhere, so the quotient also explains their equal counts. A common quotient without equal fibre sizes would not establish that conclusion.

## 5. The growing multiset obstruction

Fix \(k\ge3\), \(d=k(k+1)/2\), a nonempty finite color set \(C\), and permutations \(\pi_c\in S_k\). Define \(P_g(t)_i=t_{g^{-1}(i)}\), so an old role \(i\) moves to role \(g(i)\).

Executable palette arrays use zero-based output-to-input coordinates: their entry \(p[i]\) is the old coordinate placed at new coordinate \(i\). Thus an array naming the mathematical permutation \(\pi_c\) stores \(p=\pi_c^{-1}\). This convention matters for cycles; it does not change any state count.

Above support size \(k\), retain the colored multiset of total weight \(d\). At support size \(k\), emit the tuple in increasing multiplicity order if the multiplicities are exactly \(1,\ldots,k\); otherwise emit the unordered support. Below \(k\), retain only the support. Once emitted, a tuple is transported under injections and loses its order under every collision. The target applies \(P_{\pi_c}\) at the tuple-emission step.

These laws compose. Above \(k\), aggregation retains every multiplicity. At exactly \(k\), a later injective map preserves the classification and transports the result; a later collision takes both direct and staged evaluation below \(k\), where only image support remains. Below \(k\), image of support composes. This covers all factorizations.

### Theorem 3 — exact obstruction

A type-preserving natural bijection exists exactly when all \(\pi_c\) are the same permutation.

**Proof.** Let

\[
D=\{b_{i,j}:1\le i\le k,\ 1\le j\le i\}.
\]

For each color \(c\), use the multiset with all \(d\) labels once. It is fixed by every permutation of \(D\). Any full-support multiset of that color and total weight \(d\) must have every multiplicity one, so a support- and color-preserving natural bijection fixes it.

Map \(b_{i,j}\mapsto x_i\), with \(x_1,\ldots,x_k\) distinct. Every source color emits the same tuple \(t=(x_1,\ldots,x_k)\); the corresponding target emits \(P_{\pi_c}t\). Naturality requires \(H(t)=P_{\pi_c}t\) for every color. Distinct tuple entries make these conditions compatible exactly when the permutations coincide.

If they all equal \(\pi\), use identity on colored multisets and unordered supports, and \(P_\pi\) on tuples. Emission commutes by definition, injections transport the permutation, and a collision erases every order. This constructs the natural inverse as well. ∎

### Exact provenance, with the reachability condition

Conditioned on the current distinct tuple \(t\), the number of promised target items is

\[
M=|\{\pi_c:c\in C\}|.
\tag{16}
\]

Therefore the exact fixed-width requirement, with no access to the discarded color/history, is \(\lceil\log_2M\rceil\). Storing the induced permutation attains it.

If the colors realize every element of a subgroup \(G\le S_k\), this becomes \(\lceil\log_2|G|\rceil\). In particular \(G=S_k\) gives \(\lceil\log_2k!\rceil\).

The transposition \((1\,2)\) and the cycle \((1\,2\,\cdots\,k)\) generate \(S_k\): conjugation gives adjacent transpositions, and successive adjacent swaps place any permutation in order. But **two one-step colors carrying these two generators have only two outputs**. To attain the factorial bound, colors must realize the whole group, or actual native histories must compose the generators. Taking group closure without that reachability premise overstates the information requirement.

For one fixed source role \(i\), the number of possible corresponding target roles is \(|G\cdot i|\). For a named set \(J\) of simultaneously selected roles it is \(|G|/|G_{(J)}|\), where \(G_{(J)}\) fixes them pointwise. For an unordered selection of roles, use the setwise stabilizer. These counts express the correlation between the selections; independently storing an arbitrary target position for every source role can waste information.

After a further collision, the native target is only an unordered support and every permutation has the same image. Thus zero permutation bits suffice for the current whole native item. A policy asking for the label formerly at a fixed target position can still require the surviving image of that selected label. A policy retaining original target-role identities is stronger again. Section 2.3 gives the exact criterion for each.

## 6. An independent composite with interacting roles

Independently compose the original triple descriptions:

\[
F_h=T_+^{\circ h},\qquad G_h=T_m^{\circ h},\qquad h\ge1.
\tag{17}
\]

The input is the two native constructor programs and the integer \(h\), not a list of role correspondences. The support bound is \(3^h\). For each height, every item over a nonempty label set maps under a constant map to the same height-\(h\) chain of singletons. Hence the item-and-map diagram is connected. Native singleton embeddings between successive heights connect the growing presentation as well.

On the subfamily using only singleton and pair constructors, let

\[
B(X)=\{S(x):x\in X\}+
      \{P(x,y):x,y\in X,\ x\ne y\}.
\]

There is a natural bijection \(B(X)\cong X^2\): send \(S(x)\) to \((x,x)\), and \(P(x,y)\) to \((x,y)\). Its inverse normalizes equal entries to a singleton. Iterating gives

\[
B^{\circ h}(X)\cong X^{2^h}.
\tag{18}
\]

The coordinates are binary paths of length \(h\). A singleton expands its sole child twice. Those expanded coordinates are copies in (18), not two distinct stored native children. This distinction prevents the expansion from inventing an erased trial identity.

For every label map \(f\), expansion sends the native action to pointwise application of \(f\). Proof is induction on height: whether the images of two children become equal or remain unequal, normalization followed by expansion gives the same two image entries. Thus this subfamily is closed under **all** further identifications.

### 6.1 Inferring the reassignment rule

The producer applies the two base native laws to fresh tokens \(0,1,2\) and the merger \(0,1\mapsto u,\ 2\mapsto v\). Comparing actual native pair fields infers identity for red and a transposition for blue. Native composition places an independent inferred switch at each binary node.

The resulting group of reachable role reassignments is

\[
W_0=1,\qquad W_{h+1}=(W_h\times W_h)\rtimes C_2.
\tag{19}
\]

The last factor exchanges the two branches. Induction gives
\(|W_h|=2^{2^h-1}\).

Reachability is proved, not inferred merely from group generation. For each binary node, construct a native triple from two disjoint copies of the chosen left seed and one copy of the chosen right seed. Give the two left copies identical color histories. One label map identifies corresponding labels in these left copies. They therefore have equal source images and equal target images. The remaining child gives the right image. The outer color chooses whether the target emits these images in source order or reversed. Repeat recursively. Every assignment of the \(2^h-1\) switches is realized by a native \(3^h\)-label seed and a single map.

The initial comparison used in this construction pairs the same native decorated tree, preserving constructor incidence and color. It is derived by matching the two native shape schemas, not supplied as a role-pair table. If several seed matches satisfy the source constraints, the device keeps them as alternatives or makes the accepted seed comparison visible before retaining a run. The higher-height compression theorem is conditional on that accepted comparison; equivariance alone is not claimed to force every generic nested seed to match itself.

At height two, the eight seeds used below **are** forced. An exact-support target with nine labels is an outer triple of three inner triples with disjoint three-label supports. The source stabilizer has every transposition within each original three-label support. Such a transposition cannot exchange two disjoint three-element target blocks, because exchanging them would move at least six labels. Hence each target block is invariant under those transpositions and must equal one original block. The two repeated-child blocks also admit their exchange; preserving the inner color types forces their colors to remain the original common color, and fixes the third. The outer color is preserved. Thus these seeds have no unresolved initial alignment.

A global natural isomorphism preserving the native constructor/color type tree cannot exist for any \(h\): restrict it to the outer singleton chain \(S^{h-1}(T(X))\). Type preservation maps that subfamily to itself and would give the impossible base isomorphism of Section 4.

### 6.2 Four surviving roles and noncommuting reassignments

At height two take

\[
v=P(P(a,b),P(c,d))
\]

with four distinct labels. Write the three switches as \((s,l,r)\): reverse the first inner pair if \(l=1\), reverse the second if \(r=1\), then exchange the two inner pairs if \(s=1\).

Let \(L\) reverse the current first inner pair and \(S\) exchange the two inner pairs. Then

\[
S\,L(v)=P(P(c,d),P(b,a)),
\qquad
L\,S(v)=P(P(d,c),P(a,b)).
\tag{20}
\]

These actual native items differ. In group notation \(SLS=R\), so \(SL\ne LS\). This is a four-role interaction, not a list of independent two-color conflicts.

The reassignments in (20) compare different native construction histories. They are not two factorizations of the same label map acting on the same initial item. Such factorizations must agree by functoriality; assigning event-order-dependent swaps to them would be an invalid native law.

### 6.3 A fresh merger derives two new marks

Put
\[
A_0=P(a,b),\quad A_1=P(b,a),\quad
D_0=P(c,d),\quad D_1=P(d,c).
\]
The promised target is \(P(A_l,D_r)\) if \(s=0\), and \(P(D_r,A_l)\) if \(s=1\). There are eight distinct targets.

Apply the fresh map

\[
a,c\mapsto x,\qquad b,d\mapsto y,\qquad x\ne y.
\tag{21}
\]

Write \(U_0=P(x,y)\), \(U_1=P(y,x)\). Define

\[
\delta=l\oplus r,\qquad
q=l\oplus(s\land\delta).
\tag{22}
\]

After the outer switch, the first inner orientation is \(l\) if \(s=0\), and \(r\) if \(s=1\); this is \(q\). The second is \(q\oplus\delta\). Native normalization therefore gives:

| Derived mark | Actual native target after (21) |
|---|---|
| \(\delta=0,\ q=0\) | \(S(U_0)\) |
| \(\delta=0,\ q=1\) | \(S(U_1)\) |
| \(\delta=1,\ q=0\) | \(P(U_0,U_1)\) |
| \(\delta=1,\ q=1\) | \(P(U_1,U_0)\) |

All four values are reachable, and each has two of the eight histories. Two bits are therefore necessary and sufficient. The old outer bit cannot simply be deleted while leaving the child codes attached to their old branches: when it moves unequal child readings, its effect must be absorbed into \(q\).

A different merger, \(a,b\mapsto x\) with \(c,d\) distinct, erases \(l\), while \(s,r\) still give four native targets. Three labels survive. A constant map erases every switch distinction for whole-native-item recovery.

### 6.4 A weaker policy whose loss is exposed later

Suppose the promised observation is only “is the outer native constructor a singleton or an ordered pair?” Initially all eight targets report ordered pair. Remembering only that present observation is insufficient: (21) reports singleton exactly when \(\delta=0\).

Exactly the one bit \(\delta\) suffices for this policy under every future map. To prove it, let the images of the four labels be \(A,B,C,D\). The two inner native readings are the normalized pairs with orientations \(l,r\). Equality of those readings is independent of the outer switch. Reversing both inner orientations preserves equality because reversal is a bijection and fixes singletons. Hence equality depends on \(l,r\) only through \(l\oplus r\). Map (21) distinguishes its two values, proving necessity.

After only \(a,b\) merge, the first inner reading is a singleton. A further map makes the other inner reading either an ordered pair, which cannot equal a singleton, or a singleton whose equality is decided by its label. Neither case depends on any old orientation. Thus this future-readout policy now requires zero bits, although whole-target recovery still requires two.

The general finite future-observation construction returns the same answer. On this input it has 75 reachable source/target states, six elementary merger commands, 22 stable classes across all visible source frames, and two classes above the initial frame. Its recorded witness consists of the two elementary identifications forming (21). These are executable native label maps, not hypothetical queries.

## 7. The reusable tree marks and their proof

### 7.1 Complete invariant for the inferred orbit

For an expanded binary tree, define

\[
\tau(x)=\operatorname{Leaf}(x),\qquad
\tau((u,v))=\operatorname{Node}\{\tau(u),\tau(v)\}.
\tag{23}
\]

The braces in (23) denote an unordered multiset of exactly two child types, so two equal children are recorded twice. Intern equal leaf labels and equal unordered child-type pairs. When a type is used at several addresses, those addresses reference the same type-codebook record. Their selected output ranks are independent unless an additional native equality constraint says otherwise.

No label ordering is used. The implementation assigns a type ID on its first encounter in a traversal of the native ordered coordinates. Comparing these internal IDs chooses a local chart for two unequal child types. Under an injective relabelling the equality pattern and traversal are unchanged, so the same chart structure is obtained. Under a different harmless serialization the integer codes may change; the decoded native readings and their equality classes do not.

### Theorem 4 — orbit types

For equal-height expanded trees \(a,b\),

\[
\tau(a)=\tau(b)
\quad\Longleftrightarrow\quad
b=g\cdot a\text{ for some }g\in W_h.
\tag{24}
\]

**Proof.** At height zero this is label equality. At the next height an element of (19) either preserves the two branches or exchanges them, and acts independently in the resulting branches. The induction hypothesis says that these are precisely the two ways for the ordered child types to agree up to reversal. That is equality of their unordered pair. This proves both directions. ∎

The inferred relation on the pair subfamily is therefore

\[
R_h(X)=\{(a,b):\tau(a)=\tau(b)\}.
\tag{25}
\]

It is a complete, implicitly described fibre relation. A first unequal expanded leaf query witnesses inequality of two proposed native partners. Such a query follows native pair branches and the sole child at a singleton; it does not assert that copied expansion coordinates are distinct surviving trials.

### 7.2 Exact counts, local agreement, and decoding

Define

\[
C(\operatorname{Leaf}(x))=1,\qquad
C(\operatorname{Node}\{\alpha,\beta\})=
\begin{cases}
2C(\alpha)C(\beta),&\alpha\ne\beta,\\
C(\alpha)^2,&\alpha=\beta.
\end{cases}
\tag{26}
\]

### Theorem 5 — minimum marks without enumerating mappings

The number of different native partners in the fibre over \(a\) is \(C(\tau(a))\). There are inverse rank and unrank procedures between that fibre and the integers \(0,\ldots,C(\tau(a))-1\), computed recursively from the type records.

**Proof.** For unequal child types, Theorem 4 says their output sets are disjoint. A native root reading uniquely specifies which type is first and one reading of each child type. This gives \(2C(\alpha)C(\beta)\) possibilities. For the local chart \((\alpha,\beta)\), use

\[
j=sC(\alpha)C(\beta)+r_\alpha C(\beta)+r_\beta,
\quad s\in\{0,1\}.
\tag{27}
\]

The child ranks in (27) are attached to their types, regardless of which child is displayed first. Division and remainder recover \(s,r_\alpha,r_\beta\), and place the decoded children accordingly.

For equal child types, their output sets are the same set. Every ordered pair of their readings is possible, including equal readings, which normalize to a singleton. The map “ordered pair, including equality, to normalized singleton/pair” is bijective by (18). Thus there are \(C(\alpha)^2\) possibilities, with code

\[
j=r_{\mathrm{first}}C(\alpha)+r_{\mathrm{second}}.
\tag{28}
\]

Again division and remainder are inverse. Induction proves the count and both decoding procedures. ∎

This supplies the structural agreement test. At a common source frame, two histories prescribe the same native partner exactly when their resulting ranks agree. After a merger, compute the new types and ranks; equality there is the exact condition for forgetting their old difference.

Equations (27) and (28) also decide when information can be reused. Equal child types use one codebook. A root switch contributes an independent choice exactly when the types differ. When they become equal, its effect is incorporated into the ordered child ranks. Section 6.3 is the smallest noncommuting example: the new readings are coded by the ordered orientations \((q,q\oplus\delta)\).

By Theorem 2 and reachability, \(\lceil\log_2C(\tau(a))\rceil\) is the sharp fixed-width metadata cost. With \(N\) distinct leaves, \(C=2^{N-1}\), giving \(N-1\) bits. With all labels identified, \(C=1\), giving zero bits for the current native item.

The count is conditional on the current source frame and native schemas being available. Actual labels, the current item, and the type-codebook data are not free metadata. A rank alone, without those data, cannot recover label values.

### 7.3 Reversibility and every further map

A retained reading is a pair in (25). In a common chart it can be written \((\tau,i,j)\), where \(i\) codes the first native reading and \(j\) the second. Swapping the readings exchanges \(i,j\), so this is reversible.

The implementation reconstructs charts from the currently displayed side. On exchange it decodes the partner \(b\), constructs the chart based on \(b\), and stores the rank of the original \(a\) in that new chart. Repeating exchange recovers \(a\). It does not assume independently constructed charts assign the same integers.

For any label map \(f\), decode the promised \(b\), apply \(f\) to the source and target, construct the new chart from \(f(a)\), and rank \(f(b)\). This always succeeds: if \(b=g\cdot a\), then

\[
f^{2^h}(b)=g\cdot f^{2^h}(a),
\tag{29}
\]

because a coordinate permutation commutes with pointwise application of a function. Theorem 4 gives equality of the new types. Equation (18) proves these values are exactly the native images.

Identity maps preserve the pair; successive maps agree with their composite by pointwise composition. Exchanging sides commutes with this action. Consequently the retained reader is a natural reversible reader on the augmented relation, for every size and every map. It does not assert the impossible unannotated isomorphism of \(F_h,G_h\).

The invariant of this revised reader is the historically promised native partner. The two current constructor trees can differ: after (21), the public source can be \(S(P(x,y))\), while the promised target is \(P(P(x,y),P(y,x))\). A policy requiring equality of those current constructor types is therefore a stronger, unattainable requirement on that history. Constructor-type preservation constrains the initial comparison and the rejected unannotated isomorphism; the revised conclusion is explicitly the retained partner relation.

If two complete native partners become equal, no further native label map can distinguish them. Equal inputs to a function have equal outputs. Thus forgetting a full-item distinction after it disappears is permanently sound.

### 7.4 Stronger historical selections

If the policy preserves an original trial identity after the native syntax erased the distinction, that identity must be an explicit retained marker. The whole-item rank deliberately identifies histories that have the same current native target, and therefore need not suffice for this stronger policy.

For example, after total label collapse, the native partner is unique. Nevertheless \(W_h\) is transitive on the \(N=2^h\) original binary addresses. If the promised question is “to which original target address was this fixed original leaf sent?”, \(h\) bits can still be necessary and sufficient. If any original leaf may be queried later, the faithful \(W_h\) action can still require \(N-1\) bits. Those original addresses are additional history data, not distinct native children of the final singleton chain.

This is the same issue exposed by deleting trial names from the histogram control. The observation policy in (6), rather than a generic rule to forget all old bits, determines the correct answer.

## 8. Native changes, re-encoding, and the baselines

### 8.1 Change to the identification law

The supplied law-edit input changes the target from mixed to both-reverse. The finite baseline changes from zero natural isomorphisms to the unique base isomorphism (15). Composition gives a natural isomorphism at every height:

\[
J^{h+1}_X
=T_-\!\left(J^h_X\right)\circ J_{T_+^h(X)}.
\tag{30}
\]

Each factor is a natural isomorphism, so their composite is one. This is implemented by nested_reverse_iso. No historical switch bits are required by the unannotated reader after this genuine change of law.

### 8.2 Harmless re-encoding

The re-encoding test changes the native syntax: a pair is stored by separately named first and second fields, a triple by a color and an unordered set, and a singleton by its named field. Encode and decode are inverse. Define the re-encoded action by encode after the original action after decode.

For every item and map this satisfies
\[
\operatorname{decode}\,\widetilde F(f)\,\operatorname{encode}=F(f).
\]
Conjugating any reader by the encoders preserves its naturality, and conjugating a failure witness preserves its contradiction. The induced subtree equality classes and minimum state counts are unchanged. Codebook IDs may change when a serialization changes traversal order; that is a change of code, not of the native pairing or promised selection.

### 8.3 Comparison on the same inputs

| Method | What it establishes on this task | Relation to the delivered construction |
|---|---|---|
| Equal cardinalities or multinomial coefficients | Equal totals or histogram weights | Does not recover a named trial or test naturality |
| Arbitrary rank pairing | A bijection at one label set | May fail a permutation; Section 3 gives actual items |
| Independent per-frame matching | A bijection in every separately examined frame | Does not couple frames by the native collision maps |
| Orbit/stabilizer matching at one size | Permutation-equivariant pairings | Passes the mixed triple input; misses its merger contradiction |
| All finite-support bijections plus naturality squares | Complete decision for the compiled native class | Implemented as the exact finite baseline; all translation/search costs are charged |
| Full labelled history graph or finite-state product | Retains sufficient provenance | Its behavioral quotient gives the same policy minimum; no smaller state count is claimed here |
| Remember the induced permutation | Exact for the permutation controls | Can retain distinctions already erased in native outputs; group closure is valid only for reachable alternatives |
| Tree-aware stabilizer computation | Computes \([W_h:\operatorname{Stab}(a)]\) | Gives the same count as (26) when supplied or deriving the same decomposition |
| Inferred recursive type marks | Derives local agreement, codebook reuse, absorption of switches, native rank/unrank, and arbitrary-merger update | Uses the native compositional structure without listing every entire mapping |

The structural resource improvement is relative to explicit enumeration: \(O(N)\) type records replace \(2^{N-1}\) potential full-target states before collisions. It is not a claim to outperform a stabilizer algorithm already using the same tree decomposition, nor a claim of a new information-theoretic lower bound beyond exact behavioral equivalence. The useful addition is the inferred local figure rule, its native decoding, its precise handling of dependent switches after coalescence, and a proof of its compilation and reading costs.

The earlier word-display problem [R1] starts with an admissible-pair relation on ordered positions. This task does not. The finite alignment discussion [R2] addresses permutation constraints once finite mark sets and admissibility are specified. Here the native map laws generate the cross-frame constraints. The common-command engine [R3] starts with specified command alphabets and transition tables; the present producer derives the local reassignment effects from native constructor laws, and uses the recursive composition to avoid enumerating complete alignments.

## 9. Costs and what the figures prove

Let \(N=2^h\) be the number of expanded binary coordinates. This is an explicit charged expansion size. A deeply repeated native singleton can have a much shorter serialization; this report does not charge its \(N\)-coordinate expansion as constant work.

| Operation | Charged work |
|---|---|
| Compile a general finite-support expression | Native enumeration, equality, every required map table, and candidate search; no polynomial bound |
| Derive the base binary rule | Two actual native colored-triple evaluations in each description |
| Inspect an explicit generic seed | \(O(3^h)\) labels/constructor nodes, plus native equality and map evaluation |
| Construct current type marks | \(O(N)\) node visits and dictionary operations; at most \(2N-1\) records |
| Render the complete current rule/tree figure | \(O(N)\) displayed nodes/edges plus text size |
| Locate a given expanded path | \(O(h)\) native path steps |
| Rank or unrank a whole partner | \(O(N)\) type/rank operations, plus integer arithmetic |
| Exchange displayed sides | Decode, rebuild the partner-based chart, and rerank; \(O(N)\) type/rank operations |
| Apply an arbitrary fresh merger | Read the affected current labels, evaluate \(f\), rebuild types, and rerank; \(O(N)\) type/rank operations plus those native costs |
| Recover the complete native singleton/pair term | \(O(N)\) constructor visits, with native structural-equality costs charged separately |

With constant-time interned label handles, hash dictionaries give expected constant time per dictionary operation. With an equality-only label interface, obtaining such handles can require quadratic comparisons; that cost is separate and unavoidable for this implementation. Label bytes must be read and stored.

Counts and ranks have at most \(N\) bits. With schoolbook multiplication and division, a safe total bound for the recursive chart/rank computations is \(O(N^2)\) bit operations: at depth \(j\) there are at most \(2^j\) arithmetic steps on \(O(N/2^j)\)-bit numbers, and their squared-size sum is \(O(N^2)\). All stored subtree counts together use at most \(O(N\log N)\) bits before any reuse. The supplied Python native normalizer additionally uses structural equality; a conservative bound for its comparison work is \(O(N\log N)\). It is not charged as constant-time equality of arbitrary large terms.

The independent checker uses its own signatures and, on small examples, enumerates every output. It intentionally has a different resource profile from the producer. The large certificate checks the local count recurrence and selected decoding rather than enumerating \(2^{255}\) outputs.

The figures expose equality classes, named positions, inferred switches, derived quotient marks, and the exact native item currently selected. They prove the displayed mathematical correspondence by the local equations and certificates. No claim about arbitrary human learning speed or comprehension is made.

## 10. Executable package and verification

The code uses Python's standard library. The HTML figure has no external dependencies.

~~~sh
python3 producer.py --input examples/native.json --out certificate.json --figures figures
python3 checker.py certificate.json --selftest
python3 test_engine.py
python3 controls.py --check --json control-evidence.json
python3 producer.py --input examples/law-edit.json --out law-edit-certificate.json
python3 checker.py law-edit-certificate.json
~~~

Open explorer.html for the interactive figure. It lets the reader alter the four source labels and the three inferred switches, identify labels, inspect the normalized native readings, and see the resulting metadata count. The static SVGs give printable figures.

### Files

| File | Purpose |
|---|---|
| engine.py | Effective native language; finite naturality baseline; inferred local switches; recursive type, rank, inverse, exchange and map transport; future-observation partition |
| producer.py | Native input ingestion, independent composite construction, fresh trace, finite comparisons, certificates |
| controls.py | Complete native actions and checks for all controls, the composed presentation, genuine law edit, and re-encoding |
| checker.py | Independent native-language evaluator and exhaustive finite-baseline checker, plus the structural certificate checker; imports none of the producer, engine, or controls |
| test_engine.py | Integration checks linking the producer's code to the independent checker and native map laws |
| verify.py and verification.json | One-command regeneration and the captured results of the executed checks |
| certificate.json | Generated native histories, inferred marks, exact counts, and selected partners |
| control-evidence.json | Executed control evidence |
| examples/native.json | Two native height-two descriptions, colors, and actual leaf labels; no cross-pair table |
| examples/law-edit.json | The genuine collision-law edit |
| examples/record.json | Independent native record and block descriptions |
| explorer.html and figures/ | Interactive and static figures |

### Verified evidence

The executable control suite reports:

- 158 record inverses and 4,824 record naturality checks;
- 41,028 base triple composition checks across the three native profiles;
- 9,726 all-reverse naturality checks, 6,051 permutation-action comparisons, and 9,726 re-encoding checks;
- all 203 partitions of six initial labels for the \(k=3\) multiset control, with 29,652 staged partition-composition checks;
- 2,832 composite composition checks, 2,840 composed all-reverse naturality checks, and 48 root-symmetry generator checks.

The independent certificate checker reconstructs the native law evaluations, verifies the source and target of the fresh seed merger, checks local-switch inference, checks the finite base candidates, and verifies all later merger images. It confirms zero mixed base isomorphisms, one both-reverse base isomorphism, and one named-position-preserving record/block isomorphism.

For a general finite-support-baseline report, it independently evaluates the stated native language, enumerates the full-support shape data and candidate bijections, and verifies the complete solution set against every surjection. This includes negative certificates and candidate exhaustion, at the same potentially large finite cost as the baseline itself. The standalone record input is therefore checked as well as the structural iteration input.

The structural integration tests cover all 15 equality patterns on four labels and all eight initial partners: 120 retained-rank transports, 120 composite-map checks, and 120 cases each of exchange involution and exchange/map compatibility. A separate eight-role test covers 29 selected equality patterns and all 128 partners: 3,712 cases of each check. Five altered native reports, four altered chart certificates, and an altered native provenance record are rejected by the negative tests. The HTML code additionally passes 648 exact recurrence/rank/query cases and 26 controller assertions using a mock DOM; browser layout execution is not claimed by those tests.

The new default trace starts with nine distinct labels, reaches four source labels, and uses switches \((s,l,r)=(1,0,1)\). Its actual target expansion is
\[
(d,c,a,b).
\]
After the diagonal merger (21), it becomes
\[
(y,x,x,y),
\]
whose native value is \(P(P(y,x),P(x,y))\). The original fibre has eight partners; the new fibre has four. A subsequent constant map produces \(S(S(z))\), with a one-element fibre. The corresponding fixed-width costs are \(3\to2\to0\) bits. The certificate records the exact ranks in each newly constructed chart.

The scale certificate uses 256 distinct expanded leaves. It has 511 type records, exactly \(2^{255}\) possible native partners, and 255 necessary metadata bits. The producer enumerates no complete role mapping for that chart. The checker verifies the entire local recurrence and five selected rank inversions; the all-rank theorem is Theorem 5.

## 11. Resolution of the requested obligations

| Obligation | Resolution |
|---|---|
| Effective native language and charged translation | Sections 1–2; Native compiler |
| Reversible correspondence for every size and every map on the success class | Theorem 1, record reader (9), law-edit reader (15), and retained reader (29) |
| Native reason for failure | Single map (13), contradiction (14), and Theorem 3 |
| Least sufficient selection information or complete fibre | Theorems 2 and 5; future quotient (6); relations \(Q\) and \(R_h\) |
| Newly selected named trial under a fresh merger | Persistent named endpoints and equation (10) |
| Histogram, arbitrary rank and multinomial comparisons | Section 3 |
| Same input for per-frame/symmetry baselines | Sections 4 and 8.3; executable finite baseline |
| Growing factorial obstruction | Section 5, with the necessary reachability qualification |
| Growing connected family | Iterated native compositions (17), singleton embeddings, constant-map connectivity |
| At least three surviving roles and order-sensitive interactions | Four actual roles and noncommuting operations (20) |
| Derived reusable marks and exact sharing/forgetting | Equations (23), (26)–(28) |
| Actual further operation exposing a discarded distinction | Map (21), policy proof in Section 6.4, recorded elementary-map witness |
| Genuine law change, independent composite, harmless re-encoding | Sections 6 and 8 |
| Producer, checker, figures and fresh trace | Section 10 and the supplied files |
| Comparison against minimized complete provenance | Exact same information optimum; explicit structural resource comparison in Section 8.3 |

The all-size claims are established within the stated native language and the proved structural family. No appeal to an unrestricted-functor synthesis algorithm, a free common intermediate, an arbitrary label ordering, or an unproved human-learning property is needed.

## References and executable evidence

- **[R1]** A. Hart, *Q49-request-01: Derive a uniform pairing proof for two visual counts*, supplied comparison source, commit bed66fc. https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/bed66fc/archive/docs/research/archive/Q49-request-01.md
- **[R2]** A. Hart, *Which distinctions does a finite model determine?*, section “Aligning marks across two finite object kinds,” commit bed66fc. https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/bed66fc/archive/docs/research/addressed/finite-model-choices.md
- **[R3]** *Find a shared view of two command models*, engine documentation, commit bed66fc. https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/bed66fc/tools/engines/shared_command_views/README.md
- **[R4]** S. Szawiel and M. Zawadowski, *Monads of Regular Theories*, Applied Categorical Structures 23, 215–262 (2015), DOI 10.1007/s10485-013-9331-x. https://arxiv.org/abs/1207.0121
- **[R5]** J. J. M. M. Rutten, *Automata and Coinduction (An Exercise in Coalgebra)*, CWI report and CONCUR 1998. https://ir.cwi.nl/pub/2114
- **[E]** The executable files and generated certificates in this package. Run the commands in Section 10 to reproduce the reported finite results. The mathematics specific to this resolution is proved in Sections 2–7; no claim of literature novelty is made.

