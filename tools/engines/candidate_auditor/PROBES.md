# Public finite probes and independent expected facts

Run `python3 -I probe_builder.py` to reproduce the five JSON bundles in
`probes/`. Four bundles each compare two candidates; the fifth tests the
stabilizer obstruction. `probes/expected.json` records literal, independently
derived facts. The builder does not import either auditor and does not read an
audit report. These are development probes, not the post-freeze holdout.

All four pairs have equal contract IDs, universes, viewport, grid, and
law/cue/modality/view/edit/gesture ID sets within the pair. Every candidate
supplies every schema field. All scalar data use reduced rational strings.
The only JSON integers in the candidate bundles are expression coordinate
indices. State indices below are evidence labels assigned by the schema's
ambient-state enumeration.

Run `python3 -I test_probes.py` for the independent expectation checks. It
executes both `engine.py` and `checker.py` with `-I` and with `-I -O`, using
a temporary empty working directory. It checks every literal expectation key,
rejects unmapped keys, checks canonical input digests, and requires identical
reports with optimization enabled. Reports are saved only after all checks
pass. `reports/public_probe_results.json` records source, input, and report
hashes together with the check counts.

The expectation vocabulary `raw` corresponds to the report modality ID
`observation`; `snapped_geometry` corresponds to `grid`. Numerical witness
ties have no specified source-index ordering. The tests therefore verify both
the literal witness below and the report's selected witness by exact rational
arithmetic. They require the same minimum value, not the same tied minimizer.

## 1. Table-dependent diagonal versus arithmetic diagonal

The coordinates are `(x,y,z)` with each coordinate in `{0,1}`. Both candidates
have precisely

| Index | Ambient and legal state | Semantic label | Task answer |
| --- | --- | --- | --- |
| 0 | `(0,0,0)` | `(0,0)` | `0` |
| 1 | `(0,0,1)` | `(0,1)` | `0` |
| 2 | `(1,1,0)` | `(1,0)` | `1` |
| 3 | `(1,1,1)` | `(1,1)` | `1` |

The table candidate admits a tuple when `y=lookup(x)`, with the two literal
rows `0↦0`, `1↦1`. The arithmetic candidate admits it when `y=x`. The law is
`y=x` in both declarations. It holds throughout their equal ambient sets.
The table dependency forces tier E in the first declaration; the lookup-free
ambient expression gives tier A in the second. The runtime lookup counts are
respectively one and zero.

The independent coordinate `z` is retained; this is not a one-answer
singleton. Observation and geometry are `(x,z)`, so all four epistemic
partitions are the discrete partition. Task separation is `1`, task radius
`1/2`, state separation `1`, and grid margin `1/2`. Since `M=C`, drag clearance
is infinite and the selected repair is identity. For every distinct binary
pair, squared Euclidean distance equals L1 distance, so its identity-repair
bisector margin is `1/2`, including pairs differing in the redundant `y`
coordinate. Every audited modality is task adequate.

**Expected comparison:** `algebra.intrinsic` strictly dominates
`algebra.table`. The strict coordinates are A, A+L, and runtime table freedom.
This certifies declared syntax and finite consequences. It does not infer the
historical provenance or conceptual naturalness of a formula.

## 2. Coincidence, legal refutation, and invariants

The four states are indexed `(x,p)=(0,0),(0,1),(1,0),(1,1)`. Task is `x` and
observation is the single scalar `xp`. The raw reader sees `0,0,0,1`.
Geometry is `(x,p)` and an additional numeric modality exposes `x`.

Both declarations name `g:toggle` with proposed transition
`(x,p)↦(x,1-p)`. Its guard is false in `coincidence.static` and true in
`coincidence.drag`. Thus static successful reachability consists of four
singletons. Dynamic successful reachability consists of `{0,1}` and `{2,3}`.

For the dynamic declaration, states 0 and 2 have equal initial observation.
Their reachable-output sets are respectively `{0}` and `{0,1}`. The word
`[g:toggle]` sends state 2 to state 3 with output `1`, which state 0 cannot
reach. Consequently:

| Candidate | E0 | E1, E2, E3 |
| --- | --- | --- |
| static | `{0,1,2} / {3}` | `{0,1,2} / {3}` |
| drag | `{0,1,2} / {3}` | `{0,1} / {2} / {3}` |

The dynamic invariant Boolean algebra has atoms `{0,1}` and `{2,3}`: `x` is
unchanged by every legal toggle. Joining equal-observation states joins these
two atoms, so the raw-observable invariant algebra has one atom `{0,1,2,3}`.
This distinguishes a trajectory invariant from a predicate readable from
every single initial observation.

Three cues separate warrant, task certification, and drag persistence:

| Cue | Salience test | Proposed meaning | Classification at true states | Refutation in dynamic candidate |
| --- | --- | --- | --- | --- |
| coincidence | `p=0` | `x=0` | Incidental at 0 and 2 | `0→1`, `2→3` |
| zero_fiber | `x=0` | `x=0` | Discriminative at 0 and 1 | None; invariant |
| positive_output | `xp=1` | `x=1` | Discriminative at 3 | `3→2` |

The coincidence cue is unwarranted at state 2. The positive-output cue is
warranted even though a legal toggle makes it false. Therefore cue refutation
alone does not establish semantic unwarrantedness. The only minimal cue
certificates are `{zero_fiber}` at states 0 and 1 and `{positive_output}` at
state 3; state 2 has none.

Every successful toggle crosses the coincidence cue's finite edge cut.
Only `2→3` and `3→2` cross the positive-output cut; none crosses zero_fiber.
The static declaration has no successful edges and no cue refutations.

Both candidates have task radius `1/2`, grid margin `1/2`, drag clearance
infinite, and Voronoi margin `1/2`. Raw task collisions are exactly `(0,2)`
and `(1,2)`; numeric and snapped-geometry readings are adequate.

**Expected comparison:** the drag candidate strictly dominates the static
candidate through E1, E2, E3 and successful action capability. Its remaining
comparison coordinates are equal.

## 3. A finite base return and a reset with less trace discrimination

States `(s,p)` have the same binary-square indexing as above. Semantic labels
and task answers both equal `(s,p)`. Observation is `sp`; base is `p`.

The cycle declaration has the exact transition

`0→1→2→3→0`.

Equivalently it toggles `p` on every step and toggles `s` precisely when the
old phase was `1`. The reset declaration has transitions

`0→3`, `1→3`, `2→3`, `3→0`.

Every start in either declaration can reach both outputs `0` and `1`.
Hence E0 and E1 are `{0,1,2}/{3}` in both. In the cycle, the one-command word
`[g:step]` distinguishes states 0 and 2: their final outputs are `0` and `1`.
All four shifted output sequences are distinct, so E2 and E3 are discrete.
In the reset, starts 0, 1, and 2 all reach state 3 after one command and have
equal initial outputs; every later visible record is equal. E2 and E3
therefore remain `{0,1,2}/{3}`.

The cycle's shortest nonempty return to the same base and a distinct state
is `step²` at every start, with endpoints `0↦2`, `1↦3`, `2↦0`, `3↦1`.
This is a finite base-return witness. No claim about a continuous covering
space is required. In the reset, the corresponding shortest witnesses are
`1↦3` by `step` and `2↦0` by `step²`; starts 0 and 3 have none. The reset's
one-step inversion failure has sources 0 and 1 and target 3. The cycle has
no one-step collision.

Both ordinary graphs have one weak connected atom, and their observable
invariant algebras likewise have one atom. Both candidates have identical
conditioning: task radius `1/2`, grid margin `1/2`, infinite drag clearance,
and Voronoi margin `1/2`.

**Expected comparison:** the cycle strictly dominates the reset in E2 and
E3; all other compared coordinates are equal. The four-state cycle is the
smallest cyclic example with a two-state base, two states above each base
value, and a nontrivial finite base return at every start. This is a
restricted minimality statement, not a claim that strict E1/E2 separation
requires four states.

## 4. Coupled repair versus display conditioning

The raw coordinates are `(s,p,r)∈{0,1}³`. Legality is `r=sp`. The semantic
label is `(s,p)`, task is `s`, and observation is `r`. The two linked views
are phase `π_phase(s,p,r)=p` and result `π_result(s,p,r)=r`. Both view repairs
are identity. Global repair is `R(s,p,r)=(s,p,sp)`.

The compact candidate restricts `M` to the legal graph. Its legal indices are
`0:(0,0,0)`, `1:(0,1,0)`, `2:(1,0,0)`, `3:(1,1,1)`.
The spread candidate admits the full cube, with legal indices `0,2,4,7` in
lexicographic order.

There are no ordinary commands. The coupled command `e:phase_toggle`
requests `t=1-p` and lifts it to `(s,t,st)`, preserving the declared anchor
`s`. Its unique admissible legal lift makes all three lens laws true.
The initial outputs are `0,0,0,1`; E0, E1, and E2 therefore agree. Coupled
editing separates the initially identical starts with labels `(0,0)` and
`(1,0)`: their new result-view observations are `0` and `1`. E3 classes are
`{(0,0),(0,1)} / {(1,0)} / {(1,1)}`.

The law `r=sp` receives A in compact and E in spread. Every view commutes
with repair in compact because every ambient state is legal. In spread,
the phase view still commutes, but the result view fails at ambient indices
1, 3, 5, and 6. At the least counterexample `(0,0,1)`,
`π_result(R(0,0,1))=0` while `r_result(π_result(0,0,1))=1`.
The declaration still has valid global repair and valid phase lens laws;
the failed claim is the commuting result-view square.

The compact display uses `(s/4,p/4)` and the spread display uses `(s,p)`.
Both use grid step 1 and viewport `[-1,2]`.

| Audited coordinate | Compact | Spread |
| --- | --- | --- |
| Task separation | `1/4` | `1` |
| Task radius | `1/8` | `1/2` |
| State separation | `1/4` | `1` |
| Grid margin | `1/4` | `1/2` |
| Drag clearance | `inf` | `1` |
| Voronoi margin | `1/2` | `0` |
| Snapped task adequacy | false | true |
| Global repair valid | true | true |
| All view repairs commute | true | false |

For compact, each displayed `1/4` is distance `1/4` from the nearest cell
boundary `1/2`, and every displayed coordinate snaps to zero. All four
cross-task pairs therefore collide after snapping. For spread, every
displayed coordinate is a grid center and task-distinct states stay apart.

Compact's Voronoi margin is `1/2`: every ambient point is its selected site,
and all state differences are binary. In spread, take ambient index 3,
`m=(0,1,1)`. The selected site is index 2, `(0,1,0)`, while competing site
index 7 is `(1,1,1)`. Both squared distances are `1`, so the signed margin is
zero. No selected site has greater squared distance than a competing site:
each illegal cube vertex is one coordinate away from its selected legal
site, and distinct legal competitors are at least one coordinate away.

**Expected comparison:** incomparable. Compact is strictly better in A,
A+L, synchronization soundness, drag clearance, and Voronoi margin. Spread
is strictly better in task radius, grid margin, and adequate modality set.
The two candidates have equal semantic-level epistemic discrimination at
all four regimes, equal coverage, and equal action capabilities. This is a
finite-menu Pareto inversion; it does not exclude a third design that
improves both.

## 5. Reflection stabilizer obstruction

Let `M=C={-1,0,1}`, indexed 0, 1, 2. The view is `π(x)=x²`; its image is
`{0,1}`. The symmetry `x↦-x` induces the identity action on this view and
fixes source `x=0` and requested target `t=1`.

The enabled edit at source index 1 requests target 1. With no anchors, the
admissible legal lifts are indices 0 and 2, corresponding to `-1` and `1`.
The pair stabilizer has identity and reflection. Reflection exchanges both
lifts, so no lift is fixed by the full stabilizer. The exact obstruction is
therefore present despite a nonempty admissible lift set.

The supplied put chooses `0` for target 0 and `1` for target 1. Its PutGet
and PutPut laws hold. GetPut fails at source `-1`, because getting its
radius and putting that radius back yields `1`. This failure is reported
separately from the orbit-level impossibility of an equivariant selector.
The single view commutes with identity repair, so noncommutation is not
the cause of this probe's obstruction.

The raw observation and task are both `x²`; all modalities are task
adequate. Every epistemic partition is `{0,2}/{1}` because the two endpoints
have equal initial outputs and both refuse the only coupled command. Task
radius, grid margin, and Voronoi margin are `1/2`; drag clearance is infinite.
