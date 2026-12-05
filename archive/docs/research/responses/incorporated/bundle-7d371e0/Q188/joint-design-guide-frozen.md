# Frozen guide: derive actions and certify their composition

Read the separately frozen applicability conditions first. The native source
provides a finite exact state family X in a product of finite coordinate sets,
its native equality, and an exact predicate R(x,y) authorizing one committed
replacement. It does not provide a move graph, candidate UI actions, or a
particular future reader target. If authorization depends on history, include
the necessary history state explicitly before applying this guide.

## A constructive rule with a joint-coverage guarantee

For distinct x,y define the target-aligned interval

I(x,y) = {z in X : for every i, z_i is either x_i or y_i}.

An authorized change x -> y is an irreducible change for this rule when there
is no z distinct from x and y in I(x,y) for which both R(x,z) and R(z,y) hold.
Enumerate native states and test these conditions; do not start from an
imported move graph. Native reasoning can replace enumeration when its
equivalence is proved.

The permitted controls implement these irreducible changes. If x -> y factors
through such z, recursively factor both legs. Both have strictly fewer changed
coordinates, so the process terminates. Every primitive R-step is therefore a
finite word of generated actions, and each generated action is R-authorized.
Their reachable relation equals R*. This does not claim a smallest generator.

Plain coordinate-support minimality is insufficient for multivalued facts:
it can prefer a change to the wrong value and remove every useful bridge.
The endpoint values in I(x,y) are essential. For Boolean coordinates, the rule
specializes to the corresponding target-aligned fact changes.

## Translate the generated changes into an operable figure

1. For every generated change record the exact old/new native values, changed
   coordinates, native dependencies requiring simultaneous commitment, and
   its authorization witness. Group instances only after proving a common
   native formula; preserve guards for that formula.
2. Use native incidence, order, or algebraic relations to draw the current
   state and highlight which coordinates one action couples. Derive a native
   decoder for each visible choice. A generic renderer and a physical pointer
   are allowed resources; subject-specific bindings and gesture meanings must
   be derived and charged.
3. Distinguish three levels: pointer preview (no native commitment), one
   authorized simultaneous change (one commitment), and a visual macro over
   multiple native changes (all commitments and intermediate states retained).
   Geometry must not silently upgrade one level into another.
4. Make the current native state a single committed value for all controls.
   Regenerate guards after every commitment. Store each route record with its
   actual source and target; the target of one record must equal the source of
   the next. Refuse stale previews based on an earlier committed state.
5. Let the reader choose a target after the figure is built. They may choose
   actions manually or request a route; any route mechanism must use the same
   exposed controls and export every state and authorization check, not jump
   directly to a separately solved final drawing.
6. Compare a finer intervention policy (such as one-coordinate changes), the
   generated joint controls, and coarse complete replacement. Compute their
   promised coverage before selecting a policy. If the desired policy lacks
   coverage, add a warranted coupling, retain an explicit multi-step witness,
   or give a native obstruction and an attainable alternative.

## Fresh-brief and verification requirements

Keep the actual reader target unknown until the action design and implementation
are frozen. Test another permitted starting state and a changed native
permission, purpose or instance. Classify failed attempts precisely as native
obstructions, device limitations, or chosen exclusions. Withheld variants must
not be treated as a menu of desired gestures.

Prove the promised coverage and independently verify actual generated actions,
shared intermediate states, commitment semantics and route exports. Compare
direct native editing, solver then redrawing, composition of separately designed
single-goal controls, and equally expressive action-grammar search. Give each
the same native laws, permission and physical resources; charge every supplied
action schema, coordinate meaning, renderer and selection policy equally.

This is constructive finite guidance, not a universal diagram-language theorem
or an empirical human-usability claim. A native relation R may itself be too
restrictive for the requested capability. The generated controls preserve that
obstruction; they do not invent permission to overcome it.
