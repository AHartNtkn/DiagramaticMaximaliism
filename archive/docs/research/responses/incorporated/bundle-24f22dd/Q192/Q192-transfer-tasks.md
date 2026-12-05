# Q192 · Unassisted native tasks

Use only this sheet and blank paper. You may make your own sketch. The teaching figure, its legend, earlier answers, notes, and software are unavailable. Explain your conclusions in terms of the requirements stated here.

## 1. Allocate shifts

Iris, Jules, Kai, Lena, Mina, Noor, Omar, and Pia must each receive exactly one shift: morning or afternoon. These are all the requirements. There is no limit on the number of people assigned to either shift.

| People | Requirement |
|---|---|
| Lena and Mina | Same shift |
| Noor and Omar | Same shift |
| Kai and Iris | Same shift |
| Iris and Jules | Different shifts |
| Kai and Lena | Different shifts |
| Jules and Kai | Different shifts |

Iris must receive the afternoon shift. No additional requirement applies to Pia.

Give one complete allocation, determine the exact number of valid allocations, and justify the number. Must Noor and Pia receive the same shift? If the answer is not determined, give two valid allocations establishing that.

## 2. A different shift request

Rhea, Sam, Tariq, Uma, Vera, Wes, and Xena must each receive exactly one shift: morning or afternoon. There are no capacity limits, fixed shifts, or other requirements.

| People | Requirement |
|---|---|
| Uma and Vera | Different shifts |
| Rhea and Sam | Same shift |
| Wes and Xena | Different shifts |
| Tariq and Uma | Same shift |
| Wes and Rhea | Different shifts |
| Vera and Wes | Same shift |
| Sam and Tariq | Different shifts |

Give a valid allocation or a proof that no allocation satisfies all the requirements. A rejected trial allocation alone is not such a proof.

Now omit Xena and the requirement involving Xena. Does the remaining request have a different feasibility verdict? Justify your answer.

## 3. Fixed appointments

Ava, Ben, Cora, and Dion must each receive exactly one appointment: morning or afternoon. Ava and Ben require the same appointment; Ben and Cora require different appointments; Cora and Dion require the same appointment. Ava and Dion are both fixed to morning. There are no other requirements.

Give a valid allocation or justify why none exists. Identify the requirements used in your justification.

## 4. A changed local requirement

Yara and Zed must each receive exactly one shift: morning or afternoon. The only requirement is that at least one of them receives afternoon. Both receiving afternoon is allowed.

List all valid allocations. Explain whether fixing Yara's shift always determines Zed's shift. State whether a method that propagates one uniquely determined value across each requirement applies to this problem.

## 5. A state that changes over time

A single switch starts at 0. Four instructions run in this order:

1. Replace its value by the other value.
2. Retain its current value.
3. Replace its value by the other value.
4. Replace its value by the other value.

The final value is read from the same physical switch. There is no requirement that its final value equal its initial value.

Give the final value and justify it. Does this sequence establish an inconsistent specification? Explain exactly which values refer to the same variable and which refer to different time-indexed variables.
