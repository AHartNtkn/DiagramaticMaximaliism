# Q128-request-02 — Deriving graphical conventions from native operations

## Resolution

**Jointly derive a separating family of native predicates and the physical programs that preserve the native operations.** The predicates determine what each mark means. Their logical relationships determine useful arrangements. The derived programs determine what a reader can do to the marks. Only then choose among the resulting faithful depictions, or relate them to genuinely different native values through a specified relation.

This submission gives a complete construction for finite algebras with binary operations, using registered binary sites and one physical gate, NAND. The native input supplies no predicate list, physical truth function for a native operation, layout, finished renderer, or selection map. The construction derives these data and returns a family or a checked refusal. Its applicability criterion is necessary and sufficient for the declared uniform, site-local language. It is not a claim about every possible geometry.

The same program derives prefix bars for a chain, independent marks with overlap/union operations for a Boolean lattice, and cancellation marks for a group. Its complete group family gives three distinct reading-cost vectors: the requested questions determine whether one sufficient view or several incomparable alternatives should remain. A nondistributive lattice fails when both operations must be literal; deleting one operation from the promised uses restores a convention. These differences follow from native tables, with the physical device held fixed.

The deliverables include the actual figures, native-only input files, a compiler, an independent exhaustive checker, certificates, executable reader demonstrations, and mutation tests. The complete replay is:

```sh
python run_all.py
```

The mathematical checks use Python's standard library. Figure regeneration additionally uses Matplotlib. The existing [figure document](Q128-02-figures.html) is self-contained. Exact commands and file descriptions are in [README.md](README.md).

## 1. What is supplied, and what is discovered

### Native brief

Let \(A\) be a finite nonempty set of distinctly named native values. For each promised operation \(o\), supply its total table \(o:A\times A\to A\). Select which of the supplied operations must have literal physical implementations. Additional native questions may be supplied when choosing among the resulting views.

The compiler accepts exactly this schema:

```json
{
  "elements": ["zero", "one"],
  "operations": [
    {"name": "combine", "table": [0, 1, 1, 0]}
  ]
}
```

Tables use native element indices in row-major order. Neither the operation names nor the element names are mathematical dispatch keys. Extra input fields are rejected. `--use f` means “preserve the declared native operation named `f`”; it does not assign `f` a physical meaning. Omitting `--use` promises all supplied operations.

The native models used below are specified in [fixtures.py](fixtures.py). That file expands mathematical definitions into finite tables. For example, it assigns opaque identifiers to the eight subsets of a three-element set, then writes the transported union and intersection tables. The private subset identifiers do not reach the compiler. This finite-model expansion is the human-supplied translation. A presentation whose finite semantics have not been calculated requires that additional work; this implementation does not solve arbitrary presentations.

### Physical resources and design preferences

The physical language assumes:

1. A finite strip of distinguishable, registered sites, with a fixed left origin. Each site is either marked or blank. Site identity is observable; color carries no extra value.
2. Two input strips and scratch strips. One NAND action produces, at every site, a mark exactly when the two corresponding input sites are not both marked. The same action applies at every site. Earlier strips may be referenced more than once.
3. A finite straight-line program of those actions. Native operation arguments cannot influence the program's control flow. Cross-site wires and different truth functions at different sites are excluded.
4. An optional separate action that compares the occupied extents of two strips and returns the longer or shorter input strip. Equal extents select the first input. This action is tested only as a shortcut for an already derived local realization, against every native operand pair.
5. For layout choice, first minimize the number of sites within each induced physical signature; then, within each minimum predicate basis, minimize the sum of occupied extents over all native values, with equal weight per value. Retain all ties. The occupied extent of a blank strip is zero; otherwise it is one plus the rightmost marked site's index.

**Extent comparison is a post-search shortcut, outside the existence/completeness criterion.** The compiler does not search arbitrary programs mixing NAND and extent comparison. Its refusals concern the core uniform local language, even if the optional comparison device is physically available. This limitation has an executable counterexample in §2.4.

The painter always draws the same unit rectangles at registered sites. Adjacent marked rectangles have adjoining edges. It has no “chain,” “set,” “group,” “bar,” or “lattice” rendering branch. A prefix appears as a bar because its occupied sites are consecutive. A non-prefix appears as separated marks because some intervening sites are blank. The frames and tick positions remain observable even when the mask is empty.

These are substantive extra premises. They supply an alphabet, registration, alignment, NAND, a left origin, a footprint preference, and optionally extent comparison. Native mathematics alone does not specify those resources. What remains to be derived is the native meaning of every site, which physical program implements each native operation, whether the meaning is faithful, which arrangements minimize the stated objective, and which translations preserve a selected native value.

**Uniform locality is the main restriction.** Although NAND can express every binary Boolean function, an arbitrary finite native algebra need not embed into a power of a two-element algebra with the same truth function at every site. This distinction is essential to the refusals below.

## 2. The construction and its exact theorem

For clarity, assume \(|A|\ge2\). The executable also handles the singleton and empty-use cases.

### 2.1 Infer the physical action from a candidate meaning

Enumerate every nonconstant predicate \(p:A\to\{0,1\}\). For each promised native operation \(o\), ask whether

\[
p(o(a,b))=t_o(p(a),p(b))\qquad\text{for all }a,b\in A
\tag{1}
\]

holds for some binary Boolean function \(t_o\).

This does not require guessing a target operation. Group the native input pairs according to their two predicate bits. In each of the four groups, inspect the predicate bit of the native output. If one group has both output bits, reject \(p\) and retain the two conflicting native pairs as a counterexample. Otherwise those four output bits are the unique truth table of \(t_o\). Nonconstancy of \(p\) ensures that every Boolean input pair is realized.

**Factorization lemma.** Such a \(t_o\) exists exactly when \(p\circ o\) is constant on every fiber of \(p\times p\).

**Proof.** Equation (1) makes equal input-bit pairs have equal output bits. Conversely, constancy defines one output bit per input-bit pair, and therefore a Boolean function satisfying (1). Surjectivity of nonconstant \(p\) gives uniqueness. ∎

Do this for all promised operations. The resulting tuple \(\sigma=(t_o)_o\) is the predicate's **physical signature**. A rejected predicate is not silently reassigned a more convenient operation.

### 2.2 Derive a faithful set of marks

For each signature \(\sigma\), let \(H_\sigma\) be all predicates inducing that signature. Find the smallest subsets \(B\subseteq H_\sigma\) separating every distinct native pair:

\[
\forall a\ne b\;\exists p\in B:\;p(a)\ne p(b).
\tag{2}
\]

This is an exact finite pair-cover problem. The compiler returns every minimum solution. Given a site order \(p_0,\ldots,p_{d-1}\) for such a basis, define

\[
E(a)=(p_0(a),\ldots,p_{d-1}(a)).
\tag{3}
\]

Equation (2) makes \(E\) injective. The true set \(p_i^{-1}(1)\), recorded using native identifiers, is the meaning of a mark at site \(i\). No meaning is inferred from the ink color or the site's position alone.

**Applicability theorem.** A finite native algebra has a faithful realization by uniform site-local binary truth functions exactly when at least one \(H_\sigma\) separates every native pair.

**Proof, sufficiency.** Choose a separating basis from that signature. Equations (1) and (3), applied at every coordinate, give

\[
E(o(a,b))=t_o^{\mathrm{site}}(E(a),E(b)).
\tag{4}
\]

Thus the encoding is faithful and each native operation acts literally through its derived physical function.

**Proof, necessity.** In any such realization, project the code at each site to obtain a native predicate. Every nonconstant projection obeys (1) with the realization's common operation signature. Constant coordinates distinguish no native pair and may be removed. Repeated coordinates may also be removed. Injectivity forces the remaining predicates to separate every native pair, so the corresponding \(H_\sigma\) separates. ∎

The theorem gives both a design test and a refusal certificate. A signature failing (2) reports its inseparable native pairs. If all signatures fail, adding more sites with the same local contract cannot repair the failure.

### 2.3 Compile the induced functions, arrange the sites, and retain alternatives

Compile every derived truth function to a shortest two-input NAND program. A breadth-first search records sets of already available truth functions, starting with the two input projections. Each new gate adds the NAND of two available functions. Reusing an available function needs only a reference, so a shortest program never needs to compute an already available truth function again. Breadth-first search therefore gives exact minimum gate counts for the allowed straight-line programs with reuse.

The independent search reaches all sixteen binary truth functions within five gates. In particular:

| Induced function | Minimum NAND gates |
|---|---:|
| AND | 2 |
| OR | 3 |
| XOR | 4 |
| XNOR | 5 |

These minima are executable facts from [independent_check.py](independent_check.py), not assumptions assigning native operations to these functions.

For each minimum basis, enumerate every site permutation. Score each by the stated sum of occupied extents. Keep every minimizing order. On every retained layout, test the two extent-return actions against each promised operation on every native pair. A failed shortcut has an explicit native counterexample.

The resulting family records native meanings, codewords, inverse decoding on the image, derived programs, tied layouts, valid shortcuts, invalid-shortcut witnesses, and use-cost vectors. It does not force one polarity or one basis when the evidence admits several.

### 2.4 Fresh values and the validity of intermediate masks

For a native value supplied directly, evaluate the derived predicates and paint the corresponding sites. For a fresh term over already depicted inputs, execute the derived physical programs on their marks:

\[
\begin{aligned}
\operatorname{draw}(a)&=E(a),\\
\operatorname{draw}(o(s,t))&=P_o(\operatorname{draw}(s),\operatorname{draw}(t)).
\end{aligned}
\]

Equation (4) proves, by structural induction on the term, that the final mask is \(E\) of its native value. This covers every finite term, beyond the finite tests. The executable physical evaluator does not consult native operation tables while composing a term; native evaluation is performed separately afterwards as a check.

A NAND scratch mask can lie outside \(E(A)\). It then has no native value under this convention. It remains a valid physical intermediate, with its gate-defined meaning. Only a completed native operation is guaranteed to return a valid native code. Giving every temporary mask a native label would be an error, especially for chain and restricted-lattice codes.

### Exact coverage

The construction is complete for existence in the core uniform local language. Its optimization claim covers all signatures, all minimum separating bases **within each signature**, and all minimum-footprint permutations **within each such basis**. It does not claim that an extra redundant site can never make a particular question cheaper, or that a nonminimum-footprint order cannot suit a different reader. Those are different comparison domains. A specified use or changed physical tariff can refine the returned family; it cannot enlarge the proven coverage without an additional search.

The optional extent action makes a strictly broader possible language if admitted generally. For example, take native values `0,1,2,3`, XOR, and a second operation returning whichever input has greater binary occupied extent, with ties returning the first. The usual two-bit encoding realizes XOR locally and the second operation by extent comparison. Yet the joint native brief has no faithful uniform local realization. [scope_counterexample.py](scope_counterexample.py) checks every pair for the mixed realization and independently verifies the compiler's local refusal. Therefore the compiler's later shortcut checks must not be advertised as complete synthesis for all programs using the extended device.

## 3. Why one native structure gives bars and another gives independent marks

### 3.1 Chain: implication produces prefixes, and prefixes justify extent comparison

The native chain input has IDs `A,B,C,D`, deliberately out of order. Its tables define `f` as maximum and `g` as minimum for

\[
B<D<A<C.
\]

The search derives three positive predicates, whose meanings are “at least `D`,” “at least `A`,” and “at least `C`.” Ordered by these implications, the codes are:

| Native value | Left-to-right sites |
|---|---|
| `B` | `000` |
| `D` | `100` |
| `A` | `110` |
| `C` | `111` |

The filled rectangles form prefixes. Their extents are 0, 1, 2, and 3. Taking the longer input returns native maximum; taking the shorter returns native minimum. The checker establishes both claims for all sixteen native pairs. The complementary interpretation is also returned, with its site order reversed; its direction of native order is reversed.

The source fact doing the work is total native order, not a supplied bar recipe. There is a sharper obstruction to this shortcut: returning one input is a **conservative** operation. A semilattice join is conservative exactly when its order is total, since

\[
x\vee y\in\{x,y\}\iff x\le y\text{ or }y\le x.
\]

Thus an incomparable pair rules out every “choose one input” implementation of join, independently of the chosen geometry. Prefix order supplies a valid physical implementation when the chain condition holds.

### 3.2 Boolean lattice: independent native atoms require independently selectable marks

The separately specified source has IDs `a` through `h` and two native operation tables. The search derives three positive predicates. Reading the native order defined by `f(j,x)=x` identifies their meanings as

\[
p_e(x)=[e\le x],\quad p_g(x)=[g\le x],\quad p_h(x)=[h\le x].
\]

The three native atoms are found from the tables; they are not a supplied physical vocabulary. Choosing their native-ID order for display gives:

| Native value | Positive sites `e,g,h` | Complementary sites |
|---|---|---|
| `a` | `110` | `001` |
| `b` | `000` | `111` |
| `c` | `111` | `000` |
| `d` | `101` | `010` |
| `e` | `100` | `011` |
| `f` | `011` | `100` |
| `g` | `010` | `101` |
| `h` | `001` | `110` |

Here all eight masks occur. In particular `101` has a blank site between two marked sites; no site permutation makes every native value a prefix. The inferred physical signature is OR for `f` and AND for `g`, or the complementary AND/OR signature. The two positive input masks `a=110` and `f=011` have join `111`, which equals neither input. The extent-return shortcut fails for the native reason just proved.

![One fixed painter gives chain prefixes and independent Boolean marks.](figures/01-derived-conventions.png)

The total occupied extent is 6 for the chain and 17 for the Boolean source. The chain has one minimizing site order per polarity. All six permutations tie for each Boolean polarity. The choice of native-ID order in this figure selects one reported tie; it is not a claim that the subject has an intrinsic left-to-right order.

### 3.3 The general source condition behind these examples

For a finite distributive lattice \(L\), preserving both native join and meet forces precisely the positive interpretation, join as OR and meet as AND, and its complement at every nonconstant coordinate.

First, a nonconstant predicate is onto the two bits. Native commutativity and idempotence transfer to its induced truth functions. A commutative idempotent binary function on two values is either AND or OR: its values at equal inputs are fixed, and its two unequal-input values agree. Absorption excludes choosing the same function for both lattice operations. Hence join/meet induce OR/AND or AND/OR.

For the positive orientation, \(F=p^{-1}(1)\) is a prime filter. Since the lattice is finite, \(F\) has a least member \(j\), and \(p(x)=1\) exactly when \(j\le x\). Primeness makes \(j\) join-irreducible. Conversely, in a distributive lattice a join-irreducible is join-prime: if \(j\le x\vee y\), distributivity gives

\[
j=(j\wedge x)\vee(j\wedge y),
\]

so join-irreducibility makes one term equal \(j\). Therefore every predicate \([j\le x]\) for a nonzero join-irreducible \(j\) preserves both operations.

Every lattice value is the join of the join-irreducibles below it, proved by repeatedly decomposing a nonzero value that is not join-irreducible. Consequently these predicates separate native values. Each is necessary: let \(j_*\) be the join of all values strictly below \(j\). Join-irreducibility and finiteness give \(j_*<j\). Among join-irreducible predicates, only \([j\le x]\) distinguishes \(j\) from \(j_*\). The minimum site count is therefore exactly the number of nonzero join-irreducibles.

For an \(n\)-element chain, these are its \(n-1\) nonbottom values. A value of rank \(r\) has \(r\) marked sites. Its occupied extent is at least \(r\), and the threshold order attains that bound at every rank. Thus the minimum total extent is \(n(n-1)/2\); attaining it makes every code a prefix. For the Boolean lattice on \(r\) atoms, the indispensable predicates are the atom tests, all \(2^r\) masks occur, and every coordinate permutation has the same total extent \((r-1)2^r+1\).

These proofs explain the transfer. The compiler does not invoke them as renderer dispatch rules; the exhaustive predicate and signature calculation discovers the instances directly.

## 4. A reader constructs an answer from actual marks

Use the positive Boolean convention. The native task is to construct `g(a,f)`, the meet of `a` and `f`. The two input strips are `110` and `011`. The compiled two-gate program is:

\[
r=\operatorname{NAND}(110,011)=101,
\qquad
z=\operatorname{NAND}(r,r)=010.
\]

![The reader executes two NAND actions and reads the surviving atom.](figures/02-boolean-nand-trace.png)

The reader first marks the sites where the input marks do not overlap. Using that strip as both arguments of one NAND action complements it. The final strip has exactly its middle site marked. Its legend says `g ≤ result`; the other atom predicates are false. The result is therefore the native atom `g`.

This is a construction and a witness: the marked middle site identifies the atom present in both input values. The figure generator obtains the last strip by executing the NAND instructions on the displayed input masks. It checks the native table afterwards; it does not paint a native table answer in place of the construction. [reader_costs.py](reader_costs.py) repeats the trace independently and checks composite fresh terms as well.

For native join the positive convention uses OR, compiled to three NAND gates. The complementary convention exchanges the gate counts: join takes two gates and meet takes three. A join-heavy use can therefore select the complementary view; a meet-heavy use can select the positive view, under an otherwise equal gate tariff. With no such use preference, both remain justified alternatives.

## 5. Derive translations without confusing equality with projection

### 5.1 Faithful views of one native value

Let \(E_1:A\to D_1\) and \(E_2:A\to D_2\) be two emitted faithful encodings. The same-value translation on their valid images is

\[
T_{12}=E_2\circ E_1^{-1}:E_1(A)\longrightarrow E_2(A).
\tag{5}
\]

It is a bijection. The selected native binding remains the same. Equation (5) is derived from the encoding tables; no translation rule is supplied in the native brief. Its implementation may use the inverse table, whose storage and lookup must be charged, or a separately verified cheaper physical program.

For the two Boolean polarities, equation (5) is bitwise complement, implementable by one NAND with the same strip as both arguments. Thus native `a` travels from `110` to `001`. Position-wise copying would be wrong: `110` denotes `h` in the complementary convention. A bitmap without its convention identifier does not determine a native value.

### 5.2 A feature can denote a different native value

Now derive the one-bit map

\[
q_e:A\to\{0,1\},\qquad q_e(x)=[e\le x].
\]

Its target is a Boolean value, not another faithful depiction of the eight-element native value. Since it preserves the induced native operations, its equality kernel is a congruence. The map is a quotient of the native algebra onto the induced two-element algebra.

Selecting its output `1` has native inverse image

\[
q_e^{-1}(1)=\{a,c,d,e\}.
\]

Transport to the complementary faithful depiction yields four possible strips: `001`, `000`, `010`, and `011`, respectively. If the prior selection also retained the binding `x=a`, intersection with that binding yields only `001`.

![Faithful translation preserves a native binding; projection alone leaves four possibilities.](figures/04-faithful-and-quotient.png)

This difference changes a requested answer. Native `a` and `e` both pass the one-bit test, but

\[
g(a,f)=g,\qquad g(e,f)=b.
\]

Treating the feature as a complete same-value view would silently identify two distinct native answers. Conversely, replacing every same-value transfer by an unconditioned inverse-image search would discard the already known native binding and introduce unnecessary ambiguity.

### 5.3 Transport a joint selection, not just its marginals

For an arbitrary native relation \(R\subseteq A_1\times\cdots\times A_k\), retain the set \(W\) of joint native assignments satisfying both \(R\) and all current selections. A new feature selection adds its native predicate to \(W\). A destination view reads its designated native coordinate from the same assignments. If a new relation is traversed, take the natural join on the retained native bindings. Project only when a binding is intentionally discarded.

Here is a complete, consequential example. Select the output feature

\[
q_e(f(x,y))=1
\]

in the Boolean source. The derived OR rule says that the allowed input-bit pairs are \((1,0),(0,1),(1,1)\). Each input bit has four native preimages, so exactly \(3\cdot4\cdot4=48\) native input pairs are possible. Each separate input marginal is nevertheless all eight native values. Replacing the joint relation by the product of those marginals admits all 64 pairs, including 16 pairs with both feature bits zero. Those 16 pairs contradict the selected output.

The executable transports the selected output through the complementary faithful view, joins it to the native equation \(z=f(x,y)\), and verifies that precisely the same 48 triples \((x,y,z)\) remain. It also lists the 16 spurious pairs caused by resetting the marginals. This translation is derived from native equality, the induced feature, and the native operation relation; no picture-to-picture selection script is authored.

## 6. The action diagnostic, with a different successful subject

### 6.1 Hold the method fixed and change the native algebra

The third input is the Klein four group with native values `e,u,v,w`, identity `e`, and one binary multiplication table `f`. Independently specify its action on four positions:

| Native value | Image list for positions `0,1,2,3` |
|---|---|
| `e` | `0,1,2,3` |
| `u` | `1,0,2,3` |
| `v` | `0,1,3,2` |
| `w` | `1,0,3,2` |

This action supplies the meanings of the native questions. It is not a drawing recipe. The reader checker verifies composition for all sixteen native pairs.

The unchanged compiler derives XOR and XNOR signatures, not the lattice signatures. For a nonconstant coordinate with \(p(e)=0\), the native identity law forces the Boolean identity to be 0, while \(x^2=e\) forces equal bits to return 0. The resulting function is XOR. With \(p(e)=1\), the same argument yields XNOR. There are three nonzero binary characters and their three complements; any two distinct characters separate all four native values.

Thus six minimum bases are returned, with two site orders per basis. The positive bases use two sites and four NAND gates for multiplication. Negative bases use five gates. A reader multiplying `u=10` by `w=11` obtains `v=01` through the derived XOR program. Equal marks cancel at the first site; the second mark remains.

![Four NAND actions implement the group operation on two marked sites.](figures/03-klein-nand-trace.png)

That cancellation rule is incompatible with treating a marked site as an ordinary positive lattice atom under union. Native inverse laws, rather than a source-type dispatcher, change the physical action.

### 6.2 Compare the entire family before choosing views

Let `x` mean whether the native permutation exchanges positions 0 and 1, `y` whether it exchanges positions 2 and 3, and `p=x XOR y` its parity. These are native questions computed from the action table. The three positive bases already belong to the emitted XOR family:

| Native value | View I: `(x,y)` | View II: `(p,y)` | View III: `(x,p)` |
|---|---|---|---|
| `e` | `00` | `00` | `00` |
| `u` | `10` | `10` | `11` |
| `v` | `01` | `11` | `01` |
| `w` | `11` | `01` | `10` |

![Three faithful minimum-site depictions expose different native questions.](figures/06-klein-faithful-alternatives.png)

For this reading experiment, the reader receives a selected strip and its convention identifier, with the selected native ID hidden. The reader may inspect individually chosen sites at unit cost; there is no free lookup revealing the selected native ID or its action. The labeled rows in the figure explain the codebook, rather than supply the hidden query answer. Under that contract:

| Native question | View I: minimum worst-case inspections | View II: minimum worst-case inspections | View III: minimum worst-case inspections |
|---|---:|---:|---:|
| Where does starting position 0 go? (`x`) | 1 | 2 | 1 |
| Where does starting position 2 go? (`y`) | 1 | 1 | 2 |
| Is the whole permutation even or odd? (`p`) | 2 | 1 | 1 |

The one-bit readings follow directly from the indicated site meanings. For each two-bit reading, either bit alone leaves two native values with different answers; hence one inspection is insufficient, even adaptively. Reading both suffices. [reader_costs.py](reader_costs.py) independently solves the decision-tree problem for all twelve emitted layouts, including both polarities, rather than only comparing the illustrated pair.

**For just position 0 and parity, View III is the adequate winner:** it answers each with one inspection. Views I and II each need two inspections for one of those questions. Selecting only those two and advertising their tradeoff as the family's optimum would be incorrect. Similarly, tracking positions 0 and 2 favors I, while tracking position 2 and reading parity favors II. Site-order variants and complementary versions tie in these observation counts; XOR polarity has the cheaper multiplication program.

With all three questions as separate objectives, the complete two-site family has exactly the three incomparable vectors \((1,1,2)\), \((2,1,1)\), and \((1,2,1)\). This covers every faithful two-bit encoding, even beyond the compiler's local restriction. Four distinct native values use all four codewords, so each site defines a balanced two-part partition. There are exactly three such partitions modulo complement: those of `x`, `y`, and `p`. Faithfulness requires two distinct partitions. A question can be read from one site exactly when its partition equals that site's partition modulo complement. Two sites therefore cannot give all three questions one-inspection readings.

The two-site constraint matters. Drawing all three admitted predicates gives the valid larger code `(x,y,p)`, with rows `000,101,011,110`, total extent 8, and cost vector \((1,1,1)\). The reader checker verifies this candidate and its native operation. It uses an extra site and is outside the compiler's minimum-basis enumeration. The report does not call the two-site family optimal when extra sites are free.

All three displayed views determine the entire native permutation. For example, I-to-II is \((x,y)\mapsto(x\mathbin{\mathrm{XOR}}y,y)\), and I-to-III is \((x,y)\mapsto(x,x\mathbin{\mathrm{XOR}}y)\). These correspondences are derived by matching native identifiers in the encoding tables. Their explicit execution requires a cross-site action or native decoding and re-encoding; it is not silently charged as an allowed site-local native-operation gate. Only the deterministic semantic correspondences are asserted here.

Thus a choice of native questions can select one adequate view, or leave a family of incomparable views. The native subject and design method remain fixed.

### 6.3 Effects do not identify their actual histories

The empty word and the word `u,u` induce the same native effect `e`. Their faithful effect masks are identical. The empty word has no last actual action; `u,u` has last action `u`, whose removal leaves effect `u`. Therefore no function of a faithful effect mask can answer which actual action should be undone in both cases. This is an information limit, independent of the drawing quality.

To identify the last action and return only the preceding effect, retaining the last generator and that preceding effect is sufficient. Returning the actual prefix history requires a reference to that prefix or equivalent distinguishing provenance, even for one pop: histories `u` and `u,u,u` have the same current effect, last generator, and preceding effect, but different prefix histories. For unrestricted repeated undo, retain the original word or information sufficient to reconstruct its successive prefixes. Its storage, updates, and inspections are additional costs. A shortest word chosen as a witness for an effect cannot stand in for the actual word.

Likewise, retaining only the image of starting position 0 identifies native effects `e` and `v`, although they act differently on position 2. A one-position profile is a relation-derived quotient of effects, not a faithful view of the whole permutation. The two-bit conventions above preserve that distinction while offering different cheap questions.

### 6.4 Why this submission does not manufacture a successful S3 result

The supplied adjacent-swap diagnostic is also run through this compiler. Its six native permutations are generated by actual permutation composition, without a supplied drawing. Exactly two nonconstant predicates survive, giving complementary parity signatures; neither separates the six permutations. The compiler correctly returns no faithful local binary convention.

The obstruction follows independently. Any nonconstant two-element image of the group is a group with two elements, up to exchanging its two labels. All three transpositions in \(S_3\) are conjugate, so a homomorphism to the abelian two-element group sends them to the same value. If that value is the identity the map is trivial; otherwise the map is parity. The three even permutations consequently have the same image under every available nonconstant predicate. Adding more coordinates cannot distinguish them.

This is a refusal for the stated local language, not an impossibility of drawing permutations. A richer physical language, such as cross-site permutation wires, changes the applicability question. The separately specified Klein action supplies the permitted alternative diagnostic: actual-history ambiguity, one-position loss, global reading, and opposing faithful-view costs all occur without reconstructing one of the supplied S3 renderers by name.

## 7. Change a law or use: a checked refusal and a justified recovery

Let \(M_3\) have bottom `m`, top `s`, and three distinct incomparable atoms `p,q,r`. Native `f` is join and `g` is meet. Every pair of different atoms has join `s` and meet `m`.

When both operations are promised, no nonconstant predicate is admitted. Here is a structural proof. As for every lattice, any onto two-bit coordinate must induce OR/AND or its complement. In the positive orientation, bottom has bit 0 and top bit 1. Distinct atoms cannot both have bit 1, because their meet is bottom. They cannot both have bit 0, because their join is top. Three atoms cannot satisfy both requirements using two bits. Complementation gives the same contradiction. Hence no number of local binary sites can provide a faithful realization of both operations.

Now keep the same native file and physical device, but promise only `f`. The command is:

```sh
python convention_synthesis.py m3.json m3-f-certificate.json --use f
```

The compiler derives three-site families. One positive basis has predicates \([x\not\le p]\), \([x\not\le q]\), and \([x\not\le r]\), making join act as OR. Its complementary basis has predicates \([x\le p]\), \([x\le q]\), and \([x\le r]\), making join act as AND:

| Native value | Complementary join convention |
|---|---|
| `m` | `111` |
| `p` | `100` |
| `q` | `010` |
| `r` | `001` |
| `s` | `000` |

![The restricted native use admits an AND convention; the blank output denotes native top.](figures/05-m3-restricted-use.png)

A reader joins `p` and `q` by the two-gate AND program. Their distinct marked sites have no overlap, so the output is blank. Its exact meaning is “no atom is an upper bound of the native result,” which uniquely denotes `s` in this five-element model. The blank mask is a positive native answer under this convention, not missing data.

This promise does not make meet literal. For example, applying OR to the codes `100` and `010` gives `110`, which is not any native code, whereas their native meet `m` has code `111`. The certificate records only join preservation. A subsequent request for literal meet must change the contract or the physical language; it cannot be silently accepted.

Deleting one of the two promised operations is a minimal nonempty deletion of that promised-use set and suffices for recovery. It is not claimed to be the uniquely minimal physical change. The complementary join family uses two NAND gates and total extent 9; the positive family uses three gates and total extent 11. Under equal remaining costs, the complementary convention wins both comparisons.

The native distributivity boundary is also sharp for preserving both lattice operations: a faithful embedding into a power of the two-element lattice implies distributivity because the Boolean identities hold coordinatewise and injectivity reflects equality. The finite distributive-lattice construction in §3 proves the converse. Thus changing from a distributive lattice to \(M_3\) changes the warrant, not just a preferred drawing style.

## 8. Family choice, ambiguity, and what native facts cannot decide

Several distinctions must remain explicit:

| Relationship | Derived mathematical test | Correct transfer |
|---|---|---|
| Two faithful depictions of the same native value | Both encodings injective, same native domain | The bijection in (5), retaining the native binding |
| One feature of a full native value | A specified predicate or map | Forward evaluation; inverse image on return |
| Several values satisfying an operation or incidence | A specified joint native relation | Relational join and filtering on retained bindings |
| A native effect and its actual history | Evaluation of a word in the action | Forward effect evaluation; inverse ambiguity unless history evidence remains |

A site is a physical address, its predicate is a native test, a mask is a physical state, and a native value is an element of the source model. They are related by evaluation; they are not identical entities.

There is no native-only reason to choose a left-to-right order of three symmetric Boolean atoms. If a native automorphism exchanges two atoms while preserving the promised questions and costs, a rule selecting one atom as uniquely first cannot be invariant under that automorphism. Likewise, positive and complementary faithful encodings preserve exactly the same native equalities, but have different NAND costs because the physical primitive is asymmetric between AND and OR. A declared workload can select one polarity. Without that premise, the appropriate output is the family.

The extra premises are useful rather than universal: native-ID order is enough to print one reproducible member of a symmetry class; a join/meet workload is enough to compare polarities; the requested position and parity questions determine which Klein bases remain useful. Altering those premises can alter the selected convention without altering the mathematical subject.

## 9. Comparison with the strongest baselines, including discovery cost

### 9.1 What the linked systems already establish

The existing [Q128 disposition](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/a9f9bc7/archive/docs/research/addressed/Q128.md) separates a bounded general search claim from implemented action constructions and supplied rendering resources. This submission retains its distinction between a native value, a quotient, and a joint witness.

[Task-carrier synthesis](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/a9f9bc7/tools/engines/task_carrier_synthesis/README.md) already searches placements; the native-to-display placement is **not** simply supplied. Its [input schema](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/a9f9bc7/tools/engines/task_carrier_synthesis/SCHEMA.md) supplies candidate physical domains and formulas assigned to native operation or relation names, together with reader observations and prices. Here the native operation's physical truth function is inferred jointly with the site meanings, within one fixed lower-level language.

[Instance languages](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/a9f9bc7/tools/engines/instance_languages/README.md) derives predicates and arrangements within supplied metric/lattice adapters and ruler readings. Here the compiler accepts opaque operation names and discovers whether the uniform physical action is OR, AND, XOR, XNOR, something else, or unavailable. It makes a narrower geometric claim: binary sites with derived layout and action, not arbitrary spatial media.

The supplied [raster benchmark](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/a9f9bc7/docs/domain-problems/action-raster-readings.md) compares completed incidence, color-pair, and selected-row renderers. For the six S3 effects, their respective selected-position/full-effect inspection costs are 2/3, 1/2, and 2/impossible. Those results use their specified cells and alphabets. The present two-bit Klein results have a different native subject and must not be reported as an S3 speed improvement.

### 9.2 The strongest supplied-renderer baseline can match every use cost

Give a supplied-renderer system an already authored copy of any convention emitted here, including its exact program, legend, inverse map, and shortcuts. It then matches that convention's use costs. Its finding cost can be just recipe selection and required validation. There is no sound universal theorem that this compiler is faster than such a baseline.

The difference is what was available at design time: this compiler constructs the missing predicate meanings and operation assignments from native tables. It pays for that construction. Its advantage is an additional constructive capability and an exact validity/refusal argument, not a guaranteed performance advantage over a catalogue that already has the answer.

### 9.3 Explicit use costs, including encoding and native readback

To avoid hiding work in “one gate,” use the following illustrative, reproducible tariff. It is a declared device/reader model, not a measured human-time claim:

- Retaining each of the two input native bindings costs 1.
- Encoding one input costs one code-row lookup, \(d\) predicate-bit reads, and \(d\) site writes: \(1+2d\).
- One NAND gate costs one operand-registration action, \(2d\) site reads, and \(d\) writes: \(3d+1\).
- Reading a native answer from the final mask costs \(d\) site reads, one inverse-code lookup, and one answer emission: \(d+2\).
- A direct indexed native-table answer costs two input bindings, one pair-entry lookup, one value read, and one answer emission: 5.

Thus a fresh two-input diagram calculation with \(g\) gates costs

\[
2+2(1+2d)+g(3d+1)+(d+2)=5d+6+g(3d+1).
\]

For the eight-value Boolean source, \(d=3\):

| Native operation and convention | Synthesized convention, fresh inputs | Identical supplied convention | Direct indexed native table |
|---|---:|---:|---:|
| Join, positive polarity: 3 gates | 51 | 51 | 5 |
| Join, complementary polarity: 2 gates | 41 | 41 | 5 |
| Meet, positive polarity: 2 gates | 41 | 41 | 5 |
| Meet, complementary polarity: 3 gates | 51 | 51 | 5 |

For the three-site chain, its verified extent action costs 19 under this fresh-input tariff: 16 to retain and encode the two inputs, then one extent comparison, one board selection, and one emission of the selected input's retained native ID. This is less than its NAND procedures and still more than the indexed native-table answer. Granting the direct baseline indexed access is deliberate; no artificial scan penalty is used to make the diagram win.

If diagrams are already present, encoding is sunk for that interaction and must be removed from every applicable option consistently. If legends or programs must be learned, that cost is added. If only the witness mark is requested, full native-ID decoding may be unnecessary. Each change defines another use contract; none justifies dropping a cost only from the favored view.

For Boolean operation counts \(J\) and \(M\), equal other costs give positive cost \(51J+41M\) and complementary cost \(41J+51M\). Hence complement wins exactly when \(J>M\), positive wins when \(M>J\), and both tie when \(J=M\). The simpler whole-strip gate tariff yields the same comparison using vectors \((3,2)\) and \((2,3)\).

The Klein one-versus-two inspections compare only already encoded faithful views under the benchmark-style observation tariff. They do not include discovery or encoding, and are not presented as end-to-end timings. The independently derived decision trees and full physical calculation tariffs are both recorded in [reader-results.json](reader-results.json).

### 9.4 Finding, storage, and lifetime costs

The compiler examines \(2^n-2\) nonconstant predicates. A full compatibility scan costs at most \((2^n-2)rn^2\) native-pair tests for \(r\) promised binary operations, before exact cover and layout enumeration. Rejected predicates can terminate early, so the following full-scan numbers are bounds, not claimed actual processor-operation counts:

| Native brief | Predicate candidates | Full compatibility test bound | Site orders tested | Retained layouts |
|---|---:|---:|---:|---:|
| Four-element chain, both operations | 14 | 448 | 12 | 2 |
| Eight-element Boolean lattice, both | 254 | 32,512 | 12 | 12 |
| Klein four group | 14 | 224 | 12 | 12 |
| M3, both operations | 30 | 1,500 | 0 | 0 |
| M3, join only | 30 | 750 | 12 | 12 |
| S3 multiplication | 62 | 2,232 | 0 | 0 |

The exact-cover stage can be exponential and layout enumeration is factorial in basis size. Certificates report explored cover subproblems. Physical NAND preprocessing is reusable but charged once: the independent breadth-first run visits 130 sets of available functions before obtaining all sixteen functions. This is not a claim that it enumerates every set through depth five.

Additional storage includes the chosen codebook's \(nd\) bits, native identifiers and inverse-map access, gate references, the chosen convention identifier, and any retained joint selection or history witness. A direct indexed native table is already input to all methods here; its common storage is not charged only to the symbolic baseline. A fully materialized catalogue of multiple conventions incurs the sum of its stored data unless actual deduplication is specified. On-demand generation trades that storage for computation.

The honest lifetime comparison has the form

\[
D_{\rm find}+D_{\rm learn}+D_{\rm store}
+\sum(D_{\rm encode}+D_{\rm use}+D_{\rm decode}+D_{\rm update}).
\]

There is no fixed exchange rate between these quantities without a further tariff. The report consequently gives stage counts and explicit use prices instead of pretending to prove one universal scalar winner. An equally expressive single stored record can retain all the information in several linked views; multiplying pictures is not itself an information or cost advantage.

## 10. Verification and closure of the request

The implementation is executable rather than a template:

- [convention_synthesis.py](convention_synthesis.py) performs predicate inference, signature grouping, exact separating-basis search, shortest physical-program compilation, layout search, and shortcut validation.
- [independent_check.py](independent_check.py) rederives predicates, signatures, minimum bases, layouts, and NAND minima without importing the compiler.
- [verify_certificate.py](verify_certificate.py) checks certificates against native sources and explicitly requested uses. It checks rejected-predicate counterexamples, completeness of admitted predicates and signatures, every claimed minimum basis and tied layout, legends, native masks, operations, shortcuts, costs, and work counts.
- [reader_costs.py](reader_costs.py) executes physical term constructions, verifies native action semantics, solves inspection trees, derives selection transfers, and checks the 48-versus-64 correlation witness.
- [render_figures.py](render_figures.py) uses a single site painter and executes the recorded physical programs to generate the six SVG/PNG figures and self-contained HTML.
- [test_conventions.py](test_conventions.py) includes rejection tests for omissions and tampering, not merely compiler self-replay.

The proofs above establish all-term correctness and applicability independently of the finite examples. Exhaustive checks verify the finite certificates. The separate reader replay checks 1,563 directly supplied and composite terms across the chain, Boolean, Klein, and restricted M3 cases. The primitive checker validates every emitted truth program on all four Boolean input pairs. The action checker validates the sixteen Klein compositions. The diagnostic includes a separate S3 refusal certificate.

| Requested issue | Resolution and evidence |
|---|---|
| Discover meanings and physical operation assignments | Predicate factorization plus induced signatures, §2; native-only inputs and certificates |
| Show a consequential reading from actual marks | Boolean meet witness and Klein cancellation, §§4 and 6; figures 2 and 3 |
| Depict fresh values | Physical composition and structural-induction theorem, §2.4; executable fresh-term replay |
| Make the family an output | All minimum bases per signature and all tied layouts; polarities and Klein question tradeoff |
| Separate faithful alternatives from different related values | Bijection versus quotient fibers, §5; actual four-way ambiguity |
| Preserve selection evidence | Native joint assignments and relational join; 48 valid versus 64 marginal-product pairs |
| History versus effect and position versus global action | Klein action witnesses and inspection minima; scoped S3 refusal, §6 |
| Transfer under one fixed method | Chain, Boolean lattice, and group generated with the same physical grammar and compiler |
| Check applicability and change a law/use | Necessary-and-sufficient signature criterion; distributivity theorem; M3 refusal/recovery, §7 |
| Compare strong supplied renderers and symbolic work | Equal-recipe baseline, explicit encoding/readback costs, search counts, §9 |
| State the limit and justified extra premise | Uniform locality, symmetry, workload and device assumptions, §§1, 2, and 8 |

There is no deferred construction or unimplemented proposed test in this resolution. Refusals are conclusions proved for the core uniform local language. Arbitrary mixed NAND/extent programs, arbitrary geometries, empirical human-reading benefits, and universal superiority over direct symbolic work are outside the stated claim, rather than open dependencies of it.
