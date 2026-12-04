# Follow a selected object through partial observations

A control can come back to its starting value while the solution selected there moves to a different member of the same set. Given legal moves and available sensors, choose what to observe **before** the move. The workbench finds the least worst-case cost of maintaining the correct answer at every deadline. It can also take observations already made, show the compatible source histories and identify an earlier sensor choice that would have kept tracking possible.

## Choose the observations

Run these commands from the repository root. Relative paths passed to the launcher resolve inside this engine. Use a new output directory for each construction.

```sh
python3 tools/dm.py run selection_tracking plan examples/cubic.json /tmp/root-policy
python3 tools/dm.py check selection_tracking examples/cubic.json /tmp/root-policy/certificate.json
```

Open `/tmp/root-policy/diagram.html`. At tick 0, the leftmost solution to $z^3-3z=0$ is selected. Pick `["a"]`, then `["b"]`. The selection reaches the middle root. Go back and reverse the order. It reaches the right root. The endpoint control, the unordered roots and both loop counts agree. Save a transcript from the page to obtain a source-path diagram for your own sequence. [Cubic graph and sensor](examples/cubic.json)

The two graph moves have a mathematical interpretation. The derivative $3z^2-3$ vanishes at $z=1,-1$. Near $1$, writing $z=1+u$ gives $w+2=u^2(3+u)$. A small loop around $-2$ exchanges the two roots meeting at $1$. Along the real stem from $w=0$ these are the middle and right roots. Near $-1$, $w-2=u^2(-3+u)$ exchanges the left and middle roots around $2$. Thus `a` swaps middle/right and `b` swaps left/middle. The graph input supplies these permutations. General conversion of curve equations and chosen control paths to a graph requires a separate construction.

A continuous sensor can impose a bound directly. For $z^2=w$ on the unit circle, suppose each gap permits angular travel at most $V$ in either direction, each angular report has arbitrary error at most $ε<π/2$, and the starting root and angle are known. If $V+2ε<π$, successive principal report differences recover the lifted branch to an arc of angular radius $ε/2$. At equality two histories with the same reports can end at opposite roots even with an exact final control. For the unordered pair, the current control already specifies the answer. This sampling theorem applies to arbitrary-length runs of that device. The executable graph workbench takes finite event and uncertainty relations.

## Recover a lost selection

```sh
python3 tools/dm.py run selection_tracking trace examples/guarded.json examples/missed-observation.json /tmp/guarded-trace
python3 tools/dm.py check selection_tracking examples/guarded.json /tmp/guarded-trace/certificate.json --transcript examples/missed-observation.json
```

This subject has three successive branches. The two crossings after each branch report the same named gates on either route. At tick 3 the transcript records an empty report from `skip1`. The view identifies `probe1` as the observation that could still have protected every remaining deadline at that point, with worst remaining cost 8. Tick 5 is the first missed deadline. Both complete histories in the figure agree with every report. They finish at control `c3`, on sheets 10 and 15. Replace the tick-3 record with `{"time":3,"mode":"probe1","observation":["0"]}` to recover sheet 10 and meet every deadline. [Source with guarded branches](examples/guarded.json) · [Recorded observations](examples/missed-observation.json)

![Two compatible motion histories finish on different sheets at the same control.](examples/missed-observation.svg)

Each trace also exports its derived figure as `paths.svg`. Each transcript interval supplies a start tick, mode and ordered list of reported symbols. An empty list means silence. A transcript can stop early. The checker expands legal paths and allowed emissions, preserves the first missed deadline, and verifies one representative path per possible endpoint answer. If a deadline was missed, it also checks the observation policy. A proposed earlier repair must work on every continuation from that prior belief.

## Trade observations for retained information

```sh
python3 tools/dm.py run selection_tracking memory examples/cubic.json /tmp/root-memory
python3 tools/dm.py run selection_tracking budget examples/three-windings.json 3 5 /tmp/winding-budget
python3 tools/dm.py check selection_tracking examples/three-windings.json /tmp/winding-budget/certificate.json
```

With one cubic root chosen initially, three persistent states suffice and are necessary. Set `task` to `all` to allow the initial root to be chosen retrospectively. All six transport permutations can occur at a common tick, so the least capacity is six. Memory here counts retained configurations and persistent outputs at each tick with an external clock. The winding example represents $z^3=w$ on three returning routes of winding 0, +1 and −1. The three final sheets require two physical distinctions. The first sensor costs 1, the second costs 2, and a change of address costs 2. Capacity 3 and cost 5 work. Capacity 2 or cost 4 fails for that same task. [Three winding routes](examples/three-windings.json)

## Supply another subject

| Source field | Interpretation |
| --- | --- |
| `degree`, `vertices`, `edges` | A connected finite control graph and sheets numbered from zero. Each directed edge supplies `id`, `src`, `dst` and a permutation `perm`. The image of sheet $i$ is `perm[i]`. An edge may be available only at specified starting `times` or when a distinguished driver's sheet is in `driver_guard`. |
| `initial_vertex`, `initial_sheet`, `initial_driver` | Known starting control, chosen sheet and independent physical driver. The sheet and driver default to zero. Optional `sheet_names` give display labels in sheet order. |
| `task`, `horizon`, `answer_times` | `selected` asks for the control and the image of the initial selection. `all` asks for the control and every initial sheet's image in order. Include the final tick among the deadlines. |
| `modes` | Each observation has `id`, positive `span`, nonnegative integer `read_cost`, optional start `times`, and `emit` mapping edges to lists of allowed symbols. Each traversal emits one of the listed symbols. A JSON null is hidden. Missing entries use `default` or `[null]`. The reader receives the ordered word of visible emissions for the entire interval. |
| `config`, `retarget_cost` | A mode may set the persistent sensor position via its `config`; omission or `keep` retains it. Moving an already positioned sensor costs `retarget_cost` in addition to reading. Initial positioning is outside the optimization. |

Every legal physical prefix must extend to the horizon. At every reachable scheduling tick before the end there must be a legal observation interval that crosses no deadline; supply a silent wait if it is available. Movement and noisy emissions range over every allowed alternative. The user supplies that motion law, observation menu, target, clock and prices. Synthesis derives the adaptive policy, required distinctions and compatible answers.

Generate a longer family or change one physical capability before comparing:

```sh
python3 tools/dm.py run selection_tracking family 4 /tmp/branches.json --remove-motion 1
python3 tools/dm.py run selection_tracking plan /tmp/branches.json /tmp/branches-policy
```

Stage indices start at zero. `--remove-motion i` removes the second physical branch there. `--remove-discrimination i` removes its local distinction. `--heads k` changes the number of available sensor heads. The full belief search minimizes read and retarget costs over the finite menu. For unit-span modes, the bounded-register search propagates the maximum cost reaching each physical state in each register. Feasible controllers are replayed directly. Infeasibility and the minimum memory bound use exhaustive finite search. Both computation and the number of explicit paths can grow exponentially. The cost bound excludes preprocessing, the external clock, installation, the displayed figure and recovery of source witnesses.

[Proofs, sharp angular sampling conditions and device scope](../../../archive/docs/research/addressed/Q146.md)
