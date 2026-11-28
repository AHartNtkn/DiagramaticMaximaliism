# From a domain to an interface decision

## Giving each permutation swap a gesture

**Brief.** A lesson has n named positions and a connected simple graph H on them. A state assigns n distinct labels bijectively to the positions. A user may exchange the labels at the ends of any edge of H. Require arbitrary renamings of labels to act affinely on a convex display, a gesture to traverse one polytope edge, and the visible state to update after every gesture. This specifies a family of lessons, including how to test a different move library without changing the meaning of a gesture.

**Question and decision.** Can one display show the whole state with exactly these edges? Q17 answers yes precisely when H is a path. If a lesson uses a four-position star, the owner can keep all the swaps and relax the single-display requirement. For each leaf give it rank −1, the center rank 0 and the other leaves rank +1. Display these ranks in coordinates indexed by their current labels. The convex hull of the rank vectors has edges exchanging consecutive rank levels. At a state, the two changed coordinates identify one center–leaf swap. The three displays together identify the label at every position. Q19 gives the general test for any H. Neither result establishes that the same display lets the user read off cycle membership in a prescribed query language. That is a separate lesson with a separate observation test. [Single display](../research/addressed/Q17.md) · [Joint displays](../research/addressed/Q19.md) · [Reading cycle membership](../research/addressed/Q11.md)

## Constructing a multiplicative proof

**Brief.** Fix a one-sided unit-free multiplicative linear logic sequent without Mix. A partial drawing consists of chosen disjoint axiom links between dual leaves. A completion is a perfect linking for which every switching graph is a tree. The proposed command adds one compatible pair. Offer it exactly when some correct completion contains all the old pairs and the new one.

**Discriminating instance.** Use two formula roots, (p tensor p-dual) and (p par p-dual). Matching the leaves within the tensor pairs duals and still allows an ordinary perfect matching. But that link and the two tensor edges make a cycle in every switching. A hint system promising completable moves must withhold it. The cross-root matching passes both switchings.

**Question and decision.** For a single finite sequent, enumeration of all correct linkings and filtering by the current commitments implements the command exactly. If the proposed implementation additionally requires one polynomial-size linear model supporting every additive link cost, Q21 gives a family obstructing that stronger design. It does not give a lower bound for every implementation of the hint command. Navigating between already finished drawings with a bounded edit budget is the reachability problem of Q15. [Completion and optimization](../research/addressed/Q21.md) · [Navigation](../research/addressed/Q15.md)

## Naming moving points

**Brief.** The mathematical state is an unordered pair of distinct points in the plane. The interface has two named handles and must assign one to each point. If a saved state stores only the visible pair, reopening it must reconstruct the names continuously from the current pair alone.

**Question and decision.** A global assignment fails. Start at the points −1 and 1 in the complex plane and rotate both through half a turn. The unordered state closes a loop, while any continuous choice starting on one point ends on the other. Two open modes suffice. Where the x-coordinates differ, name the left point first. Where the y-coordinates differ, name the lower point first. Every distinct pair belongs to at least one of these regions. A different brief could store a starting assignment and track the drag. This lifts the loop but exchanges the names at its end. A third brief could make both handles interchangeable, in which case the unordered pair already gives the display. These choices affect what must be saved, what counts as undo, and what kind of continuity the interface can promise. [General mode-count request](../research/open/Q23-request-01.md)

## Explaining a rejected construction

**Brief.** A user pins values at exposed terminals of a satisfiable Boolean component diagram. A rejection should identify some of the user's pins that already conflict on this same diagram. In a connected equality network, two differently pinned terminals suffice regardless of how far apart they are.

A binary OR tree gives a different answer. Pin every leaf to 0 and the output to 1. Dropping the output pin permits the all-zero evaluation. Dropping any leaf pin permits that leaf alone to be 1. Thus the whole list is a minimal conflict even though every component is small and the diagram is a tree. An interface budgeted for two highlighted controls cannot promise such an explanation for this library. The size of a conflicting pin set, the size of a proof using internal gates, and the time to find either are separate resources. For any finite library, Q24 decides which guarantee the editor can offer and gives the smallest sufficient budget when one exists. [Sharp explanation-size criterion](../research/addressed/Q24.md)
