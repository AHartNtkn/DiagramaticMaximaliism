# Independently authored native brief: spanning trees

## Native data

Vertices are the five distinct labels A, B, C, D, E. An edge XY is the unordered two-element set {X,Y}; XY and YX name the same edge.

The fixed undirected graph has edge set

E = {AB, BC, CD, DE, AC, BD, CE, AE}.

A state is a subset T of E such that the graph (V,T) is connected and acyclic. Thus a state is a spanning tree of the fixed graph.

The initial state is

T0 = {AB, BC, CD, DE}.

## Authorization

Every ordered pair (T,T') of states is an authorized transition. The native brief imposes no further restriction on simultaneous edge-membership changes, no intermediate-update model, and no change-cost. It supplies no mandatory edge in the baseline.

## Human purpose

Obtain a direct A–E connection while retaining a spanning tree. Formally, produce an authorized final state T' with AE in T'.

No preference among the qualifying final states is supplied.

## Deliberately absent design information

No drawing coordinates, graphical convention, handle semantics, candidate editing operations, gesture interpretation, automatic tie-breaking policy, or renderer are supplied.

## Selection record

Authored by a separate model agent before the producing agent chose the main gesture or interface. Selection was deliberate: a small finite family permits exhaustive exact checking, while the requested inclusion has several inequivalent solutions. This is a model-agent holdout, not a human usability study or a random-domain sample. The author and producer inherit the same task instructions, so this is not statistical independence or an independently recruited designer.

The baseline above was communicated to the producer before any additional variation was revealed. Variations are stored separately.
