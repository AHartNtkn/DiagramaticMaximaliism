# Frozen native and scene interface

## Native packet

Supply ordinary mathematical data only, in JSON:

- `title` and `subject`: prose identifying the mathematical subject and question.
- `variables`: an ordered mapping from variable names to nonempty finite lists
  of distinct integers. At most four variables and sixteen total assignments.
- `items`: two to four records with unique ASCII identifier `id` of at most sixteen characters and native Boolean
  `formula`. A formula has no drawing vocabulary.
- `goal`: a nonempty list of item IDs. The question is whether one native
  assignment satisfies all those items simultaneously.

The interpreter also evaluates every nonempty subset of the item IDs. This
means at most fifteen native queries. It enumerates native assignments itself;
the author does not provide a truth table, drawing coordinates, distances,
positions, shapes, a correspondence, or a target-specific geometric oracle.

Native expressions are integers, booleans, or prefix lists. Operators are
`var`, `add`, `sub`, `mul`, `mod`, `pow`, `sum`, `tuple`, `eq`, `ne`, `lt`, `le`,
`gt`, `ge`, `and`, `or`, `not`, `implies`, `xor`, `all_distinct`, and `in`.
`["var","x"]` reads native variable x. `in` takes an expression and a literal
list of integers. `mod` requires a positive modulus; `pow` requires an exponent
between zero and eight. No operator consults geometry.

For the heldout challenge use three or four items, each individually
satisfiable, with distinct native truth sets. Select one mathematically
meaningful primary problem and one change of its native laws. The primary
problem must have at least one subfamily whose pairwise satisfiability does
not settle its joint satisfiability. This is a native diagnostic, not a request
for a chosen depiction. Keep the IDs compatible across the two packets.

Commit both packets, their native explanation, and the private independent
native checker before running any design method. Do not test candidate
problems against the geometric engine before committing. The independent
author must supply no reference geometry to the runtime planner.

## Candidate output

A candidate is a JSON scene accepted by `visual.py`. It has a list of marks
with `id`, visible native `owner`, and elementary geometric `pieces`, plus a
Boolean `reader` expression. Multiple marks may have the same owner. All
queries reuse the same marks; there are no marks indexed by query subsets or
printed Boolean answers. Total budget: sixteen primitive pieces, at most four
pieces per native owner, rational coordinates of numerator and denominator
absolute value at most 64, coordinate magnitudes at most 8 before rendering.

Available pieces are points, straight segments, rectangles, and polygons.
Unions are formed by several pieces with the same owner. Coordinates and
piece kinds are outputs, not fields in the native packet. A geometric
interpretation need not preserve the recognizable marks of the donor.

The generic reader may inspect common intersections, unions, convex hulls,
dimension, area, spans, projections, containment, contact, connectivity, and
Boolean combinations and quantification over selected marks. See `visual.py`
for the exact grammar. It cannot access native formulas, answer tables,
construction logs, or hidden annotations. Native item IDs select owned ink;
the reader cannot branch on their spelling.

The primary scene has no native-assignment witness decorations. The generic
renderer supports decorations for other uses, but the primary verifier sets
this budget to zero. Native meanings, witness extraction, and their proofs
must be proposed at runtime; no native-to-geometry binding is preinstalled.
The independent checker evaluates any claimed meanings after construction.
All permutations of each selected native subset are checked so the native
set query cannot depend on the order of its visible owner names.

The runtime proposal also includes `interpretation.md`: source-account
alternatives, proposed transfer and failure conditions, how the marks and
arrangement support a native reading, a native proof, and an accounting of
all target-specific construction decisions. This prose is an output of the
runtime planner, not an adapter supplied by the method's implementation author.
