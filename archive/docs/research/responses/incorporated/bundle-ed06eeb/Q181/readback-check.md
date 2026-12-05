# Independent AI readback check

The reader began with no producer conversation and was instructed to inspect
only `Q181-reader.html` and its five corresponding PNG figures. It reported
that it did not inspect the producer code or report. This checks whether the
material suffices to recover native conclusions; it does not measure human
comprehension or establish a timing advantage.

## Recovered assignments

Tuples give reference-job names in the stated worker order.

| Panel | Feasible assignments | Fixed workers |
|---|---|---|
| A | (1,2,3); (2,3,1) | none |
| B | (1,2,3); (2,1,3) | 3 |
| C | (1,2,3,4,5); (2,3,1,4,5); (1,2,4,5,3) | none |
| D | (P,K,R,M,T); (K,R,P,M,T); (P,K,M,T,R) | none |

The reader recovered the other workers forced by each possible change:

- A: 1 forces 2,3; 2 forces 1,3; 3 forces 1,2.
- B: 1 forces 2; 2 forces 1.
- C: 1 forces 2,3; 2 forces 1,3; 3 forces no particular other worker;
  4 forces 3,5; 5 forces 3,4.
- D: the corresponding renamed sets.

It explicitly distinguished the disjunction at 3/R from individual forcing:
one of the two adjoining pairs must change, although neither pair is forced
across every alternative. Completeness was justified by the permutation-cycle
decomposition and examination of every available branch.

## Recovered inequality obstructions

- I: row weights (1,1,1,0), yielding 0 <= -1.
- II: row weights (1,0,0,1), yielding 0 <= -1.

The reader observed that the unit-multiplier convention and row tags already
supply these weights. The remaining work is checking coefficient cancellation
and the signed constant total. The final report explicitly charges the
convention and selected support; it does not claim that the reader discovered
the multiplier choice without supplied evidence.

## Arrangement changes

For III to IV, the reader identified the missing act as adding 2+2, or moving
one negative segment to the end of the other and then comparing totals.

For V to VI, the reader recovered the same cycle by searching the printed
target/source names. It distinguished label matching from following actual
incidences and did not infer a human reading-time difference.

For VII and VIII, it recovered the row and column factor-extraction pairings.
For IX, it recovered outer width c+d and height a+b.

## Corrections made after the check

1. The opening sentence of the sheet now says that no verdict, assignment
   list, or producer trace is printed. It no longer claims that none of the
   witness information is supplied by its evidence conventions.
2. Arrow clipping now makes the directed segments incident with the drawn
   worker circles; the earlier drawing left small terminal gaps.
3. The first factor contraction must extract a letter from a,b,c,d. Trivial
   extraction of the unit factor 1 is explicitly excluded from that count.
4. The inequality legend explicitly requires every nonzero coefficient of
   each selected row to appear and asks the reader to audit it against the
   original inequalities.

These corrections alter wording and contact rendering, not the native inputs
or the recovered mathematical conclusions.
