# First reading: Q187-02

## Scope and provenance

This is an independent **software-agent reader trial**, not a human perception trial. I read only `../designer/reader.html` and its two visible inline SVG figures. I did not open the answer sheet, native source file, discovery data, proposal, private files, derivation code, checker code, or checker output. The initial HTML dump also exposed truncated markup for alternative figures embedded in that permitted reader; I did not use those alternatives to answer any question.

No local interactive browser was available among callable tools. I extracted the two literal inline SVGs, rendered them with `/usr/bin/inkscape`, and inspected `visible-figure-1.png` and `visible-figure-2.png`. The figures were read at enlarged raster sizes. Browser layout, dropdown behavior, printed size, and human reading speed are unmeasured.

`first_reading.py` is the complete arithmetic script. Its finite tables are literal transcriptions of the displayed data. It does not import any project module or hidden answer data. The script writes the initial answer JSON, this account, and a SHA256/UTC seal before any answer comparison.

## Relations actually used

- Q1: D1's native mode-to-destination entries and original release entries. The q graph cannot determine exact mode identity, and its legend explicitly directs this question to D1.
- Q2: page 2's dictionary sends M01 and M05 to the same q0 identifier. The panel named by a command defines one destination q identifier for each source q identifier. The circle's release label applies to every listed native member.
- Q3: page 2 sends M01 to q0 and M04 to q3. Both circles show release 1. The index panel gives q0 to q5 and q3 to q2, whose releases are 1 and 0. The displayed kappa strings independently advertise this distinction, but I used the arrows and circle labels for the answer.
- Q4: I followed the exchange panel, relocated the same q identifier in the reverse panel, and compared its endpoint with the index panel's endpoint. I read releases at those q identifiers, then used another panel transition for the continuation. Repeated q labels denote identity across panels, not distinct states.
- Changed rule: I used default F18's exact mode labels at row/column intersections, the patched release printed in every cell, D1's exact native-to-coordinate dictionary, and the separate row/column command tables. Both destinations are evaluated from the old coordinates. Equal row values or equal column values alone are not treated as predictive equivalence.
- General conventions: commands execute left to right; the empty word is allowed; a trace reads before the first command and after each command. For an all-word statement, deterministic transitions preserve equality of the relevant q identifier. For the patched model, finite ordered-pair breadth-first search gives shortest distinguishing words. A repeated ordered pair can be pruned because every subsequent suffix has the same two readings as at its first visit.

## First answers

### Q1

Final exact mode: **M02**.

Mode path: `M17 -> M18 -> M20 -> M06 -> M15 -> M21 -> M02`.

Release trace, including the initial reading: **[0, 1, 0, 0, 1, 1, 0]**.

This answer uses the original release law. In particular, M02 has original release 0.

### Q2

**Yes.** M01 and M05 both map to q0. For the empty word their releases agree. If their q identifiers agree after a prefix, applying the same next command gives the same destination q identifier and hence the same release. Induction covers every finite word. There is no distinguishing word under the original law.

### Q3

**No.** A shortest distinguishing word is **index**. From M01, q0 goes to q5 with release 1. From M04, q3 goes to q2 with release 0. The empty word gives 1 in both starts, so length 1 is minimal. Reverse is another one-command witness visible in the graph; the recorded answer chooses index.

### Q4

**Immediate release agrees for every start. Continuation equivalence fails.** The complete six-class calculation is:

| Starting class | Example native start | P final class | Q final class | Immediate release (P, Q) | Shortest continuation | Release after continuation (P, Q) |
|---|---|---|---|---|---|---|
| q0 | M01 | q3 | q5 | 1, 1 | exchange | 0, 1 |
| q1 | M02 | q2 | q4 | 0, 0 | exchange | 1, 0 |
| q2 | M03 | q0 | q3 | 1, 1 | index | 1, 0 |
| q3 | M04 | q1 | q2 | 0, 0 | index | 0, 1 |
| q4 | M06 | q5 | q0 | 1, 1 | index | 0, 1 |
| q5 | M08 | q4 | q1 | 0, 0 | index | 1, 0 |

In particular, start **M01** and append **exchange**. P ends at q3 and Q at q5, both reading 1; exchange then reaches q1 and q5, reading **0 and 1**. A zero-length continuation does not distinguish them, so this one-command continuation is shortest for M01. Every class has such a one-command witness in the table; each native start is assigned to exactly one of these six classes by the displayed dictionary.

### Changed rule

For M01 versus M05, **no**: a shortest word is **index exchange index**, length **3**, with final readings **[1, 0]** in that start order.

- M01 path: `M01 -> M15 -> M21 -> M02`; releases `[1, 1, 1, 1]`.
- M05 path: `M05 -> M14 -> M08 -> M10`; releases `[1, 1, 1, 0]`.

For M01 versus M04, **no**: a shortest word is **index**, length **1**, ending at **['M15', 'M03']** with readings **[1, 0]** in that start order. Their initial readings are both 1, establishing one-command minimality.

There are **0 distinct equivalent starting-mode pairs**. The script found a distinguishing word for **276 of 276** unordered pairs. Each pair's word, coordinate endpoints, exact mode endpoints, and releases is recorded in the sealed answer JSON. The shortest-length histogram is `{0: 143, 1: 101, 2: 23, 3: 8, 4: 1}`.

Independent finite refinement of the same transcribed product data gives the following numbers of classes when equality is required for words of bounded length:

| Maximum word length | Number of classes |
|---|---|
| 0 | 2 |
| 1 | 8 |
| 2 | 17 |
| 3 | 23 |
| 4 | 24 |

This is an arithmetic derivation from the displayed product, not a comparison with the project's checker or answer sheet. It is not an inference from the fact that grid intersections denote exact modes: exact mode inequality alone would not imply a distinguishing reading.

## Obstacles and legend assessment

1. The first raw HTML printout was truncated because the reader embeds 34 alternative SVG strings in its script. I then extracted readable text with scripts/styles/SVG markup omitted and rendered the two visible inline SVGs separately. This did not prevent answering any question.
2. BeautifulSoup was absent. Standard-library HTMLParser provided the permitted document text. Inkscape emitted library-wrapper warnings but produced both readable raster figures.
3. I did not use an interactive browser, so I cannot assess the HTML's clipping, page boundaries, dropdown navigation, or the legibility of text at native printed size.
4. The original diagram's two-headed segments and loops were visually legible after rendering. The exact legend states both directions for a two-headed segment, identity of repeated q labels, and no semantic meaning for distance. I encountered no unresolved ambiguity in those conventions.
5. The native table orders commands as index/exchange/reverse; the product tables print exchange/index/reverse. I followed the named headings and transcribed named maps to avoid positional confusion. The coordinate update instruction unambiguously requires both old coordinates.
6. The product cells state exact mode and patched release. The bold M02 label clearly marks the altered entry. The R14/R21 relation names and alternative-factor catalogue were not needed for the native answers; I used only default F18.
7. The displayed figures support individual transition lookup. The global patched all-pairs conclusion required a finite arithmetic procedure; I did not claim that it was directly perceptible from the grid.

## Confidence and remaining inability

Confidence is **high** for Q1-Q4 and the changed-rule answers, conditional on the reader's declared correspondence between its diagrams and native specification. All questions received definite first answers. I did not verify that declared correspondence against hidden project data, and I have no human-perception measurement. This record must not be promoted to human-usability evidence.

## Seal

`FIRST-ANSWERS.seal` records the initial JSON's SHA256 and UTC timestamp. The seal is created immediately after writing these files. No answer-sheet or checker comparison precedes it, and the script refuses to replace any existing first-reading output.
