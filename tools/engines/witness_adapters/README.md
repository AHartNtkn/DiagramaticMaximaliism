# Return native witnesses from cuts and paths

Start with native selection identifiers, observations and operations. The method derives the translation that a graph solver needs. You can read an actual returned cut or path back in the original subject, including when two optimal target outputs name different selections.

## From native operations to minimum cut

Give total native meet and join tables, rational scores and any native interval bounds (`lower`, `upper`). The procedure checks the distributive-lattice laws, recovers threshold coordinates from join-irreducible elements and solves exactly for nonnegative pair-edge capacities and unary terms. A finite penalty enforces the valid threshold combinations. The result includes the network, capacity, matching flow, native decoding of a minimum cut, and its score. A violated law or separating linear combination can rule out the advertised encoding. The figures show the actual output and allow the reader to inspect alternative optimal cuts.

From the repository root run

```sh
python3 tools/dm.py run witness_adapters examples/release.json /tmp/release-cut.json --html /tmp/release-cut.html
python3 tools/dm.py check witness_adapters examples/release.json /tmp/release-cut.json
python3 tools/engines/witness_adapters/workbench.py read tools/engines/witness_adapters/examples/release.json /tmp/release-cut.json tools/engines/witness_adapters/examples/alternate-cut.json
```

Both `unused` and `left-ready` have minimum score zero. The returned cut in the example decodes to `unused`. Another permitted cut decodes to `left-ready`. Joining the former with `right-ready` returns `right-ready`; joining the latter returns `both-ready`. Readback needs the native join operation. Replacing the source in the build command with `examples/penalty.json` leaves both original minima intact. The changed score violates a necessary cut inequality, which the separating certificate exposes. The cheaper direct procedure for a single optimum simply scans the native score table.

The exact compatibility claim requires all native scores and meet/join operations to be preserved and every optimal return to decode, including under a requested interval. It allows arbitrarily many duplicate or constant coordinates. Every vertex must have a native meaning. Independent latent vertices that only help an optimization, encodings for a weaker use, and a different target solver are outside the rejection. An empty interval is a separate outcome. The rational feasibility calculation can be expensive as the number of states and thresholds grows.

## Paths with native identity

Provide observations, a deterministic partial transition table, goal states, the exact starting state and an optional required length. The route compiler merges precisely states agreeing on observations, goal membership and all future enabled actions and readings. The solver works on those classes; readback replays the action word from the original start. A negative answer includes a closed set of reachable quotient positions. With an exact length a position also records how many steps have been taken.

```sh
python3 tools/dm.py run witness_adapters examples/parallel.json /tmp/parallel-route.json --html /tmp/parallel-route.html
python3 tools/dm.py check witness_adapters examples/parallel.json /tmp/parallel-route.json
python3 tools/dm.py run witness_adapters examples/twisted.json /tmp/twisted-route.json --html /tmp/twisted-route.html
python3 tools/dm.py check witness_adapters examples/twisted.json /tmp/twisted-route.json
```

Each example has four station faces and two tracks. A four-step circuit returns to the selected native starting state on parallel tracks. The twist exchanges those tracks after four steps. Including the destination goal in the equivalence and retaining the original start are essential. A quotient class alone may contain several distinct native selections.

The cut and route procedures recognize different structural conditions. The native contract chooses the operations to preserve and the candidate method. Both builders accept additional input files using the schema of the corresponding example. [Mathematical review and check counts](../../../archive/docs/research/addressed/Q170.md)

## Can the operation marks serve as graph-cut vertices?

A [lattice mark design](../lattice_mark_design/README.md) supplies actual predicates and a binary code for every native selection. Give the workflow those same native operations and a score. It obtains the marks, checks each native meaning against the graph-cut interpreter's thresholds, fits the score, and reads a returned minimum cut on the original marks. The designer chooses to retain meet independently, asks that both operations and the score remain exact in the cut, and supplies the score and any interval bounds.

```sh
python3 tools/engines/witness_adapters/mark_cut.py tools/engines/witness_adapters/examples/release.json
python3 tools/engines/witness_adapters/mark_cut.py tools/engines/witness_adapters/examples/penalty.json
python3 tools/engines/witness_adapters/mark_cut.py tools/engines/witness_adapters/examples/three-atoms.json
```

The first case returns `unused` shown by the three marks `000`. Changing only the waiting penalty preserves every mark and its native meaning. A separating score inequality now rules out the cut interpretation. On the lattice with three atoms the marks can still perform a join with a two-input contact: combining `a` and `b` must raise the third mark to return `top` (`111`). Their raw union gives `110`. A graph-cut vertex dictionary that preserves both operations independently cannot exist on this lattice. [Translation](mark_cut.py) · [Changed-input checks](test_adapters.py)
