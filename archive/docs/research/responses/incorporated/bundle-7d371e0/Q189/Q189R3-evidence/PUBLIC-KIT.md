# Public transport notation

Use this document and holdout-engine/public-kit.json. The original native
four-place source is not needed to author with this kit.

## Values and types

X values are the native names in the kit's alphabet. G values are the indexed
permutations listed under group_values. An X value and a G value are different
types. Equal named variables denote one value; private names in a new instance
are fresh.

A G value is an actual transformation of X. The action table states where it
sends each native value. The displayed eight-strand permutation gives the same
value in a faithful action. The explicit image list and signed-generator words
specify legal marked G values. Crossings carry no over/under information.
Only the complete typed bundle is an attachment; individual display strands
are not new native variables or new public subgroup tests.

## Public cells

The following equations specify the entire local rules. Multiplication g*h
means apply h first and then g.

| Cell | Typed arguments | Local rule |
|---|---|---|
| delta | x:X, y:X, g:G | g is the unique transport sending y to x |
| act | g:G, x:X, y:X | g(x)=y |
| mul | g:G, h:G, k:G | k=g*h |
| inv | g:G, h:G | h=g inverse |
| id | g:G | g is the identity transport |
| eqX | x:X, y:X | x=y |
| eqG | g:G, h:G | g=h |
| freeX | x:X | any native value |
| freeG | g:G | any transport value |

Multiplication is serial strand connection, inverse reverses a bundle, and
identity is straight wiring. To check act, use the printed display chart:
join the transport bundle after the frame of x and compare every endpoint
with the frame of y. To check delta, use the frame of x after the reversed
frame of y. The display chart is a dictionary, not a native point constructor.

There is no X constant cell and no constant cell for a nonidentity G value.
You may give complete or partial value assignments as observation queries.
These do not become constraints in the unmarked authored relation.

## Authoring data

An authored JSON file has:

- variables: a map from fresh variable names to X or G;
- parts: a list of records with op and args, using the cells above;
- boundary: an ordered list of declared variable names to expose;
- optional preserve_probes: declared private names whose joint values must be
  preserved in a promotion.

A repeated name is one variable, including when repeated within a cell.
All cell equations hold simultaneously. Hiding an identity is existential
projection, with counts tracked according to the declared promise.

## Complete assemblies as new parts

Export the ordered public identities and their types, the exact joint relation,
and the number of actual private assignments per public tuple when counts
matter. For a functional circuit, also state its composite group/wiring formula:
this explains its local law without an opaque truth-table nickname.

A downstream author may use this export as one new cell. The downstream
author does not need the former private names or the former individual cells.
Counted composition multiplies independent private multiplicities and sums
over public identities that are newly hidden.

Separate marginal relations or marginal counts do not specify correlations.
Future access to a discarded native representative must have been promised.
A preserved representative of g consists of an anchor v:X and numerator
u=g(v); retaining a count of eight does not recover v.

## What is counted

The engine counts actual canonical X/G assignments, including any actual
private assignments of imported macro instances. It does not count the
native-pair witnesses used to define the abstract G sort.

For exact original native assignment counts, refine a native relation using
its uniquely determined transports, or include an actual native X identity
as a frame. The frame compiler then has one native assignment for each typed
assignment. If a construction has no X identity, adding a new free frame
multiplies its native count by eight. A quotient count and that framed native
count must not be interchanged.

The human-facing diagram rules and the JSON specify the same finite typed
incidence relation. The JSON is an exact interchange format; a renderer may
place its cells anywhere without changing their named identifications.
