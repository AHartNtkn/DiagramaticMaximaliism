# Second sheet: repeated two-result signatures

The first view of `second.png` preceded printing any second-batch native values. The b02 and b03 rows show the same join result b04 and the same meet result b00. The b05 and b06 rows similarly show b07 and b00. The b08 and b11 rows show b14 and b00. The b09, b10, b12 and b13 rows show b15 and b00. These are direct comparisons of repeated labelled rings on the aligned two panels.

The first second-sheet coverage grid had a defect: it marked records absent from that page as `?`, including records queried for the first sheet. The native rows themselves were correct. `second.svg` and `second.png` are retained as the failed layout. `second_corrected.svg` and `second_corrected.png` change only the coverage legend and put `k` on cells queried earlier. The correction uses only request arguments, not a computed mathematical feature. This defect and its correction are charged as design work.

## Chosen construction question

Can we replace a native label y by the ordered pair

`s(y) = (meet(b01,y), join(b01,y))`

and perform further meet/join computations using these pairs without ambiguity? More precisely, if `s(y)=s(z)`, must `s(meet(y,w))=s(meet(z,w))` and `s(join(y,w))=s(join(z,w))` hold for every native w?

The pair s and the proposed equivalence `y ~ z` iff `s(y)=s(z)` are designer inventions prompted by matching results in the two panels. The renderer did not calculate this feature, select this pair, or pose this question. Recognized mathematics supplies the notion that a quotient computation requires independence from the chosen representative. We use that requirement explicitly rather than assuming it.

The first selected pair is b02/b03 because its two duplicated result marks appear first in both panels. A working move copies those four literal records onto a new page, places the two native input labels beside their equal pairs, and leaves the operation `meet(b02,b03)` visibly blank. Native idempotence fixes `meet(b02,b02)=b02`. Thus merging the labels requires the blank result to have b02's signature. This is a new exact test selected by the proposed use of the grouped records.

## Two live explanations

The independently constructed chain-branch model makes each displayed duplicate group a chain. Replacing a label by its s-pair is then well-defined for both operations. The fork-branch model makes the same duplicate groups pairwise incomparable. It agrees with every one of the fifty-six inspected cells but the proposed quotient fails. The models' complete tables are built from stated finite orders and exhaustively checked against the declared laws and all inspected evidence.

The first model interprets each duplicate group as successive native distinctions that can be suppressed while preserving these operations. The second interprets a duplicate group as distinct alternatives whose mutual meet creates a different signature. Both explanations are live because no operation between distinct members of a duplicate group has been requested.

My provisional prediction is that the first displayed duplicate group can be merged: both `meet(b02,b03)` and `join(b02,b03)` remain in `{b02,b03}`. This predicts a concrete output set, not an unjustified direction from the nominal ordering of the labels. The exact four-cell evidence supports considering the merge; it does not logically prefer it to the fork. The prediction is an explicitly uncertain construction attempt.
