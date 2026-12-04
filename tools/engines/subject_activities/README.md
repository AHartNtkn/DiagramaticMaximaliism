# Discover activities from the dependencies of a subject

Give the workbench a finite simple graph, an indexed family of vectors, or a finite truth table. It proposes two questions about each native assertion. Which smallest sets of other assertions force it? Which smallest deletions make it possible for it to fail even with everything else retained? A designer can compare the line layouts that let a reader make **every** selection needed for each promised activity. The subject supplies the answers before the designer chooses a target.

From the repository root, choose fresh output directories.

```sh
python3 tools/dm.py run subject_activities examples/two-circuits.json /tmp/activity-lines
python3 tools/dm.py check subject_activities examples/two-circuits.json /tmp/activity-lines
python3 tools/dm.py run subject_activities examples/two-circuits.json /tmp/activity-two-intervals --intervals 2
python3 tools/dm.py check subject_activities examples/two-circuits.json /tmp/activity-two-intervals --intervals 2
```

Open `diagram.html` in the output. Tick promises to narrow the feasible lines. Choose a design, activity and required selection. Click both ends of an interval, or a token twice to select just that token. **Read selection** returns a native witness when the selection matches. The accompanying `activities.json` includes all minimal supports, blocking deletions, witnesses for minimality, maximal sets of compatible promises, and minimally incompatible combinations. The checker audits each certificate against the source and visits every line order.

## Read a changed graph

The [two-circuit graph](examples/two-circuits.json) consists of two triangles sharing a vertex. Each token means that the endpoint values of its labelled edge agree. On the first displayed order, choose **Support alder** and select the interval from cedar to beech. Read the path from hub through wharf to west. Choose **Block alder** and select beech twice. The returned colouring preserves agreement along every retained edge and makes hub and west different.

A line with one interval can support any two of the three positive promises on either triangle. Supporting all three would require every pair of its three tokens to be adjacent. The two independent choices of which promise to omit give nine maximal designs. Two intervals permit all twelve positive and negative activities together. Remove the gum edge in the source and build again. The two surviving eastern edges then have no alternative support and the three remaining maximal designs are determined by the western triangle. The source change and the change of access budget answer different design questions.

## Native inputs and guarantees

| Source | What a token asserts | What the reader can recover |
| --- | --- | --- |
| Finite graph with distinct named vertices and edges, no loops or parallel edges | Its two endpoint values agree. | A path of agreeing edges, or a two-colouring that splits the target while respecting the retained edges. |
| [Indexed vectors](examples/five-vectors.json) of a common dimension over the rationals or a prime field | A common linear functional vanishes on that vector. | A linear combination yielding the target, or a functional that vanishes on the retained vectors and gives one on the target. Use `p: 0` for rationals, a prime for a finite field, and integers or exact rational strings for coordinates. |
| [Boolean satisfaction table](examples/truth-horn.json) with named columns and permitted rows | The named Boolean column is true. | The rows satisfying the premises, or a permitted countervaluation. Entailment from inconsistent premises is explicitly marked vacuous. |

For a target, a minimal blocking deletion intersects every minimal support. Conversely, if a deletion hits all supports, the retained set cannot entail the target, since an entailing finite set would contain a minimal support. This establishes the same generation rule in all three adapters. If the other items already fail to entail the target, deleting nothing suffices. If the empty set entails the target, no deletion can block it. Both cases appear as statuses.

The method supplies the meanings of the assertions, the principle of proposing explanations and blockers, and the display convention of one token per item on a line selected by a bounded number of intervals. It can expose a consequential trade-off under those assumptions. Choosing which activities matter to a reader or whether to use a different device requires further information. The construction can enumerate exponentially many premise sets, factorially many orders and exponentially many bundles of promises. It is intended for small inputs. [Mathematical review and original evidence](../../../archive/docs/research/addressed/Q157.md)
