# Q192 · Fully specified comparison materials

This is an instructor document. Do not give it to a reader taking the separate transfer sheet. The four teaching conditions below have the same native information, two teaching instances, correct answers, explanatory consolidation, two practice problems, feedback, and twelve-minute study opportunity. Twelve minutes is a proposed experimental allocation, not an observed learning threshold.

## Common native specification

Each of A, B, C, D, and E receives one simultaneous value, 0 or 1. A K requirement permits precisely 00 and 11. An F requirement permits precisely 01 and 10. All listed requirements must hold simultaneously.

Instance L has A–B F, B–D F, A–C K, C–D K, D–E F. Instance R changes only C–D from K to F. No values are initially fixed.

## Condition G: the constructed figure

Use `Q192-figure.png` or its SVG. The dots denote possible values; no selected assignment is highlighted. The learner traces both proposed values of A in each panel and explains why the branch to E does not change consistency. Supply the common explanation and practice below.

## Condition S: strong verbal and symbolic explanation

Encode K by 0 and F by 1. Write x_v for the value at v and use XOR, denoted ⊕: 0⊕0=0, 0⊕1=1, 1⊕0=1, 1⊕1=0. Every requirement is

\[
x_u\oplus x_v=b_{uv}.
\]

Applying K retains a value. Applying F exchanges the two values. Applying F twice returns the starting value. Along a sequence of requirements, the endpoint is the starting value XOR the bits on that sequence. This statement follows by induction: each additional requirement adds its bit.

When the sequence returns to the same simultaneous variable, its endpoint value must equal its starting value. Thus each closed sequence must have XOR zero. An odd number of F requirements on a closed sequence sends either initial value to its opposite and proves impossibility.

Conversely, suppose every closed sequence has XOR zero. Choose a starting value in each connected group of variables. Define every other value by propagating along any route from that start. Two routes must agree: following one and reversing the other makes a closed sequence. Every requirement is satisfied because the propagated values agree at its endpoints. This proves both necessity and sufficiency.

In L, x_B=1−x_A, x_C=x_A, x_D=x_A and x_E=1−x_A. Hence the two solutions in A,B,C,D,E order are 01001 and 10110. The total number of F requirements is three, but the sole simple cycle has two. In R, the first three equalities still hold, while the changed C–D requirement demands x_D=1−x_A. No value of A can satisfy both demands. The total number of F requirements is now four, but the cycle has three.

The branch D–E cannot create a conflicting return route. It determines E once D is fixed. A prescribed starting value must be respected; incompatible prescribed values are detected by checking the route between them. Without a prescribed value, each connected group permits an independent simultaneous complement of all its values. Check every requirement, including those not used to assign a new value.

This explanation is intentionally as strong as the figure's mathematical content. It is allowed to outperform the figure.

## Condition W: ordinary worked examples

Work through the same L and R instances in this order. Do not draw the two-value connection diagram.

| Instance | Proposed A | B forced by A–B | C forced by A–C | D forced by B–D | C–D check | E forced by D–E | Result |
|---|---:|---:|---:|---:|---|---:|---|
| L | 0 | 1 | 0 | 0 | 0 and 0 meet K | 1 | 01001 is valid |
| L | 1 | 0 | 1 | 1 | 1 and 1 meet K | 0 | 10110 is valid |
| R | 0 | 1 | 0 | 0 | 0 and 0 fail F | 1 | This A fails |
| R | 1 | 0 | 1 | 1 | 1 and 1 fail F | 0 | This A fails |

Both possible values of A have now been checked in R. Every other value was forced, so R has no solution. L has exactly the two displayed solutions. Supply the common explanation below; this comparison does not withhold the general reason from the worked-example condition.

## Condition I: a drawing for the immediate answer

Use `Q192-immediate-baseline.png` or its SVG. It draws one selected value at each variable, displays L's assignment, and marks R's violated requirement. Its printed argument also explains why the complementary initial choice fails. It therefore states the same impossibility result rather than merely showing one failed guess. Supply the common explanation and practice below.

The term “immediate-answer” names the explicit design objective. No measurement has established that this particular drawing minimizes human response time over all possible drawings.

## Common explanatory consolidation

Read this to every condition:

> One simultaneous variable must have one value. A requirement here determines the value at either endpoint from the other endpoint. A keep step changes nothing; two flip steps cancel. Consequently every closed route must return to its starting value. To construct an allocation, choose a starting value in each group linked by requirements, propagate to unassigned variables, and check every rule against already assigned values. A disagreement gives a closed route with an odd number of flips, or a path between incompatible fixed values. If there is no disagreement, the assigned values themselves verify all rules. Each group with no fixed value has two complementary choices. A separate group has its own choice. For a new problem, first check that each native variable has one simultaneous binary value and each local requirement determines its partner uniquely. A device at different times need not have the same value.

## Common practice, feedback, and timing

Each condition receives these two fresh practice instances. Permit the same blank paper and answer feedback. Use the same ordering for all conditions.

**P1.** U–V F, V–W F, W–U K, W–Z F. No pins. Find all allocations and explain why the total count of F requirements is not a consistency test.

**Feedback.** In U,V,W,Z order, 0101 and 1010 are the only solutions. The triangle has two F requirements; the remaining F requirement lies on a branch. Propagation gives V=1−U, W=U, Z=1−U.

**P2.** M–N K, N–P F; M=0 and P=0 are fixed. Find a solution or provide a reason that none exists.

**Feedback.** M=0 forces N=0 and P=1, contrary to P=0. Equivalently the path from M to P has one flip but their prescribed values agree.

Suggested common allocation: four minutes on the condition-specific treatment and its two teaching instances; two minutes on the common explanation; four minutes on the two practice tasks with feedback; two minutes to state the method without the treatment. Remove all treatment materials and written notes afterwards. Readers may make new sketches on the later test.

No comparison result is asserted. A study must record actual exposure, missing answers, prior familiarity, delay, and all permitted later aids.
