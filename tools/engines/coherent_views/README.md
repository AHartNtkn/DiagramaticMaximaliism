# Carry a selected mark between overlapping views

A shared edge can have several explanations. If a user selects one explanation and changes views, which mark can carry that selection? Start with local graphs and the maps identifying their common vertices. The engine builds local marks, derives their admissible correspondences and prices the resulting system. It also reports which pairs of vertices the subject leaves unspecified.

## Build and read the views

From this directory, with Python 3.10 or later:

```sh
python3 coherent.py examples/shared-edge.json --all-optima --output /tmp/coherent-marks.json
python3 verify.py examples/shared-edge.json /tmp/coherent-marks.json
python3 render.py examples/shared-edge.json /tmp/coherent-marks.json /tmp/coherent-marks.svg
```

Open the SVG and follow the two columns of the center panel. Both columns mark the same pair of vertices. Each carries a different selection to the left and right views. Their pairings can be swapped. Both choices minimize the total number of local records at six. The source admits sixteen possible graphs on the combined vertices because it leaves four cross-view adjacencies unspecified. The two optimal displays choose values for those pairs. A query about the original data should preserve the uncertainty.

Each context has an `id`, a list of `vertices` and undirected `edges`. Each edge of the context tree names its `left` and `right` contexts and an `overlap` set with injective maps `left_map` and `right_map`. Vertex names are local to their context. An omitted pair inside a context is a known nonedge. The source may contradict itself on an attachment, in which case the engine gives the conflicting observations.

The procedure assumes a reader who recognizes adjacency by finding a mark incident to both vertices. Each mark therefore has clique support. The source attachments determine its visible trace by inverse image. A designer supplies a threshold of one or two vertices for a trace to be visible. Every exposed mark must match exactly one record with the same trace at the other end, and an identity travels through a connected set of contexts. Under these conventions the engine generates every useful possible transported mark, then chooses a family covering every local edge. It derives the selected supports and matches from the graphs. With arbitrary relabeling the complete optimum family transports. The first displayed optimum also depends on enumeration order.

The default objective is summed local records. Ask for all minimizing families with `--all-optima`. To charge two fields per local record, one per incidence and one per directed correspondence entry, run:

```sh
python3 coherent.py examples/shared-edge.json --weights '{"local_records":2,"incidences":1,"transport_entries":1}' --all-optima --output /tmp/coherent-storage.json
```

This criterion chooses seven records and 34 fields. The six-record designs need 36 fields. `--caps '{"center":1}'` imposes a local record limit. A failed cap is a statement about this representation policy. Search enumerates local cliques and coherent assignments and can be exponential. The checker independently verifies local readings, global restrictions, correspondences and costs for a returned design. Certifying a minimum or ruling out all possibilities needs the complete search or a separate lower bound.

## Recover what a set of order views allows

```sh
python3 history.py examples/projected-orders.json --output /tmp/compatible-histories.json
```

Supply named events and local views of any of three kinds: a list in order, a bijective rank function, or required precedence pairs. The common subject here is a total event history. The program counts its compatible orders and classifies each comparison as forced or undetermined. A cycle gives a witness of incompatible local selections. A selected actual history can be supplied separately with `selected_history` to compute what its projections retain.

In the example the local observations are `a<b<c` and `d<b`. Their two global orders are `a,d,b,c` and `d,a,b,c`. Projecting onto either supplied view loses their difference. The deterministic sample in the output is one possibility. Exact counting uses the subsets of events that can already have occurred.

[Shared-edge graph](examples/shared-edge.json) · [Local order views](examples/projected-orders.json) · [Mathematical result and independent checks](../../../archive/docs/research/addressed/Q122.md)
