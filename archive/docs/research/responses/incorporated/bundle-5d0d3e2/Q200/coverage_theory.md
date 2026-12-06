# Supplemental semantic-channel calculation for Q200

This note records the earlier bounded-search and tiny-raster calculation. Its arbitrary reader decoder is treated as available to an ideal semantic-channel reader; its delivery is not part of the experiment's costs. The result is not the revised end-to-end design certificate. `continuation/general-method.md` supplies operational coverage, fixed initial knowledge, actual decoder transmission, and a resource bound derived from an incumbent. `continuation/physical/README.md` instantiates those obligations on the native quadratic classification task. The unrestricted optimization obstruction below is a separate boundary result, not a resolution of the broader Q200 request.

## 1. Derive distinctions from the task, including witnesses

Let `X` be the legal native states, `Q` the legal queries, and `W(q)` the
allowed responses. Let `V(x,q,w)` mean that response `w` satisfies the
native task on `x`. A response can be an answer pair, an intermediate
vertex together with its two incident edges, or a proof of the native
claim. Those native requirements belong in `V`; an existence bit is
inadequate when `V` requires a named witness. This note's simple formulas
assume no additional requirement to inspect specified marks. For that
requirement use the extra display/history predicate E from Section 1 of
Q200-resolution.md. Native validity alone does not prove the marks were
inspected; bounded-transducer synthesis checks that predicate as well.

For a complete observed history `h`, let `K(h)` be all native states
consistent with that history, the display convention, and the allowed
device noise. The reader may stop at `h` exactly when

    exists w in W(q). forall x in K(h). V(x,q,w).

This condition is necessary because the reader must produce the same
response on indistinguishable histories. It is sufficient by outputting
the common response when a permitted procedure can compute and return it;
that procedure's acquisition and execution must be charged in an executable
reader model. For a joint task on one selected native index `s`,
use the validity relation for `(answer_1(s),answer_2(s))`, or for one
selection `s` and its two proofs. Do not permit unrelated selections in
the two coordinates.

For deterministic answers `f_q(x)`, a terminal history must be
monochromatic for `f_q`. For witnesses the obstruction is a hypergraph:
a set `S` is forbidden at a leaf when

    intersection { {w : V(x,q,w)} : x in S } = empty.

Pairwise tests are insufficient. Three states can admit respectively
`{a,b}`, `{b,c}`, and `{a,c}`. Every pair admits a common witness; all
three together admit none. This is why a pairwise answer-confusion graph
is not a complete general method for witness recovery.

This derivation selects the necessary distinctions without proposing
geometric features. Geometry then has to make the distinctions available
through the independently specified physical observation operations.

## 2. What complete bounded finite search can assert

A **closed finite brief** specifies the following data.

1. Finite effective `X`, `Q`, and `W`, with decidable validity `V`.
2. A finite physical state set `P`: for example, every binary bitmap on
   a fixed raster, rather than a selected list of chart types.
3. A finite low-level renderer instruction set, its exact native source
   operations, and bounds on program size, execution time, and memory.
   Instructions have computable effects on the finite state sets.
4. A finite reader action alphabet and observation alphabet, with their
   exact transitions. This includes permitted comparison, navigation,
   selection, and view-changing operations. A nondeterministic channel
   models bounded error; a rational stochastic channel supports a stated
   probabilistic objective. Finite reader-memory and horizon bounds are
   explicit. The reader does not receive a hidden true answer or the
   native source without paying for an allowed access operation.
5. Computable finite cost vectors for loading, rendering, storing,
   inspecting, switching views, locating and retaining a selection, and
   delivering a response. A scalar preference or probability distribution
   is optional: without it, return the Pareto set.

**Finite completeness theorem.** Enumerating every renderer program
within the bounds and every reader transducer within the bounds decides
whether an adequate design exists, returns all attainable nondominated
cost vectors with implementations, and terminates. It also produces a
finite exhaustive certificate that no allowed implementation improves a
returned vector.

**Proof.** The bounded program and transition-table sets are finite.
Every program can be simulated within its declared execution bound.
For each pair of renderer and reader, enumerate every `(x,q)` and every
permitted observation branch up to the reader horizon. Reject the pair
if it fails to terminate with a response satisfying `V`, exceeds a
resource bound, or violates a physical constraint. Compute each accepted
cost vector, then delete each vector strictly dominated coordinatewise.
Every allowed implementation has one of the enumerated descriptions,
so no allowed implementation is omitted. Conversely, every retained
vector is realized by the accompanying implementation. Finite sets have
attained minima. This proves termination, soundness, and coverage.

The proof covers raw pixel fields and bounded low-level programs, not
only diagrams chosen by a researcher. It therefore closes a specified
finite physical and computational class. The class restriction is
substantive: an omitted global comparison action, extra memory cell,
larger page, or new sensor can change the answer.

There need not be an externally supplied feature grammar. All possible
finite action histories, hence all events measurable by the reader,
are generated by the action/channel model. The common-witness test
assigns native warrant to each event. A relation with no permitted
observation action cannot be declared visually accessible by fiat.

For a static raster and unit-cost site inspections, reader synthesis can
use dynamic programming on possible-state sets. At set `S`, stop if the
common-witness intersection is nonempty. Otherwise try each site that
splits `S`, recursively solve its nonempty color classes, and minimize
`1 + max(child cost)`. If no split works, the cost is infinite. This
computes discovery cost as well as verification; it never assumes that
the analyst's already-scanned certificate is free to locate.

### Creation versus search

Loading, running, and storing a selected renderer can be included in
the optimized vector. The actual computation spent synthesizing that
renderer is additional creation work and must be reported. Exhaustive
search certifies the optimum within the implementation class; it does
not prove that exhaustive search is the cheapest invention procedure.
For one specimen, the search can cost more than using a known chart or
solving the native task directly. A claimed overall improvement must
include that search cost, or state that the synthesis is amortized over
a specified reuse count.

## 3. A small exhaustive synthesis that invents a useful derived field

`coverage_synth.py` is complete standard-library Python. The source is
`(a,b)` in `{0,1}^2`. The independent native tasks are to return `a`,
return `a xor b`, and return their ordered pair for the same source.
The reader may inspect one addressed binary site at unit cost. Every
map from four native states to a width-bit raster is enumerated; every
reader decision tree is solved by the common-witness recurrence.

The run checks the following exact results.

| Width | All maps | Adequate for all tasks | Use frontier | Attaining maps |
|---:|---:|---:|---|---:|
| 1 | 16 | 0 | none | 0 |
| 2 | 256 | 24 | `(1,1,2)` | 8 |

In source order `00,01,10,11`, the lexicographically first optimal map is
`00,01,11,10`. Its two visible bits are `a` and `a xor b`. Thus the
algorithm derives and displays a new task-relevant field; it was not
given that field as a candidate design. The raw `(a,b)` raster has use
cost `(1,2,2)`. When the second native reading is changed to `a`, one
pixel suffices and the frontier is `(1,1,1)`.

The lower bounds are independent of enumeration: each nonconstant
single-bit answer requires at least one binary observation; the joint
answer has four possibilities, requiring worst-case depth at least two.
Two physical bits permit four codes. Exactly the 24 bijections of four
source states onto four codes are adequate for the joint task. To make
each independent single-bit task available in one read, assign the two
tasks to the two sites and independently complement their polarities:
`2! * 2^2 = 8` maps.

These are use costs. A literal fixed-width LUT implementation stores
eight bits for every two-site map, reads two native source bits to
address it, and writes two output bits; all candidate map tables then
have equal implementation cost. The exhaustive synthesis still tests
256 candidates. A streaming arithmetic implementation instead pays one
extra XOR per source render for `(a,a xor b)` relative to `(a,b)`.
Arithmetic cost, pixel inspections, and reader time are distinct units;
do not add them without an exchange rate. Query multiplicities and
decoder implementation costs determine any total-work comparison.

## 4. A noncircular undecidability obstruction

Fix once and for all a one-pixel display with two colors and a reader
that can inspect that pixel and output one bit. Let `M` be a finite
program and let the hidden native state be `n >= 0`. Define the task

    f_M(n) = 1 if M halts during its first n simulated steps, else 0.

Choose the time convention so that `f_M(0)=0`. Every `f_M` is total and
computable, and checking one proposed answer on a specified `n` always
terminates. There is no totality ambiguity. The renderer that simulates
`n` steps and paints `f_M(n)` is a total adequate renderer for every `M`.

Consider the minimum number of different physical outputs used by any
adequate renderer over **all** native states `n`.

* If `M` never halts, a constant black pixel is adequate and the minimum
  is one.
* If `M` halts at step `h`, the native states `0` and `h` require different
  answers. Any adequate renderer must distinguish them; the minimum is
  two, attained by the faithful renderer just defined.

An always-terminating exact optimizer for this finite reader and finite
pixel device would therefore decide whether arbitrary `M` halts. Such
an optimizer cannot exist. The obstruction is **uniform validity over
an unbounded native state family**, not lack of a clever chart catalog,
unknown human salience, or possibly partial native evaluation.

A useful missing resource is a finite scope `0 <= n <= N`. Simulate
`M` for `N` steps. If no halt occurs, the constant diagram is valid on
that scope; otherwise the two-color diagram is required. This yields a
complete bounded design and a valid stopping rule. It does not license
the corresponding unbounded conclusion. A supplied decision procedure
for uniform validity on a restricted native theory is another genuine
way to restore exact synthesis.

## 5. Omitted reader capability can reverse the geometry

Let the source again be two independent bits, and require both bits as
one answer. The physical page has a two-by-two binary raster, with at
most two source-dependent sites. All other sites are fixed blank.

* `D_H` places the two bits along the top row.
* `D_V` places them along the left column.

Reader `R_H` may sample any individual site at cost one and may sample
the complete top-row pair at cost one. Reader `R_V` may sample any
individual site at cost one and may sample the complete left-column
pair at cost one. Neither has the other's pair operation. Both satisfy
the same weaker statement that they can inspect individual sites.

| Reader | `D_H` | `D_V` |
|---|---:|---:|
| `R_H` | 1 | 2 |
| `R_V` | 2 | 1 |

The values follow by counting distinguishable outcomes: a single
individual binary sample has at most two outcomes; the joint task has
four. Sampling the wrong pair returns one varying bit and one fixed
blank, still at most two outcomes.

With only two varying sites, no design can make both readers complete
in one operation. Both the top row and left column would have to carry
four distinct patterns, requiring both sites in each to vary. Their
union has three sites. A third source-dependent site would permit
duplication and remove this obstruction by relaxing the stated
source-sensitive-channel capacity. That capacity is not automatically
an extra storage, ink, or write-time charge; those costs require the
actual physical implementation. With no penalty for a third channel,
duplication can dominate the two-channel alternatives in the stated
reading costs.

Thus the missing datum is concrete: which multi-site observations the
reader can perform, or whether a third varying site is affordable.
Supplying it selects horizontal placement, vertical placement, or a
three-site duplicated design. These are stipulated access models, not
empirical claims about people.

## 6. Exactly what remains empirical

The theorems concern allowed observations, witness warrant, error,
memory, and accounted work. A fully informed optimal reader can ignore
an irrelevant mark. Calling that mark distracting requires an attention
or reader-action model; actual distraction, faster noticing, or improved
learning requires reader evidence. A mathematical model may predict
these only conditionally on independently calibrated behavioral inputs.
Native semantics and a resolution bound alone do not supply them.

These semantic-channel results supply supplementary examples. General
closure for the stated formal class is established in Section 1.5 of
Q200-resolution.md through operational coverage, native-derived tests,
paid reader control, and the incumbent-box stopping theorem. Conditional
choices are permitted by Q200; different profile optima do not refute
that goal.
