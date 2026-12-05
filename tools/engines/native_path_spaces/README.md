# Place event states and read an admissible path

Give a list of events, their prerequisites, and optionally consecutive state sequences that are forbidden. A state records the completed events. One move adds or removes one event while keeping every prerequisite satisfied. The method derives axes from chains of events and lets the reader trace a native route through a specified intermediate state.

From the repository root, run

```sh
python3 tools/dm.py run native_path_spaces examples/taboo.json /tmp/route.json --start 00 --goal 11 --via 01 --html /tmp/route.html
python3 tools/dm.py check native_path_spaces examples/taboo.json /tmp/route.json --start 00 --goal 11 --via 01
```

Open the HTML and use **Restart witness** and **Next witness step**. All four marked positions are native. The two-move route through 10 is legal. The request to pass through 01 requires four moves. At 01 the legal next step depends on how the reader arrived. Enter `00 01 11` in **Check a proposed history** to see the refused step and the retained legal prefix. Select **Two independent events** and load the example to remove the prohibitions; the same passage is now legal. The figure accepts new sources and endpoint selections and exports an independently checkable search certificate.

## What the space means

Each prerequisite pair is ordered as `[earlier, later]`. The bit positions in `start`, `goal` and `via` follow the input event order. Each integer coordinate counts a completed prefix of one chain. A minimum chain cover gives the fewest axes of this kind. At width at most two the full chart is a planar corridor. The browser draws at most 2,000 dots and admits up to 40 events and 20,000 reached search records. A display or search limit leaves the reading unresolved.

For a history-independent source, unrestricted shortest length equals the number of differing event bits. The command-line method removes differing present events in reverse dependency order, then adds missing events in dependency order. Requiring a waypoint adds the two exact leg lengths. No enumeration of all states is necessary. The JSON gives the route and coordinate chains. For forbidden consecutive histories, the search retains the relevant suffix as it reaches each state, including the waypoint. The returned reachable-set and distance certificate checks shortest length or impossibility. The search may be exponential in compact input size. The interactive viewer searches the finite lifted graph for either kind of source.

Filled cells encode groups of independently executable changes. Their nonintegral positions describe partial progress introduced for reading the diagram. On an unrestricted source, the exact `Source.decode_path` method in [the compiler](paths.py) serializes a finite rational piecewise-linear curve with native endpoints into a legal event history. With a history filter the viewer authorizes only the checked moves. Native moves, unit cost, prerequisite semantics and the reading of fractional progress determine the scope. Geometry for a subject with different native path or interchange laws needs a separate warrant. [Proof and independent checks](../../../archive/docs/research/addressed/Q169.md)

## Derive a route directly from lattice tables

With a named finite lattice and the native task of traversing its undirected cover graph, the event list itself can be derived. The [view dictionary calculation](../view_dictionaries/README.md) checks the lattice laws, derives its nonzero join-irreducible elements, and tests distributivity. In a distributive lattice every element corresponds to the order ideal of irreducibles below it. The order on irreducibles gives prerequisites. A cover changes one event. The workflow computes a route and checks each decoded step directly against the input tables.

```sh
python3 tools/engines/native_path_spaces/lattice_routes.py tools/engines/selection_identities/examples/diamond.json bottom top --via b
python3 tools/engines/native_path_spaces/lattice_routes.py tools/engines/selection_identities/examples/three-atoms.json bottom top --via b
```

The four-element lattice yields `bottom → b → top`. In the five-element lattice the three atoms are incomparable, so the event chart would permit activating a and b without c. No lattice element has that reading. Their native join is top, where c is also active. The tool reports the false step from a into the proposed two-atom position and gives a failed distributive identity from the original tables. The native cover route through b still exists. The obstruction concerns interpreting this event space as the whole lattice. [Runnable handoff](lattice_routes.py)
