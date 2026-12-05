# Draw the alternatives around an assignment

Start with one person per task, an existing assignment, and each person's ranking of their possible tasks. Suppose the question is which complete reallocations make nobody worse off. A person can prefer a particular task while having no way to acquire it under those conditions. The figure shows which changes can actually be made, which can coexist, and which alternatives improve on others.

## Generate and use the drawing

Run this command from the repository root with Python 3.10 or later.

```sh
python3 tools/allocation_alternatives/render.py --source tools/allocation_alternatives/example.json --output /tmp/allocation-views
```

Open `explorer.html` from the output directory. The [three-person input](../../tools/allocation_alternatives/example.json) starts Ada on red, Ben on blue and Cy on green. Select the exchange between Ada and Ben. Their utilities rise to 1 and Cy keeps green. Follow the upward arrow. Ada still takes blue, Ben moves to green and Cy gets red. Ben and Cy improve again, yet Ben has relinquished the red task he acquired at the first step. Thus the arrow shows a Pareto improvement. The exact assignments being changed have their own inclusion order. Pin Cy to keep green and the second improvement disappears.

To create another diagram, supply string arrays `persons`, `tasks` and `baseline`. List each person's original task in person order. Give the utility of every person–task pair in the matrix `utilities`, using integers or rational strings. An optional Boolean matrix `allowed` can exclude pairs. The explorer lists and decodes every admissible reallocation. Alternatively, the command below records the exact allocations and relations under a fixed set of pins.

```sh
python3 tools/allocation_alternatives/derive.py tools/allocation_alternatives/example.json /tmp/pinned-allocations.json --pin Cy
```

## Why these changes earn a place

Draw a provisional arrow from Ada to Ben if Ada may receive Ben’s original task and values it at least as highly as her own. Do this for all ordered pairs. A proposed transfer can occur in some complete no-loss allocation precisely when the arrow lies on a directed cycle. To realize such a cycle, give each person on it their successor’s original task. Conversely, comparing a complete new assignment with the original gives a permutation of the people. Its nontrivial cycles recover exactly the changes that produced it.

These cycles give the smallest changes under inclusion of **new person–task pairs**. Two cycles can operate together precisely when their person sets are disjoint. Every compatible selection decodes to one complete allocation. The program orders these allocations by comparing utilities again. Their vertical layers show strict Pareto improvements, with an arrow wherever there is no improving allocation strictly between its ends. Each line connects two complete allocations. To interpret its interior as a lottery or intermediate allocation would require additional semantics.

The assignment law and rankings determine the primitive exchanges once the no-loss question is given. The author supplies that question and the convention of displaying states in upward order layers. A coupled feasibility law can change what counts as a primitive exchange. For example, requiring an even permutation can make two individually inadmissible swaps possible together. The construction assumes eligibility restrictions apply to individual pairs. Dense instances can have factorially many alternatives. The interactive renderer precomputes pin combinations for up to eight persons. Use `--static-only` for an SVG without that precomputation. [Five-person figure](../../archive/docs/research/responses/incorporated/bundle-ed06eeb/Q183/Q183-figure.svg) · [Exact construction, comparison with the assignment polytope and proofs](../../archive/docs/research/responses/incorporated/bundle-ed06eeb/Q183/Q183-resolution.md)
