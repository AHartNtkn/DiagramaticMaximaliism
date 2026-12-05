# Q187-02 — Frozen discovery and drawing procedure

This guide is fixed before the independent native brief is selected. It supplies general finite constructions, not a list of subject-specific concepts, named invariants, or worked examples. An applying designer may recognize a known explanation, but must record that contribution and prove it from the native facts. Do not describe recognition or a compressed verbal explanation as a mechanical discovery step unless the program actually constructs it.

## 1. Native scope and capability

The automatic theorem applies to a finite nonempty set S, finitely many total native operations T_a:S→S, and finitely many finite-valued observations o_j:S→O_j. The native capability is to predict the observations after any finite sequence of those operations, from any admitted initial state. The observations and permitted operations come from the requested capability. They may not be chosen after discovering a convenient simplification.

The source may specify a finite model from which the tables can be enumerated, rather than supplying tables. Enumerating its configurations is transcription work. Introducing an invariant, new action, coordinate, factor or observation is mathematical work and must be recorded separately. All predictions must refer back to source states and native operations.

The exact program input has only states, actions and observations. State names are distinct strings. For each named action, its list gives the destination state in source-state order. For each observation, its list gives its exact finite value in that order. State and observation descriptions are kept separately for a reader. No grouping, auxiliary coordinate, candidate concept, geometric hint or preferred figure is an input field.

Partial commands can be included after the native use has specified what failure means. If the task treats an undefined action as a failed experiment, add an absorbing state with a distinct failure observation and send every undefined action to it. This is a stated change of presentation of that native use, not a guess that rejection leaves the state unchanged. A different failure policy requires its actual native transition law.

The finite theorem is not a universal account of mathematical invention. It guarantees the least predictive distinction and enumerates every exact two-coordinate product of the resulting action system. It may find that every source state is predictively distinct and that no nontrivial product exists. That is a finished negative result for these constructions, not a proof that no useful idea or picture exists.

## 2. Resources and recording

General mathematical resources: finite sets and functions, equality, tuples, substitution, composition, partitions, union-find or direct equivalence closure, and exhaustive finite enumeration. No subject-specific theorem or diagram macro is supplied.

Drawing resources: labelled marks, separate rows and columns, intersections, arrows, exact tables, and explicit crossings without junctions. Reading resources: find a labelled mark, compare identifiers, trace a labelled transition, and update finite coordinates. If a compressed algebraic rule replaces a transition table, derive that rule and charge its discovery and reading work.

The independent trial has at most 32 native states and four actions. Its standard reader page is A4 landscape, 297 by 210 mm, with at least 4 mm between distinct semantic ports and text at least 10 points. Up to four pages are allowed; exact dictionaries may occupy an additional two pages. These are physical allowances, not measured human perceptual thresholds. If a useful arrangement does not fit, report and construct the permitted paginated alternative. Do not silently shrink text or change the native question.

Keep a chronological ledger: literal evaluations, proposed identifications, witness experiments that refute them, new definitions, all factor alternatives, graphical decisions, and verification. Preserve unsuccessful rivals. Count source enumeration, generated tests, equivalence closure, certificate checks, stored fields, labels, marks and reader operations. Report human or agent mathematical recognition as a contribution rather than assigning it a fictitious operation count.

## 3. Propose a new distinction by trying to break an old one

First group states by their current observation tuple. This is a provisional explanation: states currently indistinguishable are treated as the same predictive unit. Start the retained experiment list with the empty action word, whose result is the current observation.

For each currently equal pair, ask whether one allowed native action can send the pair to different current groups. This is a concrete experiment search, not an instruction to guess an invariant. If T_a(s) and T_a(t) differ on a retained experiment e, then the action word a followed by e distinguishes s and t. Evaluate that new experiment on every state and split the groups by its result. Retain the actual pair, action, continuation, outcome values and resulting split.

A complete implementation may refine all signatures at once: the new signature of s is its old group together with the old groups of all T_a(s). Store for every newly separated pair the action and earlier experiment justifying the split. Either version must stop only when all actions respect the groups. Each strict refinement increases the number of groups, so at most |S|−1 strict refinements are possible.

At termination define the proposed concept precisely: two states denote the same predictive unit when every finite permitted experiment gives the same requested observation tuple. The computed groups are exactly these classes. Proof: a retained experiment separates any two distinct final groups; stability proves by induction on word length that states in one final group agree after every word.

This is also a minimality certificate. Any deterministic exact summary that supports all native actions and requested observations must assign different summary values to states separated by a retained experiment. The computed groups therefore need no more values than any such summary. This is a statement about predictive information, not minimum ink or a uniquely correct physical ontology.

The construction provides a useful response to an existing portrayal. Translate its claimed equivalence into pairs of native states. If it merges states separated by the new experiment list, print the shortest convenient recorded counterexample word and the two native outcomes. If it distinguishes more states than necessary, it can remain sound; its extra distinctions are a cost, not a false prediction.

## 4. Propose new coordinates by testing substitution compatibility

Let Q be the computed predictive classes and let every action act on Q by its induced map. A coordinate is proposed by an equivalence relation R on Q for which

    x R y implies T_a(x) R T_a(y), for every action a.

This equation says that replacing a state by another with the same proposed coordinate cannot change that coordinate after an action. It is the falsifiable condition needed for a reader to update a coordinate without consulting the other coordinate.

Generate these proposals rather than asking for their names. Start with equality. To generate a proposal from an existing equivalence relation, merge a chosen pair, take equivalence closure, and also merge the action images of every merged pair. Repeat until no new merge is forced. Put each previously unseen result on a work list. Apply this operation to every pair for every result. There are finitely many equivalence relations; the work list terminates and lists every action-compatible one. Completeness follows by constructing any desired compatible relation from its own pairs; closure cannot force a pair outside it.

Do NOT require an individual coordinate to determine the observation. Observations may depend on both coordinates. Requiring each coordinate relation to preserve the observations would eliminate the coordinate decompositions precisely because Q is already the least predictive quotient.

For every unordered pair R,C of proper generated relations, test whether every R-class meets every C-class in exactly one q. If so, q↦([q]_R,[q]_C) is a bijection between Q and the Cartesian product of the two class sets. Compute its inverse. Compute each induced action on both coordinate sets and verify the equation

    coordinates(T_a(q)) = (row_action_a(row(q)), column_action_a(column(q))).

These coordinates are new mathematical quantities. They are derived as sets of predictive classes, with explicit preimages among the native states. They are not assumed to identify physical subsystems. Retain every valid pair, modulo interchanging the two axes. Different partitions of Q remain different proposals even when their class counts coincide.

If a proposed coordinate rule fails, retain a pair with the same proposed coordinate but different image coordinates. That pair is an explicit reason to abandon an independent-coordinate reading. Splitting its coordinate classes, displaying the dependence jointly, or returning to the predictive-state diagram are distinct repairs; select the one justified by the native law and available size.

## 5. Derive visible meaning from the computed laws

If a two-coordinate proposal is retained, draw one row for each R-class and one column for each C-class. The intersection denotes their unique predictive class; its dictionary gives the native states that denote that class. Equal row position means equality of the derived R-coordinate, and equal column position means equality of the derived C-coordinate. Their meaning comes from the computed partitions, not from resemblance to a physical arrangement.

Place the induced row and column updates beside the corresponding axes. A reader executes a native action by updating those two coordinates, then reads the requested observation at their intersection. If one action fixes one axis, its stationary axis is a proved absence of change. If axis actions form a cycle or an ordered path, that geometry may be used only after the respective cycle/path equation is verified. The product equation above proves the reading for arbitrary action words by induction.

If no nontrivial product is retained, give each predictive class a distinct labelled port. Draw each native action from its source port to its computed destination port and attach the exact observation glyph. Explicit bridge crossings mean no equality. A reader follows the requested word and reads its final observation. This makes the computed distinctions and their continuation law available, although it may give no advantage over an authored transition diagram.

Include the source-to-class or source-to-coordinate dictionary. If it is large, derive and prove a compact native characterization from the discovered groups. That characterization is an additional mathematical contribution. Record what group memberships suggested it, which alternative characterization failed, and a counterexample test for the proposed formula. A compact name alone is not a proof.

Choose between tied figures using the declared physical and reading costs, or deliver the ties. The general procedure does not infer a unique best drawing from mathematics alone. It must not hide an unresolved explanatory choice behind an arbitrary axis name.

## 6. Changed input, changed use, and nonidentification

Test at least one plausible rival: present observations alone, an easy numerical summary, a proposed coordinate, or an existing depiction. Choose a native word or change of one native law that makes the rival predict something different. Use the generated experiment or compatibility failure to determine which marks, transitions, coordinate memberships or absences must change.

If two proposals agree on every permitted native experiment, the evidence does not select between them as predictive explanations. Their induced diagrams still license the same original readings. A meaningful new query must be a native observable or operation with specified semantics; do not invent an intervention on an unnamed hidden coordinate and pretend it was native evidence.

For a new native observation, restart refinement with that observation added. For a new action, restart with its supplied table. Either this yields a distinguishing experiment and a changed drawing, or the previous equivalence remains adequate. Explain which conclusion follows. If the proposed extra question has no native definition, the missing premise is that definition, not a drawing preference.

## 7. Reader trial and comparisons

Supply the native brief, figure and complete legend before selected answers. Give a concrete native prediction, witness word or comparison for a reader to obtain. Keep the answer and native check separate until the reading is recorded. A formal reader may establish the declared algorithm, but no human usability result follows from a software-agent trial.

Compare on the same native inputs and permitted uses: the direct transition table or original model, ordinary symbolic reasoning, the strongest applicable authored state/coordinate depiction, and a method already given the intermediate concept and visual dictionary. Charge discovery, native-to-concept translation, depiction production, dictionary storage and reader steps separately. A supplied-concept route saves discovery work; it is not a failed baseline. An authored mathematical method may recover exactly the same concept. No historical novelty or universal speed advantage is claimed.

Deliver the first independently selected case even if no compression or factor exists. Record every mathematical and graphical idea the applying designer actually supplied beyond these steps, the evidence that prompted it, its native verification, and whether the guide settled it or only helped the designer formulate it.
