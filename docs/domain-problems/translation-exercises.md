# Design an exercise for translating between views

A swap history records a sequence of exchanges of positions. Its endpoint permutation sends each token's starting position to its final position. One diagram can show the exchanges from top to bottom, another the endpoint arrows. To exercise forward translation, show the history alone, name a starting token and ask where to put the tip of its arrow. To exercise the reverse direction, show only the endpoint and ask which histories are possible. The second task can have several correct answers.

## Choose a case that distinguishes two readings

Use positions 1, 2 and 3. Let $s$ exchange positions 1 and 2 and $t$ exchange 2 and 3. Execute words from left to right. Write $p$ as the three images of tokens 1, 2 and 3 in that order. One plausible shortcut tracks backwards from position 1, answering which token arrived there. Its answer is $p^{-1}(1)$. Forward translation asks for $p(1)$. The table covers all histories of length at most two and serves as the author's answer key.

| History | Endpoint $p$ | Final position of token 1 | Token arriving at position 1 |
| --- | --- | --- | --- |
| Empty | 123 | 1 | 1 |
| $s$ | 213 | 2 | 2 |
| $t$ | 132 | 1 | 1 |
| $ss$ | 123 | 1 | 1 |
| $tt$ | 123 | 1 | 1 |
| $st$ | 312 | 3 | 2 |
| $ts$ | 231 | 2 | 3 |

Practice on the first five rows leaves the two strategies indistinguishable. Withhold $st$ for an unassisted prediction. Ask the learner to place the arrow starting at 1 and show the intermediate position. The path runs $1\to2\to3$. Tracking backwards instead runs $1\to1\to2$. The distinguishing response tests this particular shortcut. A learner can still arrive at a correct answer by another method. A claim about acquired skill requires evidence on unfamiliar cases. [Learning and transfer protocol](../research/plan.md#testing-a-claim-about-learning)

**Endpoint-only exercise.** Show the identity arrows and allow the same seven source histories. Ask what undoing the last exchange could do. The empty history has no last exchange. Undo on $ss$ leaves $s$, and undo on $tt$ leaves $t$. All three histories realize the shown arrows. If the lesson requires undoing the *actual* last exchange, retain the chosen history or ask the learner for the missing information. [Selected histories and projected states](instance-views.md)

## Generate a separating case for a fresh subject

Given any finite set of named positions and a family of involutive permutations, a designer can determine whether this particular diagnostic is possible at **any** history length. Compare each pair of generators $g,h$ on every starting position. When $h(g(i))\ne g(h(i))$, show the history $gh$ and ask for the endpoint of $i$. Forward and backward tracking disagree there. Histories of length zero or one always agree under the two readings, so this is a shortest separating exercise.

If every pair commutes, reversing a word leaves its permutation unchanged. Since each generator is its own inverse, reversal also computes the inverse of the whole word. Thus no exercise on any history of these generators can distinguish the two strategies by their endpoint answers. For $k$ generators on $n$ positions, pair testing takes $O(k^2n)$ table lookups.

For other finite views, specify the source witnesses, the view the learner sees, the required answers and the particular competing response policies suggested by the task. Compute the authorized answers over the entire fibre of each visible prompt. Select prompts on which the intended and competing responses differ. For a finite list of alternatives, a set of prompts tests every distinguishable alternative exactly when it intersects every nonempty disagreement set. State which strategies are observationally indistinguishable under the chosen prompts and what the reader would need to see to separate them.
