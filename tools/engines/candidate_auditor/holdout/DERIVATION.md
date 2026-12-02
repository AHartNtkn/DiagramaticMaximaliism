# Blind post-freeze holdout derivation

## Provenance and scope

The generator initially read only `SCHEMA.md`, `HOLDOUT_PROTOCOL.md`, and `FREEZE.json`. It did not inspect implementations, proofs, public fixtures, public reports, or the holdout runner. It did not import or execute either auditor. All expectations below follow from elementary arithmetic on the declared Cartesian product. No evaluator was reimplemented or used to select expectations.

All declaration IDs use fresh OS entropy. Independent entropy also chose alpha=45/17, beta=89/19, gamma=149/23, eta=6/37, epsilon=2/19; delta=gamma/2-eta=5237/1702. These reduced rational values satisfy alpha>2, beta>4, gamma>6, 0<eta<1/5 and 0<epsilon<1/2.

This is procedural blindness on a filesystem also accessible to the parent, not OS isolation, external evaluation, or an independently timestamped ceremony. The parent must run the frozen first attempt before reading these files. The commitment hashes raw candidate and expectation bytes and the frozen manifest.

## States, decoding, enforcement, and dynamics

Let a state be (s,l,z). The ambient set is {0,alpha} x {0,beta} x {0,delta,gamma}. A state is legal iff z is 0 or gamma. There are 12 ambient states and 8 legal states. Lexicographic ambient indexing gives:

| Index | s | l | z | Legal |
|---|---|---|---|---|
|0|0|0|0|yes|
|1|0|0|delta|no|
|2|0|0|gamma|yes|
|3|0|beta|0|yes|
|4|0|beta|delta|no|
|5|0|beta|gamma|yes|
|6|alpha|0|0|yes|
|7|alpha|0|delta|no|
|8|alpha|0|gamma|yes|
|9|alpha|beta|0|yes|
|10|alpha|beta|delta|no|
|11|alpha|beta|gamma|yes|

Semantic labels are [s] and tasks are [s/alpha]. Both labels have four legal realizations. Decoding is sound, with no missing labels, unknown labels, or wrong task answers. Exact coverage is false because it requires one legal state per label. This disclosed layout multiplicity is preserved.

Global repair fixes s,l and sends delta to 0. Its ambient target array is [0, 0, 2, 3, 3, 5, 6, 6, 8, 9, 9, 11]. It is a total legal retraction. The law 0<=s is A. The law z in {0,gamma} is E: it fails exactly at indices [1, 4, 7, 10], no local map is supplied, and global repair enforces it. All runtime expressions are lookup-free. Both candidates agree on these facts.

The single ordinary command sends l to beta-l. It is a legal involution preserving the semantic label and base (s,z). Reachability sets and Boolean invariant atoms are {0,3}, {2,5}, {6,9}, {8,11}. Raw observation is the injective legal bit vector (s/alpha,l/beta,z/gamma). Thus E0,E1,E2,E3 all have singleton classes; observable invariant atoms equal the four gesture pairs. Every legal start has a one-command base return to its paired state, with changed raw output. No command is noninjective and no illegal ordinary move occurs.

## Defect 1: accidental cue with an unwarranted semantic implication

The defective cue is l=beta; its claimed meaning is s=alpha. It is true exactly at indices 3,5,9,11. The implication fails at 3 and 5. Meaning is a function of the semantic label, so there are no meaning-factorization failures. Raw observation exposes the complete state, so the cue remains observable and cue access is sound.

The positive cue cannot certify either task: both tasks admit l=beta. The empty predicate set also admits both tasks. Therefore the cue is Incidental at every true start and both minimal-certificate arrays have empty certificate lists.

The one-command refutations are 3->0, 5->2, 9->6, 11->8. Each preserves the entire semantic label. These words are shortest: a true start cannot be its own false endpoint, and one command suffices. No true start remains unrefuted. Every successful edge flips the cue, yielding eight edge-cut records.

The repaired cue is s=alpha, with unchanged meaning. It is true at 6,8,9,11, warranted, observable, invariant, and Discriminative. The singleton cue is the unique minimal certificate at those states; no positive-cue certificate exists at the other four. Their two-state reachability sets preserve s, so all four true starts are unrefuted after exhaustive search and the edge cut is empty.

## Defect 2: separately valid view retractions that do not commute

The first view projects to [z]; the second projects to [s,z]. The defective first-view repair maps delta to gamma, fixing 0 and gamma. It is a retraction onto its legal projection values. The second view maps delta to 0, agrees with global repair, and is also a retraction.

At precisely ambient indices 1,4,7,10, first projecting global repair yields [0], while first projecting then repairing yields [gamma]. The least-index witness is 1. The second view commutes at every ambient state. Therefore synchronization is unsound even though both view repairs separately satisfy range and identity obligations.

The repaired first view maps delta to 0. Both view diagrams now commute. No coupled edits or symmetry generators are declared, so lens, lift, and nontrivial symmetry obligations are vacuous. The global retraction and ordinary legal moves remain valid. Synchronization is sound.

## Defect 3: positive geometric margins with task-destroying quantization

The defective geometry is (epsilon*s/alpha,l/beta,z/gamma), with unit grid. The last two coordinates are legal bits. The first is 0 or epsilon, where 0<epsilon<1/2. Exact task separation and state separation are epsilon=2/19, with minimizing pair [0,6]; differing on either other displayed coordinate incurs distance at least 1. Exact task radius is epsilon/2=1/19.

Both task-coordinate levels snap to 0. The complete list of task-distinct pairs with equal snapped output is [0,6], [2,8], [3,9], [5,11]. Grid adequacy is false. Nevertheless the grid margin is positive, 1/2-epsilon=15/38. Raw observation and the named numeric modality [s] remain task adequate.

Repaired geometry is (s/alpha,l/beta,z/gamma). The eight legal vectors form the unit cube. Every distinct pair has L-infinity distance 1; every cross-task pair likewise has distance 1. Task radius is 1/2. Snapping fixes every legal vector, so the grid modality is adequate with no collision. Grid margin is 1/2. Displayed dimension remains 3, and both candidates satisfy viewport [-1,2].

## Finite clearance and exact selected-repair margin

An illegal state has z=delta. Its minimum L-infinity distance to a legal state is min(delta,gamma-delta)=delta since delta<gamma/2. Matching the other two coordinates realizes this minimum. Canonical tie-breaking chooses pair [0,1]. Both candidates therefore have finite drag clearance 5237/1702.

For the signed squared-Euclidean bisector expression, changing only s between legal levels gives alpha/2; changing only l gives beta/2. Changing only z gives gamma/2 at legal ambient states and gamma/2-delta=eta at illegal ambient states. If a competing legal state differs on multiple axes, the expression is a positive weighted mean of these one-axis margins, with weights equal to coordinate differences. Since eta<alpha/2,beta/2,gamma/2, the minimum is exactly eta=6/37, obtained by changing selected z=0 to gamma at an illegal start. This also proves global repair chooses a unique nearest legal state at each ambient state.

The schema orders minimizing witnesses by canonical JSON text. The four Voronoi witnesses have competitors 2,5,8,11; competitor 11 sorts first, giving state 10, selected 9, competitor 11. For defective grid margin, eligible states are 6,8,9,11 and coordinate 0, snap 0; state 11 sorts first. For repaired state and task separations, [0,11] is first among tied pairs. For repaired grid margin, coordinate 0, snap 0, state 0 is first. The expectations test these deterministic multi-digit-index ties explicitly.

## Independence and comparison

The product uses s for the task, l for the freely toggled layout, and z for repair/projection. The accidental-cue mechanism depends on l; view noncommutation depends on z; quantization collapse depends on the displayed scale of s. The proposed cue meaning references s, but the corrections modify three disjoint fields: cue predicate, one view-repair expression, geometry vector. Applying any one correction leaves the other two defects and their stated witnesses unchanged. Legal states, ordinary dynamics, raw observation, global repair and numeric modality are identical in both candidates.

Comparison prerequisites hold: identical contract, universe, declaration-ID sets, grid and viewport; legal sets are nonempty and decoding is sound. Exact coverage is not required for comparison availability.

The repaired candidate strictly improves six coordinates: synchronization soundness; adequate modalities by adding grid; removal of unwarranted semantic/cue labels; removal of incidental semantic/cue labels; task radius; grid margin. Every other comparison coordinate is equal: law supports, table freedom, exact coverage, cue access, viewport, capabilities, dimension, all four uniform semantic epistemic distinctions, drag clearance and Voronoi margin. Therefore the comparison verdict is right_dominates, with no left advantages or incomparable coordinates.

Retained design limits: four legal layouts per label prevent exact coverage; no coupled edits or nontrivial symmetry action are declared; all epistemic regimes coincide because raw observation is injective; the single positive cue certifies only the high task answer. The finite family establishes no continuous-domain claim. These limits are disclosed and do not repair away any planted defect by changing the task domain.

## Expectation coverage

There are 111 uniquely named checks for states, fibers, law classes, repair targets, dynamics, invariant atoms, base returns, cue truth/warrant/access/classification/refutations/certificates, view obligations, exact quantization collisions, rational margins and witnesses, and comparison. They were derived from the equations above without reading any auditor output.

Defective candidate ID: f48bc943954645a00feaa091. Repaired candidate ID: 62d7b345e18fc159953892b6.
