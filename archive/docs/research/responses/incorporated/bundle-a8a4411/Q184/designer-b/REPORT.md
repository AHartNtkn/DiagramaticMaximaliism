# Designer B: a paired-result compression that fails as a quotient

## Result

Source B has sixteen native labels and two binary operations with the declared lattice identities. The figure-led investigation chose the function

`s(y) = (meet(b01,y), join(b01,y))`

after a revised literal sheet showed distinct labels with matching results in both operation panels. It asked whether equality of these ordered pairs permits using the pairs in place of native labels for subsequent meet and join computations. The provisional prediction failed. The native labels b02 and b03 have equal pairs, but replacing one by the other in either a meet or a join context changes the resulting pair.

The resulting boundary is exact: s compresses the b01 row into ten distinct ordered pairs, but those pairs do not define a quotient of the native operations by representative substitution. A five-label closed sublattice gives a concrete distributivity failure. The proof uses 58 distinct native cells, with one additional repeated cell used in the explicit reader-resource control, for 59 requested cells total. The complete private source table and its generation rationale were never inspected by this designer.

All claims below have complete executable checks in `verify_all.py`, and every queried value is preserved in `native_ledger.jsonl`. Mathematical proofs are supplied rather than relying on the visual form alone.

## The initial figure came before the question

Only the schema, native names, declared laws and public query interface were read first. The laws were recognized as lattice axioms, and that recognition was disclosed before native values were requested. The alphabetical identifiers were treated as names; their order supplied coordinates but no algebraic order.

The input-only batch rule selected each operation's first half of lexicographic argument tuples, traversed those lists round-robin in operation-name order, and stopped at 24 cells. Thus it queried join and meet at `(b00,b00)` through `(b00,b11)`. `prepare_initial.py` wrote the input rule and exact requests before calling the literal query CLI, rendered its replies without printing their values, and saved the initial sheet, records and hashes. Its hashes were computed after rendering, before the first view; they are not a cryptographic pre-query commitment of the renderer. The exact procedural sequence and this limitation are stated in `REVISION_LOG.md`.

The designer then stopped. Root provided `initial.png`, its legend and native meanings to a separate reader before disclosing the designer's question. The reader's findings stayed unavailable to this designer. After root authorization, the designer's first substantive value inspection was the PNG.

The first visible observation was narrow: the meet rings all printed b00 in one column, while the join rings repeated their R argument labels. The uninspected remainder of the b00 coverage row prompted a question about the other four right arguments. A standard chain with b00 least and a different chain with b12 below b00 both respected the laws and the 24 inspected cells. They disagreed on `meet(b00,b12)`. Four frozen meet predictions returned b00, completing the least-element claim by absorption.

That first completion question did not provide a substantive distinction among the remaining labels. It was retained as a limited stage rather than described retrospectively as the final discovery.

## The material revision that selected the main question

The next working move copied the two-panel literal layout, changed its fixed left argument to b01, and queried both operations at the fourteen as-yet-unqueried right arguments b02 through b15. Its first values were again inspected through a PNG. This was 28 exploratory requests, bringing the total to 56.

The revised page displayed exact repeated pairs. In the b02 and b03 rows, join returned b04 and meet returned b00. Corresponding duplicates appeared for b05/b06, b08/b11, and b09/b10/b12/b13. The aligned native rows made those paired matches available by direct label comparison. The sheet's first coverage grid incorrectly marked records absent from that page as uninspected; that failed layout is preserved, and a corrected version explicitly marks earlier queried cells. No native row changed.

The designer chose the ordered pair s and the proposed equivalence `y ~ z` iff `s(y)=s(z)`. These are inventions made after inspection, not features silently computed by the initial renderer. The construction question asks whether the induced operations

`s(y) ⋏ s(z) := s(meet(y,z))`

`s(y) ⋎ s(z) := s(join(y,z))`

are independent of the chosen native representatives y and z. It does not presuppose coordinatewise operations on B × B. Checking replacement in one argument suffices for both arguments because the native operations are commutative; successive replacements then cover a change of both representatives.

The next page copied the b02/b03 literal records, displayed their equal ordered pairs, and put a blank native meet context next to the idempotent record `meet(b02,b02)=b02`. Replacing the first argument by b03 created an exact test. That working page was saved, viewed and hashed before the new native test was requested.

## Two complete live continuations and a failed prediction

Two independent sixteen-label continuation tables agree with every one of the 56 inspected cells. Both use the upper chain

`b01 < b04 < b07 < b14 < b15`

and b00 as least. The other labels are grouped beneath the indicated upper label:

| Native labels | Assigned upper label |
|---|---|
| b02, b03 | b04 |
| b05, b06 | b07 |
| b08, b11 | b14 |
| b09, b10, b12, b13 | b15 |

The chain-branch continuation orders each row's native labels as a chain. The fork-branch continuation leaves distinct labels in each row incomparable. There are no additional generating order pairs beyond those specified and the least-element pairs; transitive closure defines the orders. `signature_continuations.py` derives each pair's unique greatest lower bound and least upper bound, then exhaustively checks all declared identities and inspected native records. Each model passes 9,304 law/evidence assertions.

In the chain-branch model, all 1,088 equality-of-signature context checks pass. In the fork-branch model, 72 of those checks fail. Thus the stronger use of the paired data was genuinely undecided by the inspected records, even after the declared laws were applied.

The frozen prediction was that both `meet(b02,b03)` and `join(b02,b03)` would belong to `{b02,b03}`. This states a concrete output set without pretending that nominal identifier order decides the direction. It was an uncertain attempt to merge the first matching pair, not a logical consequence of visual repetition. The chain continuation returns b02 and b03; the fork continuation returns b00 and b04. The native source returned b00 and b04. Both predictions failed, and the failure is retained in `PREDICTION_02.json` and `TEST_02_RESULT.md`.

## Exact proof and scope

The native row gives `s(b02)=(b00,b04)=s(b03)`. Idempotence gives `meet(b02,b02)=b02`; the native probe and commutativity give `meet(b03,b02)=b00`. Their output pairs are respectively `(b00,b04)` and `(b00,b01)`. Because b04 and b01 are distinct identifiers, equal input pairs do not determine an output pair. Therefore the induced meet is not well-defined.

Likewise `join(b02,b02)=b02`, while the probe gives `join(b03,b02)=b04`. Their output pairs are `(b00,b04)` and `(b01,b04)`. This proves the induced join is not well-defined. No full-table search is needed for either counterexample.

The five labels b00, b01, b02, b03 and b04 are closed under both operations. Every distinct pair among b01, b02 and b03 has meet b00 and join b04; the six relevant entries were queried. The b00 identities were established in the first stage. Absorption determines operations between b04 and each middle label, and idempotence handles equal arguments. `verify_all.py` derives and checks all fifty operation values on this five-label set. The final order picture is a depiction of that proved relation, not an initial discovery procedure or a claim that these are every native element below b04.

One explicit failure is

`meet(b01,join(b02,b03)) = b01`

while

`join(meet(b01,b02),meet(b01,b03)) = b00`.

The labels are distinct. During preparation of the live explanations, the designer also recognized that a collision of s already rules out distributivity: under meet-over-join distributivity, `y = join(meet(y,b01),meet(y,z))` and `z = join(meet(z,b01),meet(z,y))` follow from equal join coordinates; equal meet coordinates make these right sides equal. The later probes are therefore credited with resolving quotient validity and producing the displayed simple witness, not with first establishing existential nondistributivity.

## Completed change of reader resource

The control removes the two loose cross-label probe records from what a reader may retain. The reader still has all 56 fixed-anchor records, distinct identifiers and the declared laws. Under that exact reduced resource, the complete chain and fork continuations agree with every retained native fact and disagree on quotient validity. This is a concrete loss of warrant for the inquiry; it is not a general statement about visual illusions.

The distinguishing extra observation is `meet(b02,b03)`. It was requested again under the same role and returned b00. This repeated evaluator request counts as cell 59. Combining it with the retained idempotence and signature facts restores the failed-meet-quotient proof. The before/after control pages display that restoration. The designer already knew the historical result, so this is explicitly an evidence-removal control, not a fresh blind trial or another prediction success.

## Designer choices, reader costs and limits

The designer selected the round-robin allocation, nominal column layout, side-by-side operation panels, follow-up anchor b01, ordered-pair function s, proposed quotient use, first duplicate pair, context test, two continuation constructions, and evidence-removal control. These decisions were not prescribed as targets by the frozen method. Familiar lattice ideas—order from meet, least elements, finite chains, distributivity and representative independence for quotient operations—were recognized resources. Their necessary claims are derived here or verified exhaustively in the supplied code.

The initial reader need only compare printed identifiers, row alignment and result marks. Later steps add the ordered-pair convention, elementary equational substitution, a quantified representative-independence condition, and the finite-order construction used to justify the two lawful alternatives. Proof and model construction are additional mathematical work. They are not free consequences of looking at the sheet.

The figures participate by exposing repeated paired results, allowing literal records to be copied into a context test, preserving the failed prediction, and distinguishing direct queried records from omitted or deduced values. The same native facts can be read from a symbolic table. No necessity of drawing, superiority over a symbolic investigator, automatic invention algorithm, or general runtime bound is claimed. Independent symbolic and reader comparisons are separate root-managed phases and were not consulted by this designer.

## Reproduction and accounting

`WORKING_MOVES.md` supplies the actual sheet operations and exact replay commands. `replay.py` rebuilds all eight SVG/PNG stages from saved records without new native requests or ledger changes. `verify_all.py` checks the mathematical claims, all four lawful continuation tables, frozen artifact hashes and prediction-before-query ledger timestamps. The original initial renderer remains unchanged; the historical first second-sheet renderer was recovered byte-for-byte after its correction, with the recovery explicitly labelled.

`ACCOUNTING.json` separates the 59 native requests, 58 distinct cells, cached-record processing, constructed-model assertions, replay verification and unmeasured design/proof effort. Source generation, the independent reader, the symbolic comparison and root review are separate phases. The source evaluator's summed cell-evaluation times are not reported as an aggregate invention runtime.
