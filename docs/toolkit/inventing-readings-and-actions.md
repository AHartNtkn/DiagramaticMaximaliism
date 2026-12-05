# From a native question to a reading or an action

## Draw the test that distinguishes the possibilities

A designer wants to know whether packets of 8 or 13 can total 31. A point at 31 on a number line shows the target. To decide whether it can be reached, the drawing must also express what constitutes a legal move. Start with the residue modulo the smallest packet, 8. In each of eight columns, put a mark at the first attainable total of that residue. Adding 8 makes every higher marked-column value of that residue attainable. The least values can be computed by finding shortest paths between residues, with each packet giving an edge weighted by its size.

The column for 31 has residue 7. Three 13s give its first attainable total, 39: to obtain residue 7 the number of 13s must be 3 modulo 8. The same column contains 47, one 8 above 39. It excludes 31. If returns are permitted, 31 instead equals 39 minus 8. Under nonnegative fractional quantities it is 31/8 packets of size 8. The mathematical laws determine which differences the drawing must expose. Column order represents modular arithmetic and its vertical reading represents an integer threshold. These visual conventions are part of the construction. [Worked plates and reader questions](../../archive/docs/research/responses/incorporated/bundle-24f22dd/Q187/Q187-reader.html) · [Scope of the method](../../archive/docs/research/addressed/Q187.md)

[Open the generated figure for target 31](../../tools/packet_figures/example.svg). The diamond marks the requested displacement on its own row. Compare it with that row’s filled circle. The diamond must be at or to the right of a circle to be reachable. Horizontal distance carries no numerical meaning. The margin gives exact thresholds for native arithmetic, including the number of additional smallest packets needed. Producing these thresholds uses the native packet sizes; reading a supplied threshold table would already assume that work.

Generate this figure and the changed one with Python from the repository root:

```sh
python3 tools/packet_figures/draw.py tools/packet_figures/example.json /tmp/packets31.svg
python3 tools/packet_figures/draw.py tools/packet_figures/example.json /tmp/packets47.svg --target 47
```

To draw another case, edit the [native brief](../../tools/packet_figures/example.json). Supply a nonempty list of positive integer packet sizes and integer starting and target totals. With packets 6 and 10, start 0 and target 7, the diamond occupies a row with no circle. Every sum is even; increasing the target by 6 can never fix its residue. A below-threshold value such as 31 with packets 8 and 13 has a different obstruction. Every arrow represents arbitrarily many further additions of the smallest packet. For a large modulus the figure shows selected residues including the target and labels the omission. It never truncates mathematical reachability at the edge of the page. The general shortest-path calculation supports up to 50,000 residues after dividing by the common factor. If there is at most one nonzero residue among the packet sizes modulo the smallest, modular inversion gives thresholds directly even for larger moduli. The [exact arithmetic procedure](../../archive/docs/research/responses/incorporated/bundle-24f22dd/Q187/derive_arithmetic.py) also handles other coefficient laws and exposes native certificates.

Residues would serve a different purpose in a continuous choice problem. Suppose two signed unit eigenvectors are available at each setting around a loop. One question is whether a continuous choice can return to its initial value. Derive the endpoint pairing of the two local choices as the setting traverses the loop. Two lanes with joined endpoints let the reader trace a choice. A swap rules out a global section on that loop. The vertical positions identify alternatives; they need no interpretation as distances. The [designer guide](../../archive/docs/research/responses/incorporated/bundle-24f22dd/Q187/designer-guide.md) gives the distinct mathematical tests and spatial conventions it supports. A new subject can require finding another test and another convention.

## Give the operator a choice among lawful changes

A native change can have several legitimate outcomes. Determine the full set of lawful completions. State any additional policy for what should stay fixed. Look for information that distinguishes the remaining outcomes and has a native inverse, so the operator can predict, select, and check what they did.

- **Discrete exchange.** Open the [tree figure](../../archive/docs/research/responses/incorporated/bundle-24f22dd/Q188/figure.html) locally. From the initial tree AB, BC, CD, DE choose the absent edge BD. Adding it creates a cycle B–C–D–B. Drag the gap from BD onto BC. During the drag the tree stays fixed; on release it contains AB, BD, CD and DE. Removing CD instead also satisfies the request. This control realizes edits changing just two edge memberships. Favoring a minimal change is an additional design decision.
- **Continuous choice.** In the [matrix figure](../../archive/docs/research/responses/incorporated/bundle-24f22dd/Q188/transfer.html), request the off-diagonal value b = 2/5. The laws of the subject give a circle with coordinates a−d and 2b for the matrix with rows (a,b) and (b,d). The two intersections give diagonal pairs (6/5,9/5) and (9/5,6/5). Choose either through the track and read back the entries. Adding a ≤ d restricts the legal track to one semicircle. The finite device permits 480 exact stops on the full circle. A legal mathematical target can fall between them.
- **An action on one fixed distribution.** Start with (6,2,4) counters and ask for four in the first outcome. The sum of 12 leaves eight between the other two. On the [nine-slot control](../../archive/docs/research/responses/incorporated/bundle-24f22dd/Q188/reviewer-distribution.svg), place a token at 3 on the upper scale. Read 5 on the lower scale and recover (4,3,5). Every legal endpoint has its own slot. If the intended policy changes the fewest named counts, retain only the slots 2 and 4. Choosing which name goes above the line is an orientation convention; the sums and the available endpoints follow from the mathematics.

These constructions derive coordinates once the completion problem and physical resources are understood. On a new subject, observing several outcomes can reveal a missing distinction. Turning it into an operable mark can still require a designer to find a new quantity, grouping or notion of change. [Operating assumptions and practical design procedure](../../archive/docs/research/responses/incorporated/bundle-24f22dd/Q188/designer-guide.md)

## Discover concepts from the experiments that distinguish them

Suppose two native states give the same reading. Should they occupy the same place in the drawing? Try a permitted action on both and compare again. A common continuation with different observations is a reason to separate the states, and also tells a reader how to expose the difference. For finite deterministic actions and exact observation tables, repeating this split computes the smallest collection of states that preserves every promised future reading.

Two partitions of the resulting states can supply independent axes. Each action must act consistently on each coordinate, and each row–column pair must name exactly one state. A joint observation can then be read *at the intersection* after moving each coordinate. For example, label the twelve pitch classes T0 through T11 and allow a rise of seven semitones and inversion around T0. If the promised reading tests only whether a pitch is even, two classes suffice. If it tests whether the pitch is T0, all twelve are distinguished. The native operations then admit one independent pair of coordinates up to exchange and naming: residues modulo three and modulo four. No named residue or proposed tuning diagram is supplied to the construction.

Generate the reading board and open the resulting HTML locally. Edit the [native actions or readings](../../tools/predictive_figures/example.json) to change the question. Each action column gives one destination state per source, in source order. Observation columns give scalar labels in that same order. The model must be finite and each action total. The program enumerates compatible equivalences, whose number can grow rapidly. It displays the first exact product when one exists. Use `--factor 0` to display the class board, or a positive index to choose another product. [Construction and proof of scope](../../archive/docs/research/addressed/Q187-round-02.md)

```sh
python3 tools/predictive_figures/draw.py tools/predictive_figures/example.json /tmp/pitches.html
```

### A symbolic subject with infinitely many possible experiments

Take a rational polynomial. A reader can ask whether its current value at zero vanishes. If the only available operation is differentiation, the future readings are precisely the positions of the zero coefficients. Allow one additional move, replacing f(x) by f(x+1). The same coefficient-support picture would identify (x−1)² and (x−2)². One advance distinguishes them: the former now vanishes at zero, while the latter does not.

Derive a different picture from the laws of the operations. Since differentiation commutes with advance, every finite experiment has the same reading as differentiating j times and then advancing k times. On the initial polynomial that tests whether its j-th derivative vanishes at k. Draw a row per derivative and mark its nonnegative integer roots. Each mark is both a mathematical feature and a prescription for a concrete experiment. Beyond the degree every derivative is identically zero. Empty positions on earlier rows rule out zero for their corresponding experiments. The columns preserve exact shift labels. Their spacing has no metric meaning.

In the [worked figure](../../tools/derivative_readings/example.svg), choose order 1 and shift 2. The filled circle singles out (x−2)². By contrast (x+1)² and (x+2)² have identical boards: these experiments cannot distinguish them. A designer discovered the relevant summary here by proving commutation and recognizing polynomial roots. The native source supplies the legal operations and what may be observed. The figure can guide the reader even when the raw state space is infinite.

From the repository root, use Python with SymPy. The [input](../../tools/derivative_readings/example.json) lists exact coefficients in increasing powers, so `[4,-4,1]` denotes (x−2)². Add `--only-differentiate` to compare the figure for the first operation policy.

```sh
python3 tools/derivative_readings/draw.py tools/derivative_readings/example.json /tmp/derivative-readings.svg
```
