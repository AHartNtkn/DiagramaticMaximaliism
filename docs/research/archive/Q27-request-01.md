# Q27-request-01 · Can a partial view support reversible edits with a uniform repaint radius?

A diagram editor stores a row of cells. The visible labels can omit information from those cells. Users may replace any visible label, make further edits, and undo them. Restoring the visible row must restore the original hidden choices, even when the row is arbitrarily long. Decide when a single editing policy can provide this guarantee and keep the effect of each edit close to the changed cell.

**Input.** Finite nonempty alphabets A (stored) and B (visible), a finite word automaton for the legal states S ⊆ A*, and a synchronous word automaton for the graph of a length-preserving function g from S onto B*. Synchronous means that the automaton reads one symbol from each track at each position. The total, functional, and onto properties are promises. There is no external memory. Position and length may influence a policy.

**Target.** Decide existence of an integer R ≥ 0 and a function p whose graph is a synchronous regular language on three tracks. For every x in S and every v,w in B* of its length, p(x,v) must be a state in S of that length satisfying all three laws

- g(p(x,v)) = v,
- p(x,g(x)) = x,
- p(p(x,v),w) = p(x,w).

If v differs from g(x) only at position i, p(x,v) must agree with x at every position j with |i−j| > R. The bound concerns changes to the stored state. The policy may inspect the entire row. On every positive input return one R and an automaton for p. A proof that this decision is undecidable under the stated promises also settles the request.

**Available tests.** A proposed automaton and radius can be checked by synchronous product, projection, complementation and emptiness, so enumeration finds all positive cases. At a single length the laws partition the stored states into disjoint sets each meeting every visible fibre exactly once. Indeed the maps x ↦ p(x,v) identify the fibres by mutually inverse bijections. Equal fibre sizes alone do not bound the distances over all lengths. A regular selector from each visible fibre loses the hidden state on undo whenever a fibre has multiple elements. [Finite coherent editing theorem](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/03763f194f19aea4de5c7703df1d1835913c3536/docs/research/addressed/Q13.md) · [Foster et al., lens laws](https://www.cis.upenn.edu/~bcpierce/papers/lenses-toplas-final.pdf) · [Finite-radius selection from a total word relation](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/03763f194f19aea4de5c7703df1d1835913c3536/docs/research/addressed/streaming-and-locality.md)

Fix a visible letter b. Any solution gives the hidden coordinate c(x)=p(x,bⁿ) at length n. The map x ↦ (g(x),c(x)) is a bijection onto Bⁿ times the fibre over bⁿ, with inverse (v,h) ↦ p(h,v). Both graphs are synchronous regular. Conversely such a regular choice of coordinates defines p by holding h fixed. A finite repaint radius further requires each encoded hidden choice to have uniformly local changes under a one-letter substitution of v. This gives an alternative route to the decision and specifies which information exact undo must retain.

**Controls.** For S=(B×H)* with g projecting the visible coordinate, replacing that track and retaining the hidden track works at radius zero. For S={0,1}* with visible bits v_i=x_i XOR x_{i−1} and x₀=0 (positions start at one), every fibre is a singleton. Flipping v₁ flips every recovered bit, excluding every fixed radius. Finally, append an independent hidden bit to each stored position in this prefix-recovery example and ignore it in g. All fibres of a given length now have the same nontrivial size, yet the forced suffix change persists. The requested theorem concerns the joint laws and radius across all lengths.
