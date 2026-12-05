# Q197 · Complete comparison materials

This is an instructor/reviewer file. For an unassisted discovery attempt, supply only `Q197-reader.html` or the native brief, discovery instruction, and three recorded observations. Do not give the solution, this comparison file, source code, or hidden answer data before commitment.

## Common native brief and resources

The native values are the six positive divisors of 12: 1, 2, 3, 4, 6, 12. The reader already knows divisibility, greatest common divisor, least common multiple, integer multiplication, and powers. The reader may use finite case analysis, scratch paper, horizontal/vertical comparison, and stable references to six dots. For an empirical comparison, check these prerequisites on different native values and a nonmathematical selection task first.

All conditions receive a six-dot figure, up to 120 additional words, up to three exact gcd observations, and up to six native-value labels. All have the same preparation opportunity and retain their own instruction, figure, and notes during the test. No new arithmetic observation or answer feedback is available until the entire test is submitted. These are common maximum allowances; record the actual words, observations, and labels used. There is no requirement that direct instruction waste its remaining observation allowance.

If measuring human learning, predeclare a common preparation duration, such as eight minutes. Eight minutes is a proposed experimental allocation, not a demonstrated learning threshold. Random assignment and actual observations would be needed for any comparative claim. The present deliverable reports no human results.

The standard address arrangement is:

| | Left | Middle | Right |
|---|---|---|---|
| Upper row | D | E | F |
| Lower row | A | B | C |

Letters identify positions only. All four standard-layout conditions below use the same intended dictionary. The reflected condition is a transported depiction of the same native values and native tasks.

## D · Discovery through behavior

Give exactly this instruction, without native-value labels:

> The six dots denote the six positive divisors of 12, each exactly once, by one fixed assignment. Letters identify dots, not numbers. Each observation selects two dots with rings, then fills the dot for their greatest common divisor. No rule relating position to value is promised. Infer the assignment from three observations.

Show the three recorded events in this order:

1. Select A and B; return A.
2. Select C and D; return A.
3. Select C and E; return B.

The six native values are not shown on any dot. The three events can be replayed, but no additional pair may be queried. The reader page implements this access restriction.

## M · An equally cheap reflected depiction

Use the same discovery instruction. Reflect each selected or returned position horizontally:

1. Select C and B; return C.
2. Select A and F; return C.
3. Select A and E; return B.

Do not explain a coordinate law in advance. The intended values in A,B,C,D,E,F order are 4,2,1,12,6,3. Gcd takes the larger horizontal coordinate and the smaller vertical coordinate. Lcm takes the smaller horizontal coordinate and the larger vertical coordinate. Those are answer-key facts, not extra teaching text for this condition.

The survivor counts are the same as in D. With equal cost for minimum and maximum and reflection-invariant addressing, preparation observations and later coordinate comparison counts tie exactly. This is a mathematical tie under the declared model, not a measured human tie.

## S · Concise symbolic instruction

Give this complete instruction and the standard six-dot figure:

> Number columns 0, 1, 2 from left to right and rows 0, 1 from bottom to top. The dot in column c and row r denotes 2^c times 3^r. To find a GCD dot, take the smaller column and smaller row. For an LCM dot, take the larger column and larger row.

No observation is required. The coordinate origins, directions, and native factors are explicitly supplied. The formula is minimum in the bounded arithmetic grammar stated and checked in `Q197-symbolic.py`; no universal shortest-language claim is made.

## L · Fully labelled diagram

Print these native numbers beside the standard dots:

| Dot | A | B | C | D | E | F |
|---|---:|---:|---:|---:|---:|---:|
| Printed value | 1 | 2 | 4 | 3 | 6 | 12 |

Give this instruction:

> Read each printed integer as that dot's value. To find a GCD dot, use the smaller column and smaller row of the two input dots. For an LCM dot, use the larger column and larger row. You may instead compute with the printed integers.

This treatment uses all six native labels and needs no acquisition observation. Leaving the labels available is permitted by the common access rule. The experiment concerns use while the figure remains available, not memory after removal.

## I · Direct instruction and ordinary arithmetic

Give this instruction and the standard six-dot figure:

> The bottom row from left to right denotes 1, 2, 4. The top row denotes 3, 6, 12. Compute a requested GCD or LCM using the integer values, then select its dot. Alternatively, take the smaller column and row for GCD and the larger column and row for LCM.

The complete dictionary is supplied. The reader may solve the numerical part using any permitted native method. This condition is not denied the dictionary when the endpoint requires locating or interpreting a dot.

## Common test and scoring

Collect all responses before giving any feedback. For D, S, L, and I:

1. Give the native values of A, B, C, D, E, and F.
2. Compute lcm(3,4) as a number and select its dot.
3. Predict the returned dot if E and F were selected for gcd; also give the native gcd value.
4. Select the lcm dot of B and D; also give the native lcm value.
5. State a geometric rule for gcd and lcm, or give a different correct procedure that covers every pair. Explain why it follows from the available evidence.

For M, keep the named native request in item 2 unchanged and transport the visible-input pairs horizontally: item 3 uses E and D; item 4 uses B and F. This preserves the native input pairs across layouts. Do not change the native values merely to preserve superficial address letters.

Score the native numeric endpoint and the visible interpretation endpoint separately. Someone who can already compute lcm(3,4)=12 but cannot identify its dot has solved the native arithmetic question and has not yet solved the interpretation question. Someone using the explicit labels is entitled to that benefit under the common teaching budget.

### Answer key

| Condition | A,B,C,D,E,F | lcm(3,4) | New gcd pair | New lcm pair |
|---|---|---|---|---|
| D, S, L, I | 1,2,4,3,6,12 | 12 at F | E,F returns E, value 6 | B,D has lcm E, value 6 |
| M | 4,2,1,12,6,3 | 12 at D | E,D returns E, value 6 | B,F has lcm E, value 6 |

In D, F was never selected or returned. In M, the corresponding untouched dot is D. The labelled and direct conditions have explicitly taught that integer-to-position correspondence; that is their legitimate alternative use of the preparation allowance.

For the standard layout, write a divisor as 2^c 3^r. Divisibility compares both exponents, gcd takes their minima, and lcm their maxima. In M the horizontal exponent is 2−c, so the horizontal extrema are reversed. The proof that the discovery records force the dictionary is in the main report; do not give it to D or M before the test if acquisition from the records is the measured outcome.

## Scope of any comparison

The materials establish matched information access and a reproducible logical comparison. They do not establish equal subjective difficulty, spontaneous discovery, or a learning advantage. A human study must record prerequisite performance, actual exposure, protocol deviations, every answer including missing answers, and preparation time. The exact mathematical conclusions already established are dictionary identifiability, the minimum three-observation certificate, the symmetry obstruction, and the conditional equality of reflected costs.
