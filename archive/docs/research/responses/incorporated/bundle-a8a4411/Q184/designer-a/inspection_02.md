# Completed-path inspection and revised construction

The first native test returned compose(a01,a06)=a09, confirming the weak single-cell prediction. The continuation H was only an alternative complete model, not a recovered source. The subsequent completion batch rejects H as a full description: H has inverse(a10)=a10, whereas the native sheet shows inverse(a10)=a07. K was already rejected by the first test. Both pre-test models and the original prediction remain unchanged.

The 11-cell completion batch brought the native total to 36. Its values were first inspected on `paths_completed.png`. The copied paths now close as:

* C0: a00 → a01 → a02 → a00.
* C1: a03 → a06 → a09 → a03.
* C2: a04 → a08 → a10 → a04.
* C3: a05 → a07 → a11 → a05.

These are row names introduced by the designer, not native identifiers. Comparing two cards from the C1 row gives inverse(a03)=a03 in C1 and inverse(a06)=a04 in C2. Thus replacing an element by its row loses information needed to invert it. The paired marks make the exact failure inspectable: two input marks in one row have inverse result marks in two rows. I used the printed inverse cards and matched their result names against the path rows; no unlabelled geometric crossing entered the inference.

The useful revision is to ask what the four rows can support. I recognize the standard action on cosets by right multiplication, and I am deliberately trying that known construction. It is not a new theorem invented by the figure. It answers a new question here: can the twelve native elements be distinguished by their four-row right actions, providing a smaller-state exact calculator for this source?

## Derivation that licenses the next drawing

Write xy for compose(x,y), r=a01 and e=a00. The initial path gives rr=a02 and r(a02)=e. Associativity gives r³=e. For L(x)=rx, L³(x)=x. A fixed point L(x)=x would imply r=e after multiplying on the right by inverse(x), contradicting distinct native identifiers. L²(x)=x would imply L(x)=L³(x)=x. Every L-path therefore has exactly three distinct elements before returning. The completed sheet supplies their exact labels and partitions all twelve identifiers into C0,C1,C2,C3.

For a fixed native y, right multiplication sends the three path elements x,rx,r²x to xy,r(xy),r²(xy), by associativity. Thus it sends a whole row into a single row. Its inverse function is right multiplication by inverse(y), so its row map is a permutation. Define ρy(Ci) to be the row of xy for any x in Ci. This definition is independent of the representative. Moreover ρ(xy)=ρy after ρx. The order is explicit: first apply the row permutation for x, then the one for y.

The remaining question is whether these twelve permutations are distinct for this native source. That is not asserted by the axioms alone, and I have not inspected the required native products. I will query xy for x in {a03,a04,a05} and each of the twelve y, using the known identity row for C0. The 36 new requests suffice to evaluate every proposed permutation. No complete private table or source classification is needed. If fewer than twelve permutations occur, the construction loses information and I will retain that limitation. If all twelve differ, the finite table and the above action law prove an exact encoding of every compose and inverse result.

This is a further mathematical choice prompted by the failed row-inverse construction. It is not a claim that the first weak label guess already predicted faithfulness.
