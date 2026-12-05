# Independent native audit of the two completed A encounters

## Decision

**The A mathematical results, complete-table deductions, native acquisition counts, seals, and retained state chronology pass.** The committed table has exactly 48 addition automorphisms, four multiplication automorphisms, and two permutations preserving both operations. The two investigators' derived operation tables agree with every committed native cell. The initial 36 cells already force all 162 cells under the public laws. The graphical reader's three later requests are corroborating checks, which the reader explicitly acknowledges before making them. [Independent code](verify_a_independently.py); [machine results](a-independent-results.json); [reader state 014](../reader-a/work/states/014/state.json); [comparison reconstruction proof](../comparison-a/REPORT.md).

This is a completed independent proof/computation inquiry. It is not an experiment that selects between distinct field tables consistent with the initial evidence. The relevant distinction is between actual multiplication-preserving permutations, only some of which preserve addition. The supplied comparison, reordering, copying, and tracing actions helped the reader inspect the initial equal-name chains and the relation between a square and two additions. The reader supplied the algebra and symmetry classification. No new renderer or decisive graphical convention was introduced during the encounter. The separate handoff audit assesses that design attribution in detail. [Reader result](../reader-a/RESULT.md); [reader retained chronology](../reader-a/CHRONOLOGY.md).

No native evaluator, investigator verifier, source constructor, or transport validator was executed by this audit. No historical file was changed. The A audit was begun only after [the completed A encounters were sealed and released](../evidence/a-encounters-sealed.json).

## Independent verification

Run the complete audit from any working directory:

```sh
python /workspace/scratch/9c08d122ac26/q184v4/review/native_audit.py
```

For A alone, run [verify_a_independently.py](verify_a_independently.py). It imports no investigator code and writes only [a-independent-results.json](a-independent-results.json).

| Check | Independent result |
|---|---|
| Historical integrity | All 226 A sealed artifact hashes agree. |
| Native identity | `custodian/native-A.json` matches committed SHA-256 `a9176b1012fbc23405d3b3cf2c8c601b58c36ed6c85899242d65c7ed8d557768`. |
| Initial matching | The reader and comparison initial request files are byte-identical; their 36 literal responses are also byte-identical. |
| Native laws | Both commutative/associative operations, the additive and multiplicative identities/inverses, distributivity, and characteristic three pass. Each ternary law is checked on all 729 ordered triples. |
| Reconstruction | All 162 cells reconstructed from the initial records alone equal the native table. Both investigators' complete tables equal that reconstruction. |
| Native symmetry enumeration | All 362,880 permutations examined without assuming zero is fixed: 48 preserve sum, four preserve product, two preserve both. |
| Exact symmetry lists | Every reported native permutation and every retained failed additive pair agrees with independent computation. |
| Historical states | All 27 frame manifests, event prefixes, evidence prefixes, state transitions, and result-to-argument trace identities pass. |
| Query order | Each prediction and pre-query evidence digest precedes its recorded ledger submission and resulting figure state. |
| Existing pixel replay evidence | All 54 retained replay SVG/PNG files equal their original historical files byte for byte. This audit compares those bytes; it does not rerun the A renderer. |

The reader's first offline run reports 26 frame manifests because it ran before the conclusion created state 026. There are 27 states indexed 000–026 after completion. The retained count is internally consistent; it is not an off-by-one failure. [First reader result](../reader-a/offline-result.json); [reader final state](../reader-a/work/state.json); [independent history checks](a-independent-results.json).

## Why the initial evidence uniquely determines both operations

The two independent reports give valid uniqueness arguments. The following version also explains the independent reconstruction code. It uses the declared laws and initially acquired records; it does not infer coordinates from native-name suffixes. [Public schema](../sources/schema.json); [initial literal records](../instrument-a/initial-records.jsonl).

The complete initial `sum(a0,x)=x` row proves that `a0` is the additive neutral element. Write it as `0` and put `g=a4`. Since native `a4` and `a0` are distinct, `g≠0`. The acquired `product(a4,a1)=a4`, together with the supplied nonzero inverse law, proves that `a1` is the multiplicative unit, denoted `1`.

The acquired multiplier function `M(x)=product(a4,x)` gives the exact orbit

`a1, a4, a6, a7, a2, a8, a3, a5, a1`.

The first eight names are distinct and exhaust the nonzero names. Thus they identify `g^i` for `0≤i<8`; every nonzero product is forced by exponent addition modulo eight. Distributivity and additive cancellation force multiplication by zero to be zero.

Let `T(x)=sum(a4,x)`, another complete initially acquired row. For each nonzero `x` there is a unique `k` modulo eight with `x=M^k(g)`. The supplied distributive law then forces

\[
x+y=M^k\bigl(T(M^{-k}(y))\bigr).
\]

For `x=0`, the result is `y`. Every function on the right is a composition of known row functions. Hence any two labeled algebras satisfying the laws and initial records must agree on every sum and product. This is an upper-bound argument proving uniqueness, not just a check that one generated table happens to fit the records.

The independent script constructs both tables with these formulas before comparing them to the private native data. The reader's three later values—`sum(a7,a1)=a8`, `sum(a8,a1)=a6`, and `sum(a5,a1)=a3`—are therefore already entailed by the initial evidence. Their acquisition adds direct literal observations, but leaves the number of compatible complete labeled tables at one. [Independent reconstruction result](a-independent-results.json).

Both reports also correctly derive a coordinate notation `c+d g` over residues modulo three, with `g²=1+2g`. The displayed sum chain `g+1=a5`, `g+a5=a6`, and product equality `g²=a6` justify that relation. Their coordinate formula is correct:

\[
(c+dg)(e+fg)=(ce+df)+(cf+de+2df)g.
\]

The coordinate chart and polynomial interpretation are reader/investigator mathematics. The author supplied the literal comparisons and exact-name trace actions used to inspect their premises. [Reader proof](../reader-a/RESULT.md); [comparison proof](../comparison-a/REPORT.md).

## Symmetry classification and mathematical payoff

For addition, a permutation preserving sums is fixed by the images of `1` and `g`. The first image can be any of eight nonzero elements. The second must avoid `0`, the first image, and its additive negative, leaving six choices. Conversely each such ordered pair yields an additive bijection because the nine coefficient pairs remain distinct. Thus the count is `8·6=48`. The comparison proves this directly; the independent native enumeration agrees.

A multiplication-preserving permutation fixes zero and one. On the eight nonzero names it is determined by `g↦g^k`. Exactly `k=1,3,5,7` give bijections modulo eight, and each preserves multiplication. Cubing (`k=3`) also preserves addition because the binomial mixed terms vanish in characteristic three. The identity (`k=1`) preserves both operations. The other two fail at the already acquired pair `(a4,a1)`:

| Product symmetry | Image of `sum(a4,a1)` | Sum of the images | Consequence |
|---|---|---|---|
| `k=5` | a7 | a6 | Not additive. |
| `k=7` | a4 | a3 | Not additive. |

Each rejected map fails exactly 48 of the 81 ordered additive cells. The exact full arithmetic symmetries are the identity and `(a3 a6)(a4 a7)(a5 a8)`, fixing `a0,a1,a2`. Both the proofs and the independent exhaustive enumeration establish completeness. [Comparison symmetry proof](../comparison-a/REPORT.md); [reader candidate proof](../reader-a/RESULT.md); [independent automorphism results](a-independent-results.json).

The mathematical payoff is a precise boundary: the product cycle determines multiplication and has four automorphisms, while only two preserve addition. The reader retains both rejected candidate maps with complete native counterexamples. A passing single additive pair for cubing is correctly distinguished from the general additivity proof.

## Chronology and supplied action contribution

The author freeze is recorded at 18:29:16.064 UTC, before initial acquisition and the delivery seal at 18:29:16.412. The reader handoff is at 18:33:11. The original initial image is an exact copied delivery artifact, not a later redraw credited as the initial encounter. Its four anchored panels expose complete product/sum rows at `a0` and `a4`. [Author freeze](../instrument-a/PREQUERY-FREEZE.json); [delivery seal](../instrument-a/DELIVERY-SEAL.json); [handoff](../evidence/a-handoff.json); [initial image](../reader-a/work/states/000/figure.png).

The reader records observation and prior recognition at 18:34:12 and selects the symmetry question with the four-versus-two prediction at 18:34:41. It then selects the two `a4` panels, applies the same cycle order to their rows and result columns, copies product and sum records, and traces result-name equality. State 013 at 18:35:00 preserves the product-square premise and the two-addition chain. State 014 at 18:35:34 explicitly records the derived arithmetic and states that subsequent native values are already entailed. State 015 at 18:35:35 records the three exact predictions; native submissions occur at 18:35:52, 18:36:04, and 18:36:08. The final offline prediction precedes the result at 18:38:35 and conclusion at 18:39:06. The independent checker validates that order against snapshots, before-query digests, and actual ledger entries. [Reader chronology](../reader-a/CHRONOLOGY.md); [machine chronology](a-independent-results.json).

The relevant supplied graphical contribution occurs before the complete derivation: coordinated row ordering and exact record traces expose the native-name relations used to obtain `g²=1+2g`. Later copied unknown contexts and acquired responses make the concrete counterexamples inspectable. They do not create new logical ambiguity. The late state-025 trace from a result `a8` to an argument `a8` is correctly described as an identity check, not a theorem or a cause of the earlier inquiry. [States 013–015 and 025–026](../reader-a/work/state.json).

The comparison separately preserves its ordinary tables, manual orbit observation, recognition, frozen inquiry, program hash, and first run. Its pretest is recorded at 18:38:08, program pre-run record at 18:39:27, and first result at 18:39:30. The recorded pretest/program hashes match current sealed bytes, and the retained first result equals the final check-result file. It requests no cell after its initial 36. The proof using conjugate translations establishes why that is sufficient. [Comparison chronology](../comparison-a/chronology.md); [pretest](../comparison-a/pretest.md); [first result](../comparison-a/first-run-results.json).

First-pixel inspection and absence of outside reads remain procedural attestations; the hashes and local timestamps verify artifact consistency, not enforced isolation. The reader's `CHRONOLOGY.md` explicitly describes itself as a retrospective index of contemporaneous states. It should retain that description.

## Accounting, limitations, and completion claim

The actual ledgers are [reader A](../custodian/ledgers/4718a767fffe9f6aaf5ff049a5678e97900947d436280b105ad18789e0bdd30e.jsonl) and [comparison A](../custodian/ledgers/8c0039d34dbb0df5d791016dd0abbf8db2bcb798a45fa3010a5bda0576e76a49.jsonl). Every entry and previous-entry hash, exact request/response hash, source-table hash, invocation, and returned quota count checks. Reader A has `36+1+1+1=39` successful distinct requests, leaving 217. Comparison A has 36, leaving 220. Neither role ledger records a repeat, native error, B request, or unaccounted submission. [Independent ledger results](a-independent-results.json).

The long card captions in historical state 019 and later overflow their allocated card widths. The reader records the defect in state 024 without changing the renderer. Native operation/argument/result text remains available. This is a nonessential presentation defect; a later corrected renderer must remain a separately labeled release version. The historical original and its hashes must remain intact. [Reader limitation record](../reader-a/work/states/024/state.json); [frozen renderer](../instrument-a/diagram.py).

The ordinary-table comparison already permits identical-name lookup, row-to-column following, and aligned inspection of the two `a4` rows. It completes an equally substantive arithmetic/symmetry inquiry with no later native requests. The record therefore supports no query-efficiency advantage for the graphical encounter. It does support successful use of delivered comparison and tracing actions by a distinct reader who chooses the mathematical inquiry and supplies the proof. No native or mathematical blocker remains within that scope. Source anticipation, label-order dependence, candidate-triage error, and measured-cost limits are reported separately in [SOURCE-PROVENANCE-AUDIT.md](SOURCE-PROVENANCE-AUDIT.md).
