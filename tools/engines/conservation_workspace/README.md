# Construct an integer solution by making and retracting commitments

Give the equations and finite bounds defining the finished objects. This engine draws the variables as channels, lets a person raise a minimum or lower a maximum, and shows exactly which single-step commitments still allow a solution. The person can retract a specific assertion while retaining later independent choices. All completions consistent with the current assertions remain reachable.

![Source channels and two remaining choices in a dispatch](examples/dispatch.svg)

## Try a construction

A depot dispatches two units to a client. North and south go through a hub. A bypass goes directly to the client. The source supplies the three balances, four bounded integer quantities and their coefficients. The drawing derives directions by choosing consistent signs for the rows. Each vertical guide names a balance row. A dot and an arrow on a channel identify its negative and positive endpoint. Intervening guides have no incidence with that channel. [Source equations and five actions](examples/dispatch.json)

Run from the repository root with Python 3.10 or later and its standard library.

```sh
python3 tools/dm.py run conservation_workspace examples/dispatch.json /tmp/dispatch.json --svg /tmp/dispatch.svg
python3 tools/dm.py check conservation_workspace examples/dispatch.json /tmp/dispatch.json
python3 tools/engines/conservation_workspace/serve.py tools/engines/conservation_workspace/examples/dispatch.json --empty
```

Open the loopback address printed by the last command. Require at least one unit on north and then on south. Select the refusal reason beside “Raise minimum” on the bypass. The two units already have to pass through the hub, so adding a bypass unit would force at least three units to enter the combined hub and client. Those rows require two. Retracting the first north assertion makes the bypass available again. Changing both depot and client totals to three makes all three original commitments possible. The browser stores each session’s actions in the form and replays them on submission. It does not write to the source. Omit `--empty` to start after the recorded actions. End the local server with Ctrl+C.

## Give the engine a subject

- `balances` maps distinct row names to integer right-hand sides. `quantities` maps distinct variable names to objects with `terms` (row-to-integer coefficient) and `bounds` (a finite integer pair `[lower,upper]`). Omitted coefficients are zero. Equality of finished objects is equality of every named variable. Negative lower bounds are allowed.
- A supported column has exactly two nonzero unit coefficients at different rows. The compiler checks whether a common choice of row signs makes each column contain one positive and one negative entry. An inconsistent sign cycle gives `unsupported`, even if the original equations have a solution. A supported but empty set of solutions instead gives `infeasible` with a cut or total-balance contradiction.
- An optional `actions` list replays `{"raise_min":"name"}`, `{"lower_max":"name"}` and `{"retract":id}`. Each accepted tightening increments an assertion identifier starting from 1. Refused actions leave the state and identifier sequence intact. A retraction must refer to a live assertion.
- In a ready report, `frames[0]` is the uncommitted workspace. Subsequent frames correspond to actions in order. Interval and menu arrays follow the schema's channel order. `witness` is one provisional completion. The `assertions` list denotes what the user actually chose. A feasible action may narrow the visible interval even if the lost endpoint was already ruled out by other equations. `finished` means the author has reduced every interval to one value, including values already implied by the equations.
- A refusal gives a cut as row indices in the schema's junction order. Its required minimum is the sum of lower bounds entering the cut minus the sum of upper bounds leaving it. A smaller prescribed balance contradicts that action. The checker tests the source equations, each proposed bound, the reduction of the interval after a retraction, and every displayed menu entry.

## Why the available moves are exact

At a feasible integral solution, add a residual arrow for each direction in which a channel can still change by one. If raising a lower endpoint requires changing the provisional value, its positive residual arrow needs a path back to its tail. Such a cycle reroutes one unit while preserving the equations. Conversely the difference of two feasible solutions is an integral circulation. A feasible alternative increasing that channel therefore contains a residual cycle using its positive arrow. Reversing the argument handles a maximum. One strongly connected component computation prices every one-step move in linear graph time after a provisional solution is available. An unreachable return yields a cut proof.

For any compatible target, successively move each interval endpoint toward its target value. That target stays feasible at every step, regardless of the engine's different provisional choices. Signed-incidence recognition and each menu pass cost linear graph work. Initial feasibility uses maximum flow. Outputting every frame or rerunning a browser history costs extra, and reaching a distant integer can require many unit gestures. The engine assumes single-variable, order-convex commitments and the smallest strict interval refinement. These choices derive the two endpoint gestures once the policy is chosen. Other partial-state languages, disjunctive selections and arbitrary jumps need other tests. [Derivation and independent checks](../../../archive/docs/research/addressed/Q133.md)
