# Q184-04 · Deliver the means of comparison before the reader chooses the question

## Resolution and scope

The requested handoff is demonstrated by two completed encounters. An author delivered an initial diagram, complete controls and ordinary instructions. A separate investigator then selected and completed a consequential mathematical inquiry using those controls. Neither reader wrote a renderer or introduced the graphical convention responsible for the comparison. Their questions, mathematical definitions, proofs and verification programs were their own contributions.

The instrument is a **literal comparison board**: choose a native operation, choose which argument varies, fix the other argument, and compare the resulting input/output views under one consistent native-name order. The reader can reorder all views together, copy complete ordered records or proposed contexts, trace an output into an equal named argument, and acquire a selected uninspected cell. These capabilities were implemented and frozen before either reader selected a question. The actual instruments are the Python programs and saved SVG/PNG states in the package; the accompanying HTML is a later review page, not evidence of an earlier delivery.

The investigations reached these results:

| Case | Independently chosen graphical-reader inquiry | Completed result | Native requests |
|---|---|---|---:|
| A: nine names, two binary operations | Which permutations preserve multiplication, and which also preserve addition? | Four multiplication symmetries; exactly two preserve both operations. Two explicit additive counterexamples reject the other candidates. | 36 initial + 3 = **39** |
| B: ten names, one binary operation | Do two visible fixed-name sets give a unique factorization of every nonzero element, and what simplifications by ideals or congruences remain? | A complete matrix-unit product rule; exactly two nonempty two-sided ideals and exactly two congruences. | 36 initial + 8 = **44** |

The ordinary-table investigators independently reached the same central mathematics with **36** and **40** requests. Thus this work establishes delivery and use of an exploratory capability, with explicit equivalence to a strong conventional alternative. It establishes neither exclusive graphical access to these results nor a query, speed or psychological advantage. The readers and authors were separate model-agent roles with fresh task contexts; no human study or enforced filesystem isolation is claimed. [Evidence: the exact invitations, handoff seals and reader reports in §§2–6; the audit files in §9.]

## 1. Derive the drawing from native roles and available resources

### The native contract

The frozen method covers finite exact algebras with 8–16 explicitly named elements and one to three total unary/binary operations, including a binary operation. Each source has a complete immutable native table, public operation arities and laws, a literal per-cell evaluator, and a 256-submission allowance per investigative role. Initial observations count toward that allowance. Repeats and invalid submissions are charged. A request returns only its source identifier, operation, ordered arguments and literal result; the interface has no classification or derived-property endpoint.

The original familiar constructions were deliberately withheld during the encounters. This partial-access condition was explicit. The reader could use ordinary algebra, exact finite reasoning, programming and symbolic notes. The designer therefore had to provide readable native records and usable observation controls, while allowing the reader to supply substantial mathematics. [Sources: [frozen design method](DESIGN-METHOD.md), [source contract](SOURCE-CONTRACT.md), [public schema](sources/schema.json), [access rules](sources/ACCESS.md).]

### Why these marks and controls

For a binary operation \(f:S\times S\to S\), fixing one argument gives the two native functions

\[
L_{f,a}(x)=f(a,x),\qquad R_{f,a}(x)=f(x,a).
\]

The independently variable choices are the operation, the fixed native value and the varying argument position. They exist before any conjecture. The author implements those choices directly instead of choosing a derived invariant for the reader.

Instrument A prints a row for each varying input and named columns for possible results. A labeled ring marks the literal result. Instrument B prints each ordered request and draws a line to its named result on an adjacent rail. Both use one native-name order across the displayed views. An uninspected result is `?`, distinct from every native value. Equality is identity of native names; spacing, crossings, color and nominal adjacency add no law.

The resulting comparisons have a precise meaning. At the same input name, the reader can compare two operations, two anchors, or the two argument positions. Across rows, the reader can follow an output name to the equal input name, notice repeated results, or identify fixed names. A consistent reordering preserves all those equations. The reader can make the comparison before deciding whether it will be useful for a symmetry, a factorization, a counterexample or another question.

Record reuse also preserves exact roles. In A, a card stores an operation and ordered arguments and looks up that request's result in the acquired evidence; an unknown context can update after acquisition. In B, copying creates a separate stored copy of an acquired operation/arguments/result tuple. A trace identifies a preceding result with an equal named argument of a subsequent request. It does not infer associativity or any unobserved output. These differences in storage are documented because printed equality does not mean two displayed records are the same stored record.

The instrument does not choose an interesting question, define a quotient, calculate an automorphism group, or prove a classification. Its design contribution is to make the native variations and comparisons available through ready controls before the reader knows which one will matter. [Sources: [A rationale](instrument-a/DESIGN.md), [A original guide](instrument-a/README.md), [B rationale](instrument-b/DESIGN-RATIONALE.md), [B original guide](instrument-b/README.md), [formal design and equivalence argument](DESIGN-AND-EQUIVALENCE.md).]

### Initial allocation without inspecting outputs

A's author selected the first and middle native names, with the second argument varying, for each binary operation. For nine names and two operations this supplies 36 cells. B's separate author selected the first two native names and both varying argument positions for its operation. Four slices of ten entries overlap in four requests, giving 36 distinct cells. Both input-only rules and implementations were frozen before acquisition.

The positional rules do not guarantee algebraically distinguished or useful anchors. The source custodian used natural coefficient and matrix-index enumerations; those enumerations made the selected slices informative. No random-label robustness or guarantee over every source in the scope is claimed. The reader can change every selected anchor and input position without designing a new figure.

## 2. Delivery, roles and actual chronology

The method and source contract were frozen before an independent custodian selected the sources. The custodian received the contract and transport format, not a target theorem or a drawing. The coordinator authored A; a fresh second author applied the method to B. The two graphical readers and two table investigators received separate invitations, no preferred native question, and no other investigator's result.

The following timestamps are UTC on 2026-12-05. They identify saved operations, not reconstructed elapsed-time measurements.

| Event | UTC | Primary retained evidence |
|---|---|---|
| Method, source contract and request frozen | 18:09:33 | [pre-source freeze](evidence/pre-source-freeze.json) |
| Source choices and anticipated mathematics recorded before generation | 18:14:50 | [selection chronology](custodian/selection-chronology.jsonl) |
| First two native tables generated and retained | 18:18:00 | [construction record](custodian/construction-events.initial.jsonl) |
| Native tables, schema and evaluator committed | 18:20:38 | [commitments](sources/COMMITMENTS.json) |
| B author code and guide frozen before acquisition | 18:23:11 | [B designer freeze](instrument-b/session/designer-freeze.json) |
| B handoff recorded before its reader starts | 18:27:03 | [B handoff](evidence/b-handoff.json) |
| B initial observation and prior recognition recorded | 18:28:16 | actions 7 and 9 in [B action history](instrument-b/session/actions.jsonl) |
| A code and guide frozen; initial state sealed | 18:29:16 | [A prequery freeze](instrument-a/PREQUERY-FREEZE.json), [delivery seal](instrument-a/DELIVERY-SEAL.json) |
| B reader selects its question and records prediction | 18:29:33–34 | actions 11 and 13; saved frames 0004–0005 |
| A handoff recorded before its reader starts | 18:33:11 | [A handoff](evidence/a-handoff.json) |
| A reader records observation, then selects question | 18:34:12; 18:34:41 | [states 001 and 002](reader-a/CHRONOLOGY.md) |
| A reader records concrete query predictions | 18:35:35 | state 015 and the three acquisition `before-query.json` files |
| A acquires the three requested test cells | 18:35:52–18:36:08 | states 020–022 and native ledger |
| Completed B encounters sealed | 18:36:58 | [B encounter seal](evidence/b-encounters-sealed.json) |
| Completed A encounters sealed; all private sources released for audit | 18:43:06 | [A encounter seal](evidence/a-encounters-sealed.json) |

The exact initial pixels remain [A state 000](reader-a/work/states/000/figure.png) and [B frame 0001](instrument-b/session/frames/frame-0001.png). The reader invitations are preserved for [A](reader-a/INVITATION.md) and [B](reader-b/INVITATION.md), as are the comparison invitations for [A](comparison-a/INVITATION.md) and [B](comparison-b/INVITATION.md).

The timestamped instrument annotations and evidence hashes are the primary pre-test anchors. B's longer prose chronology is a reader narrative tied to those anchors; its sections were not independently sealed one by one. The access restrictions, invitations and attestations establish procedural role separation. They are not an operating-system read audit. [Further access account: [coordinator record](evidence/COORDINATOR-ACCESS.md), [handoff audit](review/HANDOFF-AUDIT.md).]

After completion, each graphical reader archived the exact initial coordinator message still visible in its context and reported no additional pre-completion coordinator message. Those [A prompt records](evidence/reader-a-prompt-record.md) and [B prompt records](evidence/reader-b-prompt-record.md) are explicitly later archives of actual visible messages. They are not newly timestamped versions of the original encounter. The [B comparison prompt archive](evidence/comparison-b-prompt-record.md) preserves its corresponding wrapper and access deviation.

## 3. A: the reader separates multiplication symmetry from arithmetic symmetry

### Observation to chosen question

The reader first inspected the delivered four-panel image. The `product(a4,x)` panel gave the exact-name succession

\[
a1\to a4\to a6\to a7\to a2\to a8\to a3\to a5\to a1.
\]

The aligned `sum(a4,x)` panel gave three cycles of length three:

\[
(a0\ a4\ a8),\quad(a1\ a5\ a6),\quad(a2\ a3\ a7).
\]

The reader disclosed prior recognition of field axioms, cyclic-group power maps and the characteristic-three cubing identity. It then chose to classify the permutations preserving `product` and determine which also preserve `sum`. The mathematical value is a precise boundary: a relabeling compatible with the complete multiplicative cycle need not preserve the other operation. The author had supplied neither this question nor a symmetry solver.

### Action already available

The reader used `view` to juxtapose the two `a4` slices and `order` to apply the observed product-cycle order consistently. It used `pin` and `trace` to retain consecutive product records and the sum chain

\[
\operatorname{sum}(a4,a1)=a5,\qquad
\operatorname{sum}(a4,a5)=a6.
\]

Another card already gave `product(a4,a4)=a6`. The existing graphical operations supplied the exact comparison. The inference that this is a polynomial relation was the reader's algebra. [Actual comparison: [state 013](reader-a/work/states/013/figure.png).]

The reader then changed the second view to `sum(x,a1)` and pinned three uninspected contexts. It recorded predictions before acquisition, and inspected each resulting figure before reading the raw response file:

| Native request | Predicted and returned result | Role in the inquiry |
|---|---|---|
| `sum(a7,a1)` | `a8` | One positive additive check for cubing |
| `sum(a8,a1)` | `a6` | Counterexample to the exponent-five candidate |
| `sum(a5,a1)` | `a3` | Counterexample to the exponent-seven candidate |

The unknown contexts and predictions are retained in [state 019](reader-a/work/states/019/figure.png); results are in states 020–022. A passing example does not establish a general homomorphism. The following proof supplies that step.

### Complete mathematical argument

The full `sum(a0,x)=x` slice identifies \(a0=0\). Put \(g=a4\). Since \(g\ne0\), the acquired equality \(g a1=g\) and multiplicative cancellation identify \(a1=1\). Distributivity and additive cancellation give \(x0=0\); multiplicative inverses show that a product of nonzero elements is nonzero. The displayed cycle therefore proves that the nonzero multiplicative group is generated by \(g\), of order eight, with powers

\[
(g^0,g^1,\ldots,g^7)=(a1,a4,a6,a7,a2,a8,a3,a5).
\]

Every permutation preserving multiplication fixes its unique absorbing element and identity. Its value at \(g\) determines all its values. It is bijective precisely when

\[
\phi_k(0)=0,\qquad \phi_k(g^i)=g^{ki\bmod8},
\quad k\in\{1,3,5,7\}.
\]

Conversely, these four maps preserve multiplication by the exponent law. This proves the classification exhaustively.

To analyze addition, the public law is characteristic three. The power \(g^4=a2\) is a root of \(X^2-1\) different from 1, so the no-zero-divisors property gives \(a2=-1=2\). The three observed addition cycles now label all nine elements uniquely:

| Native name | Expression in the reader's basis \(1,g\) |
|---|---|
| a0 | \(0\) |
| a1 | \(1\) |
| a2 | \(2\) |
| a3 | \(2+g\) |
| a4 | \(g\) |
| a5 | \(1+g\) |
| a6 | \(1+2g\) |
| a7 | \(2+2g\) |
| a8 | \(2g\) |

Thus \(g^2=1+2g\). With coefficients reduced modulo three, all arithmetic follows from

\[
(c+dg)+(e+fg)=(c+e)+(d+f)g,
\]

\[
(c+dg)(e+fg)=(ce+df)+(cf+de+2df)g.
\]

The identity preserves addition. Cubing does also, because commutativity and distributivity give

\[
(x+y)^3=x^3+3x^2y+3xy^2+y^3=x^3+y^3.
\]

The power-three map is already a multiplicative bijection. For the other two candidates, the single native pair \((a4,a1)\) supplies complete counterexamples:

\[
\phi_5(a4+a1)=a7\ne a6=\phi_5(a4)+\phi_5(a1),
\]

\[
\phi_7(a4+a1)=a4\ne a3=\phi_7(a4)+\phi_7(a1).
\]

Exactly the identity and cubing preserve both operations. Cubing is

\[
(a3\ a6)(a4\ a7)(a5\ a8),
\]

fixing a0, a1 and a2. The reader thus obtained the complete arithmetic symmetry group and exact failures of two tempting multiplicative relabelings. [Full proof and runnable verification: [reader A result](reader-a/RESULT.md), [reader verifier](reader-a/verify.py).]

### What the new observations did and did not resolve

The initial 36 records and laws already determine all 162 cells, as the coordinate argument proves. The reader explicitly recognized this before requesting the three additional cells. Those requests corroborated concrete predictions and displayed the counterexamples; they did not distinguish different lawful source completions. The live work was establishing which candidate permutations satisfy the second operation, through algebra and explicit tests. No contrary classification is presented as consistent with the full initial premises.

The reader's verifier reconstructed both operations from acquired rows, matched all 39 observations and examined all \(9!=362{,}880\) permutations. It found four multiplicative and two joint automorphisms. Each rejected candidate fails 48 of the 81 ordered additive pairs. These computations are reader work, not a capability hidden in the diagram.

## 4. B: the reader turns two fixed-name sets into a factorization and tests it

### Observation to chosen question

The B reader received four aligned rail panels. The two slices anchored at b0 were constant b0. For \(e=b1\), the panel for \(x e\) fixed exactly the nonzero names

\[
U=\{b1,b4,b7\},
\]

while the panel for \(e x\) fixed

\[
V=\{b1,b2,b3\}.
\]

The literal horizontal lines and the other lines ending at b0 exposed these different fixed-name sets under the already supplied common indexing. The reader disclosed recognition of inverse semigroups and matrix units. It chose to ask whether every nonzero element factors uniquely as \(uv\), whether the reversed products \(vu\) form a matching rule, and what this implies for two-sided ideals and congruences. The question and prediction appear in saved actions 11 and 13, before new acquisition.

### The supplied trace selects an actual unresolved value

The reader changed one existing view to \(x b4\), copied the initial record \(b1\,b2=b2\), and used `follow` to trace its result to the first argument of the unknown request \(b2\,b4\). [The actual pre-probe figure is frame 0008](instrument-b/session/frames/frame-0008.png). The existing `observe-follow` action then returned

\[
b2\,b4=b1.
\]

The reader had already derived that this product belongs to \(\{b0,b1\}\); it made no arbitrary preference between those values. Both are genuinely compatible with all initial evidence. The independent table investigation and audit construct all 48 labeled completions, with 24 giving each value. Thus this delivered trace-and-observe action really selects between two lawful native-name matchings. It does not first discover the two-value bound or prove the entire structural classification.

The reader next predicted the remaining matching products and distinct nonzero factor products, changed four existing panels to the relevant row/column slices, and requested seven cells:

| Request | Result |
|---|---|
| b3 b7 | b1 |
| b2 b7 | b0 |
| b3 b4 | b0 |
| b4 b2 | b5 |
| b4 b3 | b6 |
| b7 b2 | b8 |
| b7 b3 | b9 |

The result is retained in [frame 0022](instrument-b/session/frames/frame-0022.png). No numeric suffix was used as an assumed coordinate. The acquired factor products supply the coordinate assignment below.

### Complete certificate and payoff

Put \((u_1,u_2,u_3)=(b1,b4,b7)\), \((v_1,v_2,v_3)=(b1,b2,b3)\), \(0=b0\), and define \(E_{ij}=u_i v_j\). The acquired records give

\[
(E_{ij})=
\begin{pmatrix}
b1&b2&b3\\
b4&b5&b6\\
b7&b8&b9
\end{pmatrix},\qquad
v_j u_k=
\begin{cases}
e,&j=k,\\0,&j\ne k.
\end{cases}
\]

All nine displayed names are distinct and exhaust the nonzero elements. Also \(u_i e=u_i\), \(e v_j=v_j\), and zero is absorbing. Associativity therefore gives, for every pair of nonzero names,

\[
E_{ij}E_{k\ell}=u_i(v_j u_k)v_\ell=
\begin{cases}
E_{i\ell},&j=k,\\0,&j\ne k.
\end{cases}
\]

This determines all 100 native products. The 56 cells not acquired remain unobserved in the instrument; they are deductions in the proof and verifier.

A nonempty two-sided ideal with a nonzero member \(E_{ij}\) has every \(E_{pq}\), since

\[
E_{pi}E_{ij}E_{jq}=E_{pq}.
\]

It also has zero by absorption. Thus the only nonempty two-sided ideals are \(\{0\}\) and the full set.

For a congruence, identifying zero with any \(E_{ij}\) identifies zero with every \(E_{pq}\) by the same multiplication. If two distinct nonzero values \(E_{ij}\) and \(E_{k\ell}\) are identified, multiply both by \(E_{pi}\) on the left and \(E_{jq}\) on the right. The first result is \(E_{pq}\); the second is zero because \((i,j)\ne(k,\ell)\). This reduces to the previous case. Hence every nonidentity congruence is universal. There are exactly two congruences: equality and the universal relation.

The answer provides a complete product algorithm and proves that neither a proper nonzero two-sided ideal nor a nontrivial congruence quotient simplifies this algebra. This is substantially more than assigning an uninspected label. [Full reader proof and certificate: [B result](reader-b/RESULT.md), [offline verifier](reader-b/verify.py), [100-cell derivation certificate](reader-b/derivation-certificate.json).]

### Correct logical status of the predictions

The initial laws and 36 cells already force the abstract matrix-unit structure. That fact required a proof; it was not established by the reader when the question was chosen. After the first match is known, the next three sandwich predictions and distinctness of the factor products are also forced. They were checks of consequences, not discrimination between structurally different lawful sources.

The actual sequence of new requests reduces the number of compatible labeled tables as

\[
48\to24\to24\to24\to24\to6\to2\to1\to1.
\]

This retains the redundant requests in the account. Four particular observations suffice to select the labeled table; the reader made eight. Its finite proof-check predictions about all products, ideals and congruences were saved before computation. The independent audit checked all 1,023 nonempty subsets and all 115,975 equivalence relations directly against the committed native table, confirming exactly two ideals and two congruences. [Sources: [B independent audit](review/B-NATIVE-AUDIT.md), [independent results](review/b-independent-results.json).]

## 5. Strong symbolic exploration, ordinary tables and a blank workspace

Each comparison investigator received the same source-specific public laws, initial request array, allowance and permitted mathematics as its graphical counterpart. It acquired those initial cells under a separate role and preserved them as ordinary complete-index tables with unknown entries marked. The otherwise blank workspace allowed arbitrary notation, algebra, programs and newly designed diagrams. Neither investigator constructed a diagram, and neither saw the graphical inquiry.

| Opportunity | Delivered diagram | Ordinary table plus unrestricted workspace | Actual finding |
|---|---|---|---|
| Compare native slices at equal inputs | Ready juxtaposition with common order | Row/column indices already provide the correspondence | Both routes used it |
| Follow a result to an equal argument | Ready copy/trace/follow controls | Read the result name and use that index in the next lookup | Same mathematical operation available |
| Change anchor, operation or varying argument | Ready parameter controls; missing values explicit | Select another row, column or operation table | Same native choices available |
| Reorder by an observed cycle | One global order control | Construct an exponent chart or reorder indices | A reader used the control; comparator constructed its chart |
| Define coordinates and prove a theorem | Reader mathematics | Investigator mathematics | Neither was supplied by the visual marks |
| Test a new literal cell | Instrument submits a charged request | Literal evaluator submits the same request | No information advantage from layout |

### Comparison A

The table investigator independently chose complete arithmetic reconstruction and symmetry classification. Let \(M(x)=gx\) and \(T(x)=g+x\) be its two acquired rows. The product orbit supplies all powers of \(M\), and distributivity gives

\[
M^i T M^{-i}(x)=g^{i+1}+x.
\]

As \(i\) runs modulo eight, these are all nonzero additive translations; translation by zero is identity. Thus all arithmetic is determined without further queries. The investigator proved 48 additive, four multiplicative and two joint automorphisms. The additive count is \(8\cdot6\): choose a nonzero image of 1, then an image of \(g\) outside its three-element linear span. It checked all 40,320 permutations fixing zero, a restriction justified because any automorphism of either operation fixes zero.

The ordinary tables already permitted the orbit-following and paired-row reading. The investigator added exponent and coordinate charts, conjugate translations and proof. These results independently establish that the diagram is not necessary for this inquiry. [Sources: [A comparison report](comparison-a/REPORT.md), [initial tables](comparison-a/initial-tables.md), [frozen pretest](comparison-a/pretest.md), [verifier](comparison-a/verify.py).]

### Comparison B and the exact 48 alternatives

The B table investigator independently chose structural classification, all labeled completions and the minimum size of a faithful partial-bijection realization. Here is the key completeness proof.

The initial row and column give \(eSe=\{0,e\}\), \(eS\setminus\{0\}=\{e,b2,b3\}\), and \(Se\setminus\{0\}=\{e,b4,b7\}\). For \(r\in eS\setminus\{0\}\), let \(r^\dagger\) be its unique generalized inverse. Since \(er=r\), the element \(r^\dagger e\) is also an inverse of \(r\); uniqueness gives \(r^\dagger e=r^\dagger\). Thus inversion bijects the two three-element sets. The product \(rr^\dagger\) is a nonzero member of \(eSe\), hence equals \(e\).

Index the first set as \(r_0=e,r_1=b2,r_2=b3\), and put \(l_i=r_i^\dagger\). Each \(r_i l_j\) belongs to \(\{0,e\}\). If it equals \(e\), then \(r_i\) is an inverse of \(l_j\), forcing \(i=j\). Hence these products satisfy the Kronecker matching rule. The nine products \(l_i r_j\) are nonzero and distinct: multiplying on the left by \(r_i\) and right by \(l_j\) isolates one pair. They exhaust the nine nonzero names and obey the matrix-unit multiplication formula.

There are exactly two choices of inverse pairing between \(\{b2,b3\}\) and \(\{b4,b7\}\), followed by \(4!\) assignments of the remaining four native names. Every such assignment defines a distinct associative table satisfying all initial cells, the unique-inverse law and \(x^3=x^2\). There are therefore exactly \(2\cdot4!=48\) completions. The comparator saved all of them, including explicit alternatives for \(b2b4\), before new acquisition.

Four further cells reduced the family by \(48\to24\to6\to2\to1\), for 40 requests total. The resulting \(E_{ij}\) acts as the singleton partial bijection \(j\mapsto i\), with the right factor applied first. Three states suffice and are minimal: on two states there are only \(1+4+2=7\) partial bijections, too few to distinguish ten native elements. This familiar depiction is the comparator's proved construction after inquiry selection, not a silently supplied starting diagram. [Sources: [B comparison report](comparison-b/README.md), [proof frozen before follow-up](comparison-b/02-structural-proof-before-followup.md), [48 completions](comparison-b/derived-initial-completions.json), [verifier](comparison-b/verify.py).]

### Exact information equivalence

If \(D\) is the partial function of acquired native records, the ordinary tables \(T(D)\) and \(D\) determine each other exactly. A graphical slice is a selected row or column, with the same native labels. Given the view/order/card/trace metadata, the complete graphical state can be reconstructed from the tables without acquiring anything. A single image may print fewer records than the saved state retains; this is not an assertion that one PNG and a complete table have identical perceptual effects.

The design decision changes what is already implemented: comparison, consistent reordering and explicit identity tracing are ready actions when the instrument is handed over. Where table indexing already supports the same comparison, the table receives equal credit. The blank workspace permits further construction in both routes. The formal translation and its limits are proved in [the design note](DESIGN-AND-EQUIVALENCE.md).

## 6. What transferred, and where the advice stops

The advice was put at risk before source selection. The independent custodian selected quotient-polynomial arithmetic and a matrix-unit semigroup from different definitions; both first instantiated sources were retained. A separate B designer, without A's inquiry or result, implemented the same arity-based comparison and reuse requirements using different marks and a different initial allocation. Its fresh reader chose and completed the factorization inquiry. That supplies the requested second application, including a different author and independent source selection.

The transferable instruction is concrete: preserve native identity and ordered arguments; expose the independently variable choices; make aligned comparisons, complete record reuse and literal tests ready before question selection; and distinguish observation, deduction and annotation. A familiar table is sufficient when it already supplies those operations. A question-specific depiction may become useful after the reader introduces an appropriate mathematical convention.

Two limits delimit what the instrument can establish or select. First, if two lawful native models agree on every acquired record, any drawing computed from those records gives the same literal evidence in both. A property on which the models differ requires a distinguishing observation or an additional assumption. B's 48 completions instantiate this limitation. Second, native symmetry can prevent a privileged target-free anchor: for eight names with \(f(x,y)=x\), every permutation is an automorphism. No single-name selection can respect every renaming, since a permutation can move whichever name is selected. An author must then disclose a nominal choice, offer all anchors, or rely on genuinely supplied additional structure. [Proofs: [design and equivalence note](DESIGN-AND-EQUIVALENCE.md).]

The two successful encounters do not prove that every source, initial batch or label order within the numerical scope yields a consequential question under 256 requests. They do not generalize the construction to continuous coordinates, approximate observations, absent evaluators or a theory of interestingness. These are limits of the claim, not uncompleted steps in these two encounters.

## 7. Cues, failures, corrections and costs

### Selection and recognition

The source author recorded informal alternatives before generating any table, then retained the first two instantiated choices. It anticipated field arithmetic for A and matrix-unit composition for B. The original source constructions were

\[
\mathbf F_3[t]/(t^2+1),\qquad
\{0\}\cup\{E_{ij}:1\le i,j\le3\}.
\]

A's natural name a_(3b+a) denotes \(a+bt\); B's row-major names begin with zero and \(E_{11}\). These deterministic enumerations are real cues. The coordinator recognized A's field laws and privately considered the matrix-unit possibility for B; those prospective classifications were not supplied as questions to the readers. Both readers explicitly disclosed specialist recognition before their chosen inquiry. No external mathematical lookup or private native construction was reported during the encounters. These are recorded access attestations, not a claim that prior learned mathematical knowledge was erased. [Sources: [construction notes](custodian/construction-notes.md), [selection chronology](custodian/selection-chronology.jsonl), [coordinator account](evidence/COORDINATOR-ACCESS.md), reader histories.]

The source-selection narrative incorrectly calls the affine transformation monoid on three field elements six-element. There are nine affine maps \(x\mapsto ax+b\), and six are bijective. That rejected candidate was never instantiated. The correction is recorded here; the historical selection file is preserved unchanged, and neither retained source nor any mathematical result depends on the mistaken count.

### Actual failures and post-encounter changes

There were no failed native predictions or invalid investigative requests. The A reader retained the two rejected additive candidates with exact counterexamples. B's reader retained all redundant checks. A's copied-card captions could extend beyond their borders; the native ordered expressions and results remained readable. B's `export-copies` command exported and logged records but did not produce the frame promised by a broad sentence in the guide. The reader used the already delivered `render` command. Neither issue required a new decisive graphical capability.

Both defects are resolved for further use in [the post-encounter release](release/README.md). A's complete revised executable wraps complete captions and adjusts card height. A separate check preserved all 558 native row groups across the 27 states and checked actual rendered text bounds for a long-caption fixture. B's executable is unchanged; its corrected guide states the export/render distinction. Original tools, instructions and all historical figures remain unchanged. The corrected A figures are explicitly later redraws and receive no historical trial credit. [Sources: [change record](release/CHANGE-RECORD.json), [layout verification](release/LAYOUT-VERIFICATION.json).]

The B comparator's first schema read also displayed A's public schema. It reported using B only and acquired no A cells. Its first attempt to read a contract used a wrong local path and failed; it then read the supplied parent path. These deviations are retained in its pretest and report. They are not hidden as a pristine isolation claim.

The coordinator's B release note also named two nonexistent plain-role ledger filenames. The evaluator actually names each ledger by SHA-256 of its role. The [corrected ledger index](evidence/ledger-index.json) gives the existing paths and file hashes; the independent audit verified those actual files. The historical note is preserved as written.

### Accounted resources

| Role | Initial requests | Later requests | Total charged | Remaining of 256 | Repeats / invalid native requests |
|---|---:|---:|---:|---:|---:|
| Graphical A | 36 | 3 | 39 | 217 | 0 / 0 |
| Table A | 36 | 0 | 36 | 220 | 0 / 0 |
| Graphical B | 36 | 8 | 44 | 212 | 0 / 0 |
| Table B | 36 | 4 | 40 | 216 | 0 / 0 |

The four roles submitted 159 investigative requests in total. Source construction separately generated 262 native cells. Its interface validation made 258 attempts under a separate custodian validation role: 256 charged submissions and two denied over-limit attempts, including deliberate malformed/invalid tests, with three successful literal records covering two distinct cells. Those are construction costs, not free investigative observations. Figure rendering, symbolic proof, model enumeration and native audit are separate work; no total cognitive-effort or runtime bound is inferred from request counts. [Source costs: [construction report](custodian/costs-and-completion.json); investigative counts: sealed native ledgers and independent audits.]

## 8. Request closure

| Requirement from the attached request | Completed evidence |
|---|---|
| Derive marks and changes of view before a target conjecture | Frozen arity/identity method; two author rationales; no source-specific task menu |
| Put a working instrument in another mathematician's hands before question choice | Frozen code and guides, initial pixel hashes, handoff seals, two fresh-reader invitations |
| Follow that reader's own consequential inquiry | A symmetry classification; B factorization, ideals and congruences; actual state histories |
| Use a delivered action to test a distinction | A aligned views/reorder/cards and additive tests; B compared both argument positions, changed anchors, copied a record, followed identity and acquired a cell |
| Preserve live possibilities, predictions and disconfirming evidence | Pre-test annotations and request records; exact B alternatives; explicit separation of proof uncertainty from model ambiguity |
| Check independently against the subject | Committed native tables, separate audit implementations, all-cell agreement and exhaustive finite checks |
| Distinguish author work from reader additions | Delivered controls versus reader power maps, coordinates, factorization, proofs and verification programs; no new reader renderer |
| Put transfer advice at risk on independently selected material | Pre-source method, independent custodian, different source definitions, separate B designer and reader |
| Compare strong symbolism, blank workspace and ordinary/familiar depictions | Two unrestricted table encounters; exact evidence translation; equal affordances and stronger symbolic deductions acknowledged |
| Retain cues, failures and redesign | Source anticipation, natural orders, specialist recognition, access deviation, caption/export defects and separately dated corrections |

These requested investigations and their checks are complete. The bounded conclusion is that an author can supply native comparison operations early enough for another investigator to originate and finish a consequential inquiry. The reader still supplies mathematical judgment, and the ordinary table can afford the same inquiry.

## 9. Artifacts and reproduction

Start with `Q184-04-reader.html` to inspect the exact initial pictures and the retained state sequences. It also presents the original operating instructions before the inquiry results. It is a post-encounter review interface; the programs and commands documented in the original guides are the working instruments actually used.

The package supplies all source definitions, evaluator code, frozen tools, original and corrected figures, invitations, predictions, native responses and ledgers, complete proofs, comparison programs and independent audits. Python 3 and Inkscape reproduce the figures; mathematical checks use the Python standard library. No network or new native requests are needed for verification.

From the unpacked `q184v4` directory, run:

```sh
python3 review/native_audit.py
python3 release/verify_layout.py
python3 reproduce.py
```

The first command checks the native mathematics and evidence against the committed source data. The second checks the actual caption correction. The third runs the encounter verifiers in a temporary copy and replays the original figures, preserving the sealed history. Its retained machine-readable outcome is `PORTABLE-REPLAY.json`. Full proof details remain in the individual reader and comparison reports; the principal audit conclusions are in [handoff audit](review/HANDOFF-AUDIT.md), [native audit](review/NATIVE-AUDIT.md) and [source provenance audit](review/SOURCE-PROVENANCE-AUDIT.md).

The retained full reproduction passed: **27 A states and 26 B frames, with all 106 original SVG/PNG files byte-identical**, all encounter proof checks successful, all five copied native ledgers unchanged, and all 427 original sealed-history/ledger files unchanged. The independent audit rebuilt all 262 native cells and verified the 422 sealed encounter-file hashes. These are reproducibility and integrity results, not measurements of discovery performance.
