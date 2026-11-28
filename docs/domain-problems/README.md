# Designing a graphical interface for a mathematical domain

Start with a mathematical task someone should be able to perform. “Compose two permutations by joining wires” determines a mathematical operation, a geometric operation and a test of correctness. “Display permutations” leaves all three undecided. This catalogue gives problems to instantiate for a particular theory T. The [worked examples](examples.md) show how one domain can have a settled design, a genuine research question and an unnecessary requirement. Use the [domain brief](brief.md) to write a problem that can be handed to a researcher.

A domain can be a theory with contexts, terms and judgments, or a family of mathematical objects with specified operations. Record its size parameter and the whole range of instances to be supported. Name the objects, legal changes, equivalences and symmetries that matter to the task. Specify what the user sees and controls, what the implementation knows, and which geometric operations are available. A renderer that can consult a hidden solver and a user working only from visible incidence have different powers.

Once a design is settled, turn it into a skill by naming a starting state, a user action and a success condition observable in the interface. For wire composition, give the user two boundary matchings to join. Accept an answer precisely when tracing every input wire reaches the output of the composite permutation. If the lesson is about joining wires, checking only the final permutation also accepts an answer built by a different method. Decide whether the action sequence is part of the skill before choosing the checker.

## Which problem fits the task?

| What the user should be able to do | Start with |
| --- | --- |
| Combine pieces of theory or import an existing calculus | [1. Decompose the domain](#1-decompose-the-domain), [2. Compute by geometry](#2-compute-by-geometry) |
| Derive a judgment or build a particular proof | [3. Reason and normalize](#3-reason-and-normalize), [4. Represent proof identity](#4-represent-proof-identity), [5. Complete partial constructions](#5-complete-partial-constructions) |
| Read a fact, select an object, or switch views | [6. Choose observations](#6-choose-observations), [7. Translate and synchronize](#7-translate-and-synchronize) |
| Change the mathematics by dragging | [8. Specify the gestures](#8-specify-the-gestures), [9. Lift continuous controls](#9-lift-continuous-controls) |
| Design a mechanism, optimize a quantity, or choose between designs | [10. Realize a behavior or objective](#10-realize-a-behavior-or-objective), [11. Compare feasible designs](#11-compare-feasible-designs) |

## 1. Decompose the domain

Given a fragment of T, a library of candidate component theories, permitted interfaces and intended judgments, find a diagram of components and interpretations into T. Require coverage of the designated constructors and judgments, soundness of assembly and conservativity on the distinctions each component promises to preserve. If economy matters, specify inclusion-minimality or a cost to minimize. A successful answer supplies the interpretations and proves these properties for all intended contexts. A failed gluing can be witnessed by two distinct component arrows becoming equal. Even finite monoid factors with an embedded interface have no general faithfulness test. [Q07](../research/addressed/Q07.md) · [Q08](../research/addressed/Q08.md)

## 2. Compute by geometry

Fix a class of diagrams with typed boundaries and an independent list of operations such as gluing, tracing wires or taking a quotient. For each constructor f of T ask for diagrams representing all its admissible inputs and a native operation F satisfying ⟦F(d)⟧ = f(⟦d⟧), uniformly under substitution. Specify which geometric equivalences preserve denotation and whether equality of denotation must imply geometric equivalence. For a universal construction, require its mapping property at the designated interface as well. Test identities, repeated inputs and a nontrivial composite. Wire composition passes a gluing test that composing two serialized permutation lists can fail. Merging relational endpoints can also create duplicate tuples that change a proposed quotient. [Q01](../research/addressed/Q01.md) · [Q09](../research/addressed/Q09.md)

## 3. Reason and normalize

Fix which equations count as deformation and which judgments require an explicit directed or reversible rule. Seek a finite local presentation that derives exactly the designated consequences in every context. If the interface promises a normal form, require an effective terminating strategy and prove that equal terms give equivalent outputs. Charge for intermediate diagrams and copying under binders. If the user compares histories, specify which parallel histories should coincide and check that separately. Native normalization is possible for the dependent-product fragment. Even terminating, confluent systems can have no general decision procedure for existence of a finite basis identifying all parallel directed histories. [Q02](../research/addressed/Q02.md) · [Q06](../research/addressed/Q06.md) · [Q14](../research/addressed/Q14.md)

## 4. Represent proof identity

For each judgment J fix an equivalence on its derivations before choosing a geometry. Seek an intrinsic correctness test on geometric proofs of J, a bijection between their geometric equivalence classes and the intended proof classes, and geometric operations realizing the specified identities, cuts and reductions. If a surface is meant to lift a proof net, specify its projection, which nets lift, when two lifts agree and how projection interacts with cut. Test two different proofs of the same judgment as well as two presentations of one proof. In the Hughes classical model, imposing all the specified ordinary cut equations leaves exactly one arrow per entailment. That quotient can serve a provability task but cannot teach the erased proof distinctions. [Q05](../research/addressed/Q05.md) · [Scope of Q04](../research/deferred/Q04.md)

## 5. Complete partial constructions

Specify a partial state p, what each commitment fixes, and the set C(p) of correct completions. Ask whether a proposed edit leaves C(p) nonempty, whether every correct result is reachable by the allowed construction moves, and what evidence can be shown when completion fails. For an explanation based on choices, require a subset of the current commitments that already has no completion with the same background diagram. State whether the bound is on the number of commitments, their spatial extent or the time to find them. Correctness of a finished proof answers a different query. The compact linear model that would optimize every additive link cost over all completions has a superpolynomial size obstruction even for tensor-only proof forests. [Q21](../research/addressed/Q21.md)

## 6. Choose observations

Fix the state set X, the tasks to be read from a display and the language available to its reader. Seek views vᵢ such that each required task has an allowed expression on the visible data. If the task needs the whole state, require the joint map x ↦ (vᵢ(x)) to distinguish the intended state classes. Test a pair identified by a candidate view and a property that requires an unavailable operation even when the view is injective. Ordered-word views have a minimal-menu theorem under specific query and alignment assumptions. Permutation power-cycle views supply an infinite family with no finite first-order basis. [Q11](../research/addressed/Q11.md) · [Q10](../research/addressed/Q10.md)

## 7. Translate and synchronize

For a read-only translation from v to w, specify the translator class and require h(v(x)) = w(x) for all x. For an editable view specify which commands are legal at x, which new states realize each command, and what happens to hidden data. Write the laws actually needed, such as undo returning to x, path independence or a bound on how many other labels change. Resolve whether the updater receives x or only v(x). A finite explicit reversible update has a section-partition criterion. A uniquely determined one-bit word view can already defeat regular translator synthesis. For a total synchronized regular compatibility relation on words, Q16 decides whether a regular display choice has a uniform one-site Hamming bound and supplies the policy and a bound when feasible. The bound counts changed labels anywhere on the path. For example, copying the first input bit to the last display site and filling the other sites with zeros has bound one at every nonempty length, even though the changed site can be arbitrarily far from the edit. [Q13](../research/addressed/Q13.md) · [Q22](../research/addressed/Q22.md) · [Q16](../research/addressed/Q16.md)

## 8. Specify the gestures

Fix a transition system on mathematical states and the elementary gestures inherent in the proposed geometry. Ask which states and gestures correspond in both directions. For partial displays require every offered gesture at the current state to identify its legal update, and every promised edit to be available in at least one display. For continuous implementations specify admissible intermediate states, fixed exterior data and the equivalence on paths. To promise navigation, ask whether one correct state can reach another within the chosen move rules. Exact gestures for swaps on permutations depend on the swap graph. Bounded edits among complete multiplicative proof nets can have PSPACE-complete reachability. [Q17](../research/addressed/Q17.md) · [Q19](../research/addressed/Q19.md) · [Q12](../research/addressed/Q12.md) · [Q15](../research/addressed/Q15.md)

## 9. Lift continuous controls

Specify a space E of realizations, visible controls B, and the map p from E to B. A display reconstructed from the current controls alone needs a continuous section on its operating region. Tracking a drag from a supplied starting realization asks instead for a lift of each allowed path with that initial value. A closed drag may return a different hidden realization. Decide whether this is allowed, what may happen at collisions, and whether the implementation may switch among local choices. For a mode budget k, ask for a cover by at most k open regions and a continuous section on each. Independent local modes alone do not specify how to hand off a running drag. Swapping two indistinguishable points around one another tests the difference even without collisions. [Worked control](examples.md#naming-moving-points)

## 10. Realize a behavior or objective

Specify components, permitted connections, boundary observations and equality of behaviors. Given a target, synthesize a diagram matching it on the whole prescribed input or time range, or prove an obstruction. For optimization, state the feasible states, the allowed geometric cost and the condition it must preserve, such as the set of minimizers for every cost in a specified family. Matching trajectories additionally requires a dynamics and time convention. In a mechanical network, a static test misses the effect of an internal mass. Q18 asks for a single planar network realizing an entire terminal response. [Q18](../research/open/Q18-request-01.md) · [Q21](../research/addressed/Q21.md)

## 11. Compare feasible designs

Give a universe of carriers or a component library, the features that count as coverage, and the resources that matter. Find a design meeting the budget, characterize the feasible combinations, or prove that a specific resource must grow. A finite menu permits comparison by deletion. Synthesis across all diagrams in a library needs an existence argument or a negative test as well. Keep expenses distinct when their tradeoff affects the choice, for example the number of views, gestures per edit and maximum changed display size. To justify relaxing a requirement, exhibit a failing benchmark and a construction under the relaxation. Partial convex views of a star recover gestures that no single faithful convex view can supply. A planar crossover, when available, compiles every wiring over the same relational library. [Q19](../research/addressed/Q19.md) · [Q20](../research/open/Q20-request-01.md)

## Where an instantiated problem goes

A domain brief can end with an existing theorem, a direct construction, a counterexample or an unresolved obligation. Record which outcome changes the interface and the hypotheses it uses. The [research frontier](../research/README.md#current-frontier) holds independently assignable mathematical requests. The [coverage review](../research/coverage.md) records which general design decisions remain open. The [original 26 problems](../InitialDump/FirstConvo.md#L831) provide the historical catalogue.
