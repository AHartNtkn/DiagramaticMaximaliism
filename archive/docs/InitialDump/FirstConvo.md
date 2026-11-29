"""
So I've been thinking about what the best format for matching the dragging interfaces. The declarative dragging interfaces of the incremental mastery game that I'm making and I've come to the conclusion that I think the best solution is not to attempt to recapitulate standard representations of mathematics, at least not for the most part and instead focus on a kind of diagrammatic maximalism so as a starting point for this, there should be you know every single, I guess course of sort that the game covers should be centralized around a finite number of domains and these domains should be assigned some sort of universal diagrammatic calculus or perhaps multiple calculi for different aspects of the domain and these should be complete. So they're basically I think two related approaches to this one is a proofed net/ proof without syntax approach, which I think requires a bit of investigation to some extent to establish what exactly the relations are. There is some research on a proof nets connecting them to surface diagrams. Specifically, certain kind of lower dimensional projections of some sort and I suspect that there is a similar relationship between certain other kinds of surface diagrams and the proof without syntax program. Although that needs to be formally established and when I say string diagrams, I suppose that could include things like surface diagrams and it could include things like existential graphs or variance thereof. But the string diagrams themselves represent a kind of equational or inequational theory while the proof nets or proof without syntax represent well proofs. Of course, what really makes them special and well suited for this domain is the fact that they are fundamentally diagrammatic in nature will completely capturing the reasoning within the domain and so if you wanted to develop a course, the first step would be to identify all of the domains which ones should get their own calculi and then give a well-defined open problem to identify what a complete calculus might look like now for some for lots of domains. Actually, this has already been worked out, but for some we may need to or want to work them out for ourselves that particularly when it comes to analogs approved nets or proofs about syntax. Since those are not super well explored, of course that's not sufficient for diagrammatic maximalism one of the cool things in the declarative dragging demos is the fact you could have multiple simultaneous representations of the same figure. So the most elaborate example they have is a representation of a permutation of four objects which shows a kind of braiding diagram that composes to the permutation it shows a cyclic or a representation of the cycles of the permutation. It represents the the position of the permutation on a permuto hedron and there are actually a couple of other ones that I'm not even remembering. I think the one of the representations might be the old ordinary finite function representation, but I'm not sure. But the important thing is that all of these are simultaneously shown in the same interface and only manipulate one. It affects the others in an appropriate way, right? And so this could be seen as redundant. But of course it's positive redundancy since it's bolstering intuition and so given the domain, I think it's important to enumerate the diagrammatic possibilities for everything and possibly even come up with her own diagrams for certain specific subjects. And I think the ideal way is to take any given thing within the domain and then there should be a set of uniform conjectures that we should be able to ask about it. Whose answers would imply a design for some kind of diagrammatic representation and then ultimately the content for the course as a whole should be made up of skills for are manipulating and interfacing with all these different diagrams and a highly visual way. For the thing diagrams, I'm talking about actual manipulable geometric figures, interactive physics systems, or other topological or geometric representations of specific objects. Some skills may interact simultaneously with several diagrammatic languages that are complete for their respective domains, and doing the translations, interfacing, and reasoning across these languages are themselves skills. 

=======

So the above is a note for the production of a game, a learning game that I'm currently working on. The full details aren't super important. But to give some additional context, the learning part is based on mastery learning. So you have like a DAG of different skills. And each one of these skills is associated with a declarative dragging interface. So when I say declarative dragging, I'm talking specifically about the library as well as the methodology underlying the library for the design of simple, intuitive, physically realizable interfaces. Okay, what is this conversation for? This conversation is for pinning down more solidly exactly what these diagrammatic languages should be. In particular, I'd like to be able to articulate an actual high-level procedure that says you pick some particular topic, you know, let's say, you know classical mechanics for example. And then you would figure out starting from there what diagrammatic languages are needed. And importantly, I intrinsically expect this to be a research problem for most domains. What I need to be articulated is what the precise problem actually is. And on the same note, some sort of description for what it means for particular things or objects within a domain to have a diagrammatic representation associated with it. And what the actual task of identifying these is
"""

I think the research programme should distinguish three kinds of diagrammatic languages, rather than treating diagrammatic representation as a single problem.

1. **Diagrammatic calculi:** diagrams in which mathematical expressions, constructions, equations and inequalities can be formulated and manipulated.
2. **Diagrammatic proof systems:** diagrams that denote proofs themselves, rather than merely the statements being proved.
3. **Diagrammatic presentations:** manipulable geometric, topological, combinatorial or dynamical presentations of mathematical entities, properties and relationships.

The first two are concerned with the completeness of mathematical reasoning. The third is concerned with the diversity of ways in which mathematical structures can be understood and manipulated.

There is also a fourth, cross-cutting problem: the construction of coherent translations and simultaneous interactive presentations across these languages.

The objective is not simply to visualize existing mathematics. It is to develop a **diagrammatic infrastructure for doing mathematics**, from which the individual skills and interfaces of the course can be derived.

## **1. Decomposing a subject into diagrammatic domains**

A course topic is not itself necessarily a single mathematical theory. Classical mechanics, for example, draws on theories of geometry, differentiation, dynamical systems, variational calculus and symplectic geometry.

I would define a **diagrammatic domain** by the following data:

| Data          | Purpose                                          |
| ------------- | ------------------------------------------------ |
| Entities      | The mathematical entities being reasoned about   |
| Constructions | Operations for constructing new entities         |
| Judgments     | The assertions one can make about them           |
| Inference     | The valid reasoning between judgments            |
| Semantics     | What the entities and judgments denote           |
| Equivalence   | Which distinctions are mathematically immaterial |

The domain should be identified independently of how it is subsequently drawn.

### **The domain decomposition problem**

Given a subject \\(S\\), identify a finite family of theories

\\[ T_1,\ldots,T_n \\]

and interpretations between them such that the intended mathematical content of \\(S\\) can be expressed and established using these theories.

The decomposition should satisfy:

- **Coverage:** Every intended construction and judgment in the subject is expressible.
- **Deductive adequacy:** Every intended theorem is derivable.
- **Modularity:** Theories can be studied independently of unrelated parts of the subject.
- **Reusability:** Theories are suitable for incorporation into other courses.
- **Interoperability:** Constructions and results can be transported between theories wherever mathematically justified.

The intended scope must be specified. Completeness for a particular formal theory is a meaningful requirement; completeness for everything that might be considered part of classical mechanics is not, without further qualification.

This gives you something more general than a curriculum decomposition. You are identifying the mathematical languages in which the curriculum will be developed.

## **2. The complete diagrammatic calculus problem**

For each identified theory \\(T\\), pose the following research problem.

> Construct an intrinsically diagrammatic, compositional language capable of expressing every construction and judgment of \\(T\\), together with geometrically realizable transformations that are sound and complete for reasoning in \\(T\\).

More formally, seek:

- A class of well-formed diagrams \\(\mathcal D\\).
- A denotation map \\(\llbracket-\rrbracket:\mathcal D\to T\\).
- Geometric operations corresponding to mathematical constructions.
- A collection of diagrammatic rewrite rules generating a relation \\(\leadsto^\*\\).

For an equational theory, the primary requirements are:

**Expressive completeness**

\\[ \forall t\in\operatorname{Term}(T),\ \exists D\in\mathcal D:\quad T\vdash \llbracket D\rrbracket=t. \\]

**Soundness and deductive completeness**

\\[ D\leftrightarrow^\* E \quad\Longleftrightarrow\quad T\vdash\llbracket D\rrbracket =\llbracket E\rrbracket. \\]

For an inequational theory, the corresponding requirement is directed:

\\[ D\leadsto^\* E \quad\Longleftrightarrow\quad T\vdash\llbracket D\rrbracket \leq\llbracket E\rrbracket. \\]

However, these conditions alone are insufficient for your purposes. A conventional term language drawn as syntax trees could satisfy them.

I would impose additional design requirements:

| Requirement                | Intended consequence                                                                                    |
| -------------------------- | ------------------------------------------------------------------------------------------------------- |
| Geometric compositionality | Mathematical composition corresponds to geometric composition.                                          |
| Intrinsic well-formedness  | Validity depends on geometric or combinatorial relationships rather than arbitrary textual conventions. |
| Local reasoning            | Elementary deductions can be performed by spatially localized transformations where possible.           |
| Geometric coherence        | Irrelevant geometric distinctions do not introduce mathematical distinctions.                           |
| Direct manipulability      | Users can initiate transformations by manipulating the relevant geometric elements.                     |
| Economical presentation    | Diagram size reflects meaningful mathematical complexity rather than encoding overhead.                 |

These latter requirements are research objectives rather than universally achievable axioms.

In particular, I would investigate whether the calculus admits a **topological presentation**: some designated class of mathematical equations is accounted for by continuous deformation, with the remaining equations accounted for by local transformations that can change the diagram's combinatorial structure.

This is substantially stronger than asking for graphical notation.

## **3. The proof geometry problem**

For every domain, there is a separate question concerning the geometry of its proofs.

> Construct a class of geometric or combinatorial structures that directly denote proofs in \\(T\\), equipped with intrinsic correctness criteria, geometric composition, and a mathematically justified notion of proof equivalence.

Let \\(\mathcal P_T(J)\\) denote the formal derivations of a judgment \\(J\\), and let \\(\sim_T\\) denote the chosen equivalence relation on derivations.

The strongest desirable result would be a correspondence

\\[ \mathcal P_T(J)/{\sim_T} \\;\cong\\; \mathcal G_T(J)/{\simeq} \\]

where \\(\mathcal G_T(J)\\) is a class of geometric proofs of \\(J\\), and \\(\simeq\\) is an intrinsically geometric equivalence.

The research questions are then:

- **Correctness:** Which geometric structures denote valid proofs?
- **Completeness:** Does every proof admit a geometric presentation?
- **Canonicity:** Does geometric equivalence capture exactly the intended proof equivalence?
- **Composition:** Can proofs be composed by geometric operations?
- **Normalization:** Can cut elimination or other proof reductions be realized geometrically?
- **Construction:** Can a user progressively construct a valid proof through meaningful partial proof states?

The last requirement is particularly important for the game. A correctness criterion for completed proofs does not necessarily provide a satisfactory interface for constructing them.

### **The relationship between proof geometries and diagrammatic calculi**

Proposed relationships to establish for a domain's proof geometry.

There is already a substantial precedent for this programme:

- Dunn and Vicary's *Surface Proofs for Nonsymmetric Linear Logic* establishes a correspondence between logical proof equivalence and geometric equivalence of decorated surfaces. They explicitly discuss proof nets as lower-dimensional shadows of these surfaces.&#x20;

  [image](https://www.google.com/s2/favicons?domain=https://arxiv.org\&sz=32)

  arXiv+1

- Hughes's *Proofs Without Syntax* characterizes proofs of classical propositional logic using graph homomorphisms.&#x20;

  [image](https://www.google.com/s2/favicons?domain=https://annals.math.princeton.edu\&sz=32)

  Annals of Mathematics

- *First-order Proofs Without Syntax* extends the programme to predicate logic.&#x20;

  [image](https://www.google.com/s2/favicons?domain=https://arxiv.org\&sz=32)

  arXiv

- Heijltjes, Hughes and Straßburger's *Intuitionistic Proofs Without Syntax* develops an analogous geometry for intuitionistic proofs, with polynomial full completeness.&#x20;

  [image](https://www.google.com/s2/favicons?domain=https://purehost.bath.ac.uk\&sz=32)

  purehost.bath.ac.uk



I would formulate a general **proof realization problem**: determine whether a domain's combinatorial proofs can be realized as geometric diagrams, such that proof composition, equivalence and normalization admit corresponding geometric operations.

The existence of such realizations for arbitrary theories remains a research objective here, not an established result.

## **4. The diagrammatic presentation problem**

The previous problems concern entire theories. This problem concerns particular mathematical entities and classes of entities.

A diagrammatic presentation should ideally be more than an injective encoding into geometric figures. It should transport mathematically meaningful structure into geometric structure.

Suppose \\(X\\) is a space of mathematical states, equipped with operations, relations and invariants. Seek a geometric state space \\(Y\\) and a map

\\[ r:X\longrightarrow Y \\]

such that selected mathematical structures on \\(X\\) correspond to independently meaningful geometric structures on \\(Y\\).

For example, a permutation can admit several such presentations.

**Wiring diagram**

Permutation as a bijective map.

**Cycle diagram**

Permutation as a group action.

**Permutation matrix**

Permutation as a linear operator.

**Permutation plot**

Permutation as a finite ordered point set.

All four presentations denote the same permutation, but each gives geometric significance to different mathematical relationships.

The actual research problem is to systematically discover such correspondences.

### **5. A uniform family of diagrammatic research questions**

Rather than asking researchers to invent an arbitrary visualization of \\(X\\), I would provide the following family of realization problems.

| Mathematical structure | Geometric realization problem                                                                                     |
| ---------------------- | ----------------------------------------------------------------------------------------------------------------- |
| Entity                 | Can entities be realized as points, graphs, regions, curves, surfaces or configurations?                          |
| Operation              | Can the operation be realized by gluing, cutting, folding, overlaying or transforming configurations?             |
| Relation               | Can the relation be realized by incidence, inclusion, intersection, separation or reachability?                   |
| Equivalence            | Can equivalence be realized by symmetry, deformation, isotopy or geometric congruence?                            |
| Order                  | Can the order be realized by inclusion, orientation, height or directed paths?                                    |
| Metric                 | Can mathematical distance be realized as geometric distance?                                                      |
| Invariant              | Can an invariant be realized as length, area, volume, winding number, connectivity or another geometric quantity? |
| Decomposition          | Can algebraic factorization be realized as geometric dissection?                                                  |
| Duality                | Can duality be realized by reflection, complementation, rotation or geometric dualization?                        |
| Transformation         | Can a transformation be realized as a continuous deformation or discrete geometric move?                          |
| Dynamics               | Can evolution be realized as motion of a geometric system?                                                        |
| Optimization           | Can an optimum be realized as an equilibrium, shortest path or energy minimum?                                    |
| Obstruction            | Can impossibility be realized as a geometric obstruction?                                                         |
| Universal property     | Can the defining factorization be realized as a geometric construction with a uniqueness property?                |

These are not requirements that every presentation must satisfy. Each is a separate research question whose positive answer potentially yields a new diagrammatic language.

The distinction is between:

- Finding a geometric encoding of a mathematical entity.
- Finding a geometric realization of a mathematical **theorem about that entity**.

The latter is the more valuable objective.

For example, instead of asking whether permutations can be drawn as points of a polytope, ask whether permutations admit a polytope realization in which adjacent transpositions correspond to edges, inversion distance corresponds to graph distance, and reduced decompositions correspond to shortest paths.

This provides a concrete specification for the desired diagram.

## **6. The simultaneous presentation problem**

Declarative dragging is particularly suited to this framework because it specifies permissible future semantic states and derives drag interactions from their renderings. The authors explicitly demonstrate simultaneous permutation presentations.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://declarative-dragging.github.io\&sz=32)

declarative-dragging.github.io



However, for your purposes, I would generalize beyond multiple presentations of an identical state.

There are at least four mathematical relationships that can justify synchronized diagrams:

| Relationship | Synchronization                                                    |
| ------------ | ------------------------------------------------------------------ |
| Isomorphism  | Both diagrams determine one another uniquely.                      |
| Projection   | One diagram displays a selected part of the information.           |
| Abstraction  | Distinct states can have identical abstract presentations.         |
| Constraint   | Two diagrams denote different but mathematically related entities. |

A general interface state can be defined as

\\[ S= \left\\{ (x_1,\ldots,x_n)\in\prod_i X_i \\;\middle|\\; C(x_1,\ldots,x_n) \right\\}, \\]

where \\(C\\) is a mathematical compatibility condition.

Each diagram is rendered through a projection

\\[ r_i:S\longrightarrow V_i. \\]

A drag interaction proposes a transition \\(s\to s'\\) in \\(S\\). Every diagram is then rendered from \\(s'\\).

This avoids requiring every diagram to determine the entire mathematical state.

#### **Simultaneous permutation presentations**

Wiring diagram

Permutation matrix

Cycle structure

Permutation plot

One-line notation

### **2 3 1 4**

Inversion count

**2**

Apply an adjacent transposition to the input positions.

1 ↔ 2

2 ↔ 3

3 ↔ 4

Reset to identity

This is a simplified button-based demonstration of the synchronization model, not an implementation of Dragology.

The more general research problem is to identify which families of presentations collectively expose mathematical relationships that no individual presentation exposes adequately.

## **7. Example: developing a classical mechanics course**

A preliminary domain decomposition could look as follows. These are proposed research targets, not claims that the corresponding complete calculi already exist.

| Domain                          | Candidate diagrammatic calculus                    |
| ------------------------------- | -------------------------------------------------- |
| Euclidean geometry              | Geometric constructions and transformations        |
| Linear algebra                  | String diagrams for linear maps                    |
| Differential calculus           | Diagrammatic differentiation and chain rules       |
| Ordinary differential equations | Flow and evolution diagrams                        |
| Variational calculus            | Diagrammatic calculus of variations                |
| Symplectic geometry             | Canonical relations and symplectic transformations |
| Mechanical systems              | Compositional system interconnection diagrams      |
| Constraints                     | Diagrammatic reasoning over configuration spaces   |

Then, for particular mathematical entities, apply the realization questions from §5.

Consider the simple pendulum.

**Physical configuration**

Position, constraints and motion.

**Phase portrait**

Energy levels and trajectories.

**Energy landscape**

Turning points and potential energy.

**Configuration manifold**

Configurations and tangent vectors.

The mathematical specifications behind these presentations can be given by the normalized pendulum model

\\[ Q=S^1,\qquad H(\theta,p)=\frac{p^2}{2}+1-\cos\theta, \\]

\\[ \dot\theta=p,\qquad \dot p=-\sin\theta. \\]

From here, one can formulate more targeted realization problems:

- Can the Legendre transformation be performed geometrically between velocity and momentum presentations?
- Can the Euler–Lagrange equations be obtained by directly manipulating a geometric presentation of the action functional?
- Can conservation laws be geometrically derived from symmetry transformations?
- Can mechanical systems be assembled through diagrams whose composition induces the corresponding equations of motion?
- Can canonical transformations be represented by geometric transformations whose well-formedness guarantees preservation of the symplectic structure?

These questions are specific enough to constitute research problems, without predetermining their solutions.

## **8. Deriving mastery skills from the languages**

Once the mathematical languages and their relationships have been established, the course can be generated from a taxonomy of diagrammatic competencies.

| Skill family       | Task                                                                               |
| ------------------ | ---------------------------------------------------------------------------------- |
| Construction       | Construct a diagram satisfying a mathematical specification.                       |
| Recognition        | Identify a property from its diagrammatic presentation.                            |
| Transformation     | Apply a valid diagrammatic rewrite.                                                |
| Derivation         | Reach a target diagram through valid transformations.                              |
| Proof construction | Construct a geometric proof of a given judgment.                                   |
| Translation        | Construct a corresponding diagram in another language.                             |
| Reconstruction     | Recover missing mathematical information from partial presentations.               |
| Coordination       | Manipulate several related diagrams to satisfy a joint constraint.                 |
| Prediction         | Determine the effect of a transformation in another presentation.                  |
| Obstruction        | Establish why a requested construction is impossible.                              |
| Generalization     | Identify a diagrammatic construction applicable to an entire parameterized family. |

A skill should not necessarily correspond to a theorem or a definition. It should correspond to a **mathematically meaningful capability exercised through a diagrammatic interface**.

The mastery DAG can then distinguish prerequisites for understanding the mathematics from prerequisites for fluency in a particular diagrammatic language.

## **9. The overall procedure**

Subject and intended mathematical scope

Domain decomposition

Theories and their interpretations

Diagrammatic calculi

Reasoning

Proof geometries

Proofs

Geometric realizations

Entities

Translations and compatibility conditions

Admissible diagrammatic interactions

Skill extraction and mastery DAG

## **10. The remaining foundational problem**

The biggest unresolved issue in this specification is what qualifies as *intrinsically diagrammatic*.

Without a sufficiently strong answer, the research problems become trivialized by taking any existing formal language and drawing its syntax trees. Conversely, requiring all mathematical reasoning to correspond to continuous geometric deformation would be unnecessarily restrictive.

I would therefore propose the following working principle:

**Diagrammatic maximalism is the systematic realization of mathematical structure by geometric and combinatorial structure, with the objective of making mathematical construction, reasoning and proof directly manipulable.**

Its success is measured along several independent dimensions: expressive completeness, deductive completeness, geometric realization, proof identity, manipulability and interoperability.

The domain decomposition criteria, realization taxonomy and skill taxonomy above are proposed frameworks rather than established classifications. In particular, I have not supplied a canonical algorithm for selecting domains, or a necessary-and-sufficient criterion for intrinsic diagrammaticity. Those are themselves foundational research problems for the programme.

"""
I think the most helpful thing that can be done at this point is to propose high-level, well-formed mathematical problems intended to aid in this direction. So you at the very top of your response, I'll mention quite a few things. But you in section two state a particular research problem. And you initially give it in sort of an informal paragraph way and you become more formal. I find that sticking to a very formal problem is really the best approach because you do not want researchers to have the flexibility to liberally interpret the ask to make it easier on themselves, which in turn makes their solutions less useful to you. So to that end, I think having a list of formally well-posed problems which are broadly applicable for any kind of domain that we might choose. A list of problems of that nature would be most helpful at this point
"""

I think the research programme should distinguish three kinds of diagrammatic languages, rather than treating diagrammatic representation as a single problem.

1. **Diagrammatic calculi:** diagrams in which mathematical expressions, constructions, equations and inequalities can be formulated and manipulated.
2. **Diagrammatic proof systems:** diagrams that denote proofs themselves, rather than merely the statements being proved.
3. **Diagrammatic presentations:** manipulable geometric, topological, combinatorial or dynamical presentations of mathematical entities, properties and relationships.

The first two are concerned with the completeness of mathematical reasoning. The third is concerned with the diversity of ways in which mathematical structures can be understood and manipulated.

There is also a fourth, cross-cutting problem: the construction of coherent translations and simultaneous interactive presentations across these languages.

The objective is not simply to visualize existing mathematics. It is to develop a **diagrammatic infrastructure for doing mathematics**, from which the individual skills and interfaces of the course can be derived.

## **1. Decomposing a subject into diagrammatic domains**

A course topic is not itself necessarily a single mathematical theory. Classical mechanics, for example, draws on theories of geometry, differentiation, dynamical systems, variational calculus and symplectic geometry.

I would define a **diagrammatic domain** by the following data:

| Data          | Purpose                                          |
| ------------- | ------------------------------------------------ |
| Entities      | The mathematical entities being reasoned about   |
| Constructions | Operations for constructing new entities         |
| Judgments     | The assertions one can make about them           |
| Inference     | The valid reasoning between judgments            |
| Semantics     | What the entities and judgments denote           |
| Equivalence   | Which distinctions are mathematically immaterial |

The domain should be identified independently of how it is subsequently drawn.

### **The domain decomposition problem**

Given a subject \\(S\\), identify a finite family of theories

\\[ T_1,\ldots,T_n \\]

and interpretations between them such that the intended mathematical content of \\(S\\) can be expressed and established using these theories.

The decomposition should satisfy:

- **Coverage:** Every intended construction and judgment in the subject is expressible.
- **Deductive adequacy:** Every intended theorem is derivable.
- **Modularity:** Theories can be studied independently of unrelated parts of the subject.
- **Reusability:** Theories are suitable for incorporation into other courses.
- **Interoperability:** Constructions and results can be transported between theories wherever mathematically justified.

The intended scope must be specified. Completeness for a particular formal theory is a meaningful requirement; completeness for everything that might be considered part of classical mechanics is not, without further qualification.

This gives you something more general than a curriculum decomposition. You are identifying the mathematical languages in which the curriculum will be developed.

## **2. The complete diagrammatic calculus problem**

For each identified theory \\(T\\), pose the following research problem.

> Construct an intrinsically diagrammatic, compositional language capable of expressing every construction and judgment of \\(T\\), together with geometrically realizable transformations that are sound and complete for reasoning in \\(T\\).

More formally, seek:

- A class of well-formed diagrams \\(\mathcal D\\).
- A denotation map \\(\llbracket-\rrbracket:\mathcal D\to T\\).
- Geometric operations corresponding to mathematical constructions.
- A collection of diagrammatic rewrite rules generating a relation \\(\leadsto^\*\\).

For an equational theory, the primary requirements are:

**Expressive completeness**

\\[ \forall t\in\operatorname{Term}(T),\ \exists D\in\mathcal D:\quad T\vdash \llbracket D\rrbracket=t. \\]

**Soundness and deductive completeness**

\\[ D\leftrightarrow^\* E \quad\Longleftrightarrow\quad T\vdash\llbracket D\rrbracket =\llbracket E\rrbracket. \\]

For an inequational theory, the corresponding requirement is directed:

\\[ D\leadsto^\* E \quad\Longleftrightarrow\quad T\vdash\llbracket D\rrbracket \leq\llbracket E\rrbracket. \\]

However, these conditions alone are insufficient for your purposes. A conventional term language drawn as syntax trees could satisfy them.

I would impose additional design requirements:

| Requirement                | Intended consequence                                                                                    |
| -------------------------- | ------------------------------------------------------------------------------------------------------- |
| Geometric compositionality | Mathematical composition corresponds to geometric composition.                                          |
| Intrinsic well-formedness  | Validity depends on geometric or combinatorial relationships rather than arbitrary textual conventions. |
| Local reasoning            | Elementary deductions can be performed by spatially localized transformations where possible.           |
| Geometric coherence        | Irrelevant geometric distinctions do not introduce mathematical distinctions.                           |
| Direct manipulability      | Users can initiate transformations by manipulating the relevant geometric elements.                     |
| Economical presentation    | Diagram size reflects meaningful mathematical complexity rather than encoding overhead.                 |

These latter requirements are research objectives rather than universally achievable axioms.

In particular, I would investigate whether the calculus admits a **topological presentation**: some designated class of mathematical equations is accounted for by continuous deformation, with the remaining equations accounted for by local transformations that can change the diagram's combinatorial structure.

This is substantially stronger than asking for graphical notation.

## **3. The proof geometry problem**

For every domain, there is a separate question concerning the geometry of its proofs.

> Construct a class of geometric or combinatorial structures that directly denote proofs in \\(T\\), equipped with intrinsic correctness criteria, geometric composition, and a mathematically justified notion of proof equivalence.

Let \\(\mathcal P_T(J)\\) denote the formal derivations of a judgment \\(J\\), and let \\(\sim_T\\) denote the chosen equivalence relation on derivations.

The strongest desirable result would be a correspondence

\\[ \mathcal P_T(J)/{\sim_T} \\;\cong\\; \mathcal G_T(J)/{\simeq} \\]

where \\(\mathcal G_T(J)\\) is a class of geometric proofs of \\(J\\), and \\(\simeq\\) is an intrinsically geometric equivalence.

The research questions are then:

- **Correctness:** Which geometric structures denote valid proofs?
- **Completeness:** Does every proof admit a geometric presentation?
- **Canonicity:** Does geometric equivalence capture exactly the intended proof equivalence?
- **Composition:** Can proofs be composed by geometric operations?
- **Normalization:** Can cut elimination or other proof reductions be realized geometrically?
- **Construction:** Can a user progressively construct a valid proof through meaningful partial proof states?

The last requirement is particularly important for the game. A correctness criterion for completed proofs does not necessarily provide a satisfactory interface for constructing them.

### **The relationship between proof geometries and diagrammatic calculi**

Proposed relationships to establish for a domain's proof geometry.

There is already a substantial precedent for this programme:

- Dunn and Vicary's *Surface Proofs for Nonsymmetric Linear Logic* establishes a correspondence between logical proof equivalence and geometric equivalence of decorated surfaces. They explicitly discuss proof nets as lower-dimensional shadows of these surfaces.&#x20;

  [image](https://www.google.com/s2/favicons?domain=https://arxiv.org\&sz=32)

  arXiv+1

- Hughes's *Proofs Without Syntax* characterizes proofs of classical propositional logic using graph homomorphisms.&#x20;

  [image](https://www.google.com/s2/favicons?domain=https://annals.math.princeton.edu\&sz=32)

  Annals of Mathematics

- *First-order Proofs Without Syntax* extends the programme to predicate logic.&#x20;

  [image](https://www.google.com/s2/favicons?domain=https://arxiv.org\&sz=32)

  arXiv

- Heijltjes, Hughes and Straßburger's *Intuitionistic Proofs Without Syntax* develops an analogous geometry for intuitionistic proofs, with polynomial full completeness.&#x20;

  [image](https://www.google.com/s2/favicons?domain=https://purehost.bath.ac.uk\&sz=32)

  purehost.bath.ac.uk



I would formulate a general **proof realization problem**: determine whether a domain's combinatorial proofs can be realized as geometric diagrams, such that proof composition, equivalence and normalization admit corresponding geometric operations.

The existence of such realizations for arbitrary theories remains a research objective here, not an established result.

## **4. The diagrammatic presentation problem**

The previous problems concern entire theories. This problem concerns particular mathematical entities and classes of entities.

A diagrammatic presentation should ideally be more than an injective encoding into geometric figures. It should transport mathematically meaningful structure into geometric structure.

Suppose \\(X\\) is a space of mathematical states, equipped with operations, relations and invariants. Seek a geometric state space \\(Y\\) and a map

\\[ r:X\longrightarrow Y \\]

such that selected mathematical structures on \\(X\\) correspond to independently meaningful geometric structures on \\(Y\\).

For example, a permutation can admit several such presentations.

**Wiring diagram**

Permutation as a bijective map.

**Cycle diagram**

Permutation as a group action.

**Permutation matrix**

Permutation as a linear operator.

**Permutation plot**

Permutation as a finite ordered point set.

All four presentations denote the same permutation, but each gives geometric significance to different mathematical relationships.

The actual research problem is to systematically discover such correspondences.

### **5. A uniform family of diagrammatic research questions**

Rather than asking researchers to invent an arbitrary visualization of \\(X\\), I would provide the following family of realization problems.

| Mathematical structure | Geometric realization problem                                                                                     |
| ---------------------- | ----------------------------------------------------------------------------------------------------------------- |
| Entity                 | Can entities be realized as points, graphs, regions, curves, surfaces or configurations?                          |
| Operation              | Can the operation be realized by gluing, cutting, folding, overlaying or transforming configurations?             |
| Relation               | Can the relation be realized by incidence, inclusion, intersection, separation or reachability?                   |
| Equivalence            | Can equivalence be realized by symmetry, deformation, isotopy or geometric congruence?                            |
| Order                  | Can the order be realized by inclusion, orientation, height or directed paths?                                    |
| Metric                 | Can mathematical distance be realized as geometric distance?                                                      |
| Invariant              | Can an invariant be realized as length, area, volume, winding number, connectivity or another geometric quantity? |
| Decomposition          | Can algebraic factorization be realized as geometric dissection?                                                  |
| Duality                | Can duality be realized by reflection, complementation, rotation or geometric dualization?                        |
| Transformation         | Can a transformation be realized as a continuous deformation or discrete geometric move?                          |
| Dynamics               | Can evolution be realized as motion of a geometric system?                                                        |
| Optimization           | Can an optimum be realized as an equilibrium, shortest path or energy minimum?                                    |
| Obstruction            | Can impossibility be realized as a geometric obstruction?                                                         |
| Universal property     | Can the defining factorization be realized as a geometric construction with a uniqueness property?                |

These are not requirements that every presentation must satisfy. Each is a separate research question whose positive answer potentially yields a new diagrammatic language.

The distinction is between:

- Finding a geometric encoding of a mathematical entity.
- Finding a geometric realization of a mathematical **theorem about that entity**.

The latter is the more valuable objective.

For example, instead of asking whether permutations can be drawn as points of a polytope, ask whether permutations admit a polytope realization in which adjacent transpositions correspond to edges, inversion distance corresponds to graph distance, and reduced decompositions correspond to shortest paths.

This provides a concrete specification for the desired diagram.

## **6. The simultaneous presentation problem**

Declarative dragging is particularly suited to this framework because it specifies permissible future semantic states and derives drag interactions from their renderings. The authors explicitly demonstrate simultaneous permutation presentations.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://declarative-dragging.github.io\&sz=32)

declarative-dragging.github.io



However, for your purposes, I would generalize beyond multiple presentations of an identical state.

There are at least four mathematical relationships that can justify synchronized diagrams:

| Relationship | Synchronization                                                    |
| ------------ | ------------------------------------------------------------------ |
| Isomorphism  | Both diagrams determine one another uniquely.                      |
| Projection   | One diagram displays a selected part of the information.           |
| Abstraction  | Distinct states can have identical abstract presentations.         |
| Constraint   | Two diagrams denote different but mathematically related entities. |

A general interface state can be defined as

\\[ S= \left\\{ (x_1,\ldots,x_n)\in\prod_i X_i \\;\middle|\\; C(x_1,\ldots,x_n) \right\\}, \\]

where \\(C\\) is a mathematical compatibility condition.

Each diagram is rendered through a projection

\\[ r_i:S\longrightarrow V_i. \\]

A drag interaction proposes a transition \\(s\to s'\\) in \\(S\\). Every diagram is then rendered from \\(s'\\).

This avoids requiring every diagram to determine the entire mathematical state.

#### **Simultaneous permutation presentations**

Wiring diagram

Permutation matrix

Cycle structure

Permutation plot

One-line notation

### **2 3 1 4**

Inversion count

**2**

Apply an adjacent transposition to the input positions.

1 ↔ 2

2 ↔ 3

3 ↔ 4

Reset to identity

This is a simplified button-based demonstration of the synchronization model, not an implementation of Dragology.

The more general research problem is to identify which families of presentations collectively expose mathematical relationships that no individual presentation exposes adequately.

## **7. Example: developing a classical mechanics course**

A preliminary domain decomposition could look as follows. These are proposed research targets, not claims that the corresponding complete calculi already exist.

| Domain                          | Candidate diagrammatic calculus                    |
| ------------------------------- | -------------------------------------------------- |
| Euclidean geometry              | Geometric constructions and transformations        |
| Linear algebra                  | String diagrams for linear maps                    |
| Differential calculus           | Diagrammatic differentiation and chain rules       |
| Ordinary differential equations | Flow and evolution diagrams                        |
| Variational calculus            | Diagrammatic calculus of variations                |
| Symplectic geometry             | Canonical relations and symplectic transformations |
| Mechanical systems              | Compositional system interconnection diagrams      |
| Constraints                     | Diagrammatic reasoning over configuration spaces   |

Then, for particular mathematical entities, apply the realization questions from §5.

Consider the simple pendulum.

**Physical configuration**

Position, constraints and motion.

**Phase portrait**

Energy levels and trajectories.

**Energy landscape**

Turning points and potential energy.

**Configuration manifold**

Configurations and tangent vectors.

The mathematical specifications behind these presentations can be given by the normalized pendulum model

\\[ Q=S^1,\qquad H(\theta,p)=\frac{p^2}{2}+1-\cos\theta, \\]

\\[ \dot\theta=p,\qquad \dot p=-\sin\theta. \\]

From here, one can formulate more targeted realization problems:

- Can the Legendre transformation be performed geometrically between velocity and momentum presentations?
- Can the Euler–Lagrange equations be obtained by directly manipulating a geometric presentation of the action functional?
- Can conservation laws be geometrically derived from symmetry transformations?
- Can mechanical systems be assembled through diagrams whose composition induces the corresponding equations of motion?
- Can canonical transformations be represented by geometric transformations whose well-formedness guarantees preservation of the symplectic structure?

These questions are specific enough to constitute research problems, without predetermining their solutions.

## **8. Deriving mastery skills from the languages**

Once the mathematical languages and their relationships have been established, the course can be generated from a taxonomy of diagrammatic competencies.

| Skill family       | Task                                                                               |
| ------------------ | ---------------------------------------------------------------------------------- |
| Construction       | Construct a diagram satisfying a mathematical specification.                       |
| Recognition        | Identify a property from its diagrammatic presentation.                            |
| Transformation     | Apply a valid diagrammatic rewrite.                                                |
| Derivation         | Reach a target diagram through valid transformations.                              |
| Proof construction | Construct a geometric proof of a given judgment.                                   |
| Translation        | Construct a corresponding diagram in another language.                             |
| Reconstruction     | Recover missing mathematical information from partial presentations.               |
| Coordination       | Manipulate several related diagrams to satisfy a joint constraint.                 |
| Prediction         | Determine the effect of a transformation in another presentation.                  |
| Obstruction        | Establish why a requested construction is impossible.                              |
| Generalization     | Identify a diagrammatic construction applicable to an entire parameterized family. |

A skill should not necessarily correspond to a theorem or a definition. It should correspond to a **mathematically meaningful capability exercised through a diagrammatic interface**.

The mastery DAG can then distinguish prerequisites for understanding the mathematics from prerequisites for fluency in a particular diagrammatic language.

## **9. The overall procedure**

Subject and intended mathematical scope

Domain decomposition

Theories and their interpretations

Diagrammatic calculi

Reasoning

Proof geometries

Proofs

Geometric realizations

Entities

Translations and compatibility conditions

Admissible diagrammatic interactions

Skill extraction and mastery DAG

## **10. The remaining foundational problem**

The biggest unresolved issue in this specification is what qualifies as *intrinsically diagrammatic*.

Without a sufficiently strong answer, the research problems become trivialized by taking any existing formal language and drawing its syntax trees. Conversely, requiring all mathematical reasoning to correspond to continuous geometric deformation would be unnecessarily restrictive.

I would therefore propose the following working principle:

**Diagrammatic maximalism is the systematic realization of mathematical structure by geometric and combinatorial structure, with the objective of making mathematical construction, reasoning and proof directly manipulable.**

Its success is measured along several independent dimensions: expressive completeness, deductive completeness, geometric realization, proof identity, manipulability and interoperability.

The domain decomposition criteria, realization taxonomy and skill taxonomy above are proposed frameworks rather than established classifications. In particular, I have not supplied a canonical algorithm for selecting domains, or a necessary-and-sufficient criterion for intrinsic diagrammaticity. Those are themselves foundational research problems for the programme.

"""
I think the most helpful thing that can be done at this point is to propose high-level, well-formed mathematical problems intended to aid in this direction. So you at the very top of your response, I'll mention quite a few things. But you in section two state a particular research problem. And you initially give it in sort of an informal paragraph way and you become more formal. I find that sticking to a very formal problem is really the best approach because you do not want researchers to have the flexibility to liberally interpret the ask to make it easier on themselves, which in turn makes their solutions less useful to you. So to that end, I think having a list of formally well-posed problems which are broadly applicable for any kind of domain that we might choose. A list of problems of that nature would be most helpful at this point
"""

The problems should be parameterized by a mathematical theory and its semantics, rather than by a subject name. This makes it possible to instantiate the same research problems for group theory, classical mechanics, probability theory, differential geometry, logic, and so forth.

They should also distinguish **existence, construction, classification, and obstruction problems**. Constructing one satisfactory diagrammatic calculus, for example, is different from characterizing all satisfactory calculi or proving that a particular geometric realization is impossible.

Below is a proposed collection of formal research problems. The definitions and requirements are intended as a research specification, not as claims that all the problems admit positive solutions.

## **0. Common input data**

Let \\(T\\) be an effectively presented mathematical theory, with:

- A collection \\(\mathsf{Ctx}\_T\\) of contexts.
- A collection \\(\mathsf{Term}\_T(\Gamma,A)\\) of terms of type \\(A\\) in context \\(\Gamma\\).
- A collection \\(\mathsf{Judg}\_T(\Gamma)\\) of judgments.
- A collection \\(\mathsf{Proof}\_T(J)\\) of derivations of each judgment \\(J\\).
- A specified congruence \\(\equiv_T\\) on derivations.
- A specified class \\(\mathsf{Mod}(T)\\) of models.

The particular formalism used to present \\(T\\) is not essential, provided that its constructions, judgments, substitution operations and derivations are specified.

Let \\(\mathfrak G\\) be a specified class of admissible geometric or combinatorial structures, together with explicitly defined operations and relations on those structures.

Examples of choices for \\(\mathfrak G\\) include finite graphs, embedded graphs, regular CW complexes, stratified manifolds, polytopal complexes, directed cell complexes and finite-dimensional configuration spaces.

Importantly, \\(\mathfrak G\\) must be specified independently of the proposed solution. Otherwise, any formal language could be made trivially diagrammatic by defining a geometric structure expressly to encode its syntax.

# **I. Domain decomposition**

## **Problem 1. Finite decomposition into mathematical theories**

**Input.** A theory \\(T\\), a finite collection of distinguished judgments \\(J\\), and a class \\(\mathfrak A\\) of admissible theories.

**Problem.** Construct a finite family of theories

\\[ T_1,\ldots,T_n\in\mathfrak A \\]

and a diagram of theory interpretations with colimit \\(U\\), together with an interpretation

\\[ F:U\longrightarrow T, \\]

satisfying the following conditions.

1. **Expressive completeness.** Every type and term needed to formulate a judgment in \\(J\\) is equivalent to the image under \\(F\\) of a type or term in \\(U\\).
2. **Deductive completeness.** For every judgment \\(j\\) in the designated scope,

\\[ T\vdash F(j)\implies U\vdash j. \\]

3\. **Soundness.**

\\[ U\vdash j\implies T\vdash F(j). \\]

4. **Conservativity.** Each inclusion \\(T_i\to U\\) is conservative over a specified class of judgments of \\(T_i\\).
5. **Irredundancy.** No proper subdiagram satisfies conditions 1–4.

Characterize the admissible decompositions and determine whether minimal decompositions exist under a specified complexity measure.

**Purpose.** Determine which mathematical theories need their own diagrammatic languages, and which can be obtained by combining existing languages.

The choice of \\(\mathfrak A\\) is essential. Without restrictions on the admissible theories, the singleton decomposition \\(T_1=T\\) is a trivial solution.

# **II. Complete diagrammatic calculi**

## **Problem 2. Compositional diagrammatic presentation**

**Input.** A theory \\(T\\) and an admissible geometric class \\(\mathfrak G\\).

**Problem.** Construct a diagrammatic language \\(D\\) whose well-formed diagrams belong to \\(\mathfrak G\\), equipped with an interpretation

\\[ \llbracket-\rrbracket:D\longrightarrow T. \\]

Require:

**(a) Effective well-formedness.** Membership in the class of well-formed diagrams is decidable.

**(b) Expressive completeness.** For every context \\(\Gamma\\), type \\(A\\), and term \\(t\\),

\\[ \begin{aligned} &t\in\mathsf{Term}\_T(\Gamma,A)\\\ &\implies\exists d\in D(\Gamma,A): T\vdash\llbracket d\rrbracket=t. \end{aligned} \\]

Contexts and types must themselves admit diagrammatic presentations.

**(c) Compositionality.** Every designated term constructor of \\(T\\) has a corresponding geometric operation in \\(D\\).

For a constructor \\(f\\) of arity \\(k\\), require an operation

\\[ \widehat f:D_1\times\cdots\times D_k\longrightarrow D_0 \\]

such that

\\[ \llbracket\widehat f(d_1,\ldots,d_k)\rrbracket = f(\llbracket d_1\rrbracket,\ldots,\llbracket d_k\rrbracket). \\]

Each \\(\widehat f\\) must belong to the independently specified admissible operations of \\(\mathfrak G\\).

**(d) Substitution.** Substitution is realized by an admissible geometric operation, satisfying the substitution laws.

**(e) Geometric invariance.** A designated geometric equivalence \\(\simeq\_{\mathfrak G}\\) preserves denotation:

\\[ d\simeq\_{\mathfrak G}e \implies T\vdash\llbracket d\rrbracket=\llbracket e\rrbracket. \\]

**(f) Effective translation.** There are terminating algorithms translating diagrams into terms and terms into diagrams, preserving denotation.

Determine for which pairs \\((T,\mathfrak G)\\) such a presentation exists.

This problem concerns the diagrammatic formulation of mathematics, before considering diagrammatic deduction.

## **Problem 3. Finite local diagrammatic axiomatization**

**Input.** An equational or inequational theory \\(T\\), and a diagrammatic presentation \\(D\\) obtained from Problem 2.

**Problem.** Construct a finite set of geometric rewrite schemata

\\[ R=\\{\ell_i\longrightarrow r_i\\}\_{i=1}^{n} \\]

such that:

- Applicability of a rewrite schema is decidable.
- Every rewrite replaces a geometrically specified subdiagram while preserving its interface with the remainder of the diagram.
- Rewrite application is closed under admissible geometric composition.
- The number of explicitly matched generators in each schema is bounded independently of the size of the diagram being rewritten.

Let \\(\longrightarrow_R\\) denote the induced rewrite relation, including the designated geometric equivalences.

For an equational theory, require

\\[ d\leftrightarrow_R^\*e \iff T\vdash\llbracket d\rrbracket=\llbracket e\rrbracket. \\]

For an inequational theory, require

\\[ d\longrightarrow_R^\*e \iff T\vdash\llbracket d\rrbracket\leq\llbracket e\rrbracket. \\]

Determine whether such a finite local axiomatization exists. If not, establish which requirements cannot simultaneously be satisfied.

The boundedness requirement prevents a purported local rewrite from performing an arbitrarily large mathematical deduction in one step.

## **Problem 4. Geometric coherence**

**Input.** A diagrammatic presentation \\(D\\), a theory \\(T\\), and a specified subtheory \\(E\subseteq T\\).

**Problem.** Construct a geometric realization

\\[ r:D\longrightarrow\mathfrak G \\]

such that, for all parallel diagrams,

\\[ r(d)\simeq\_{\mathfrak G}r(e) \iff E\vdash\llbracket d\rrbracket=\llbracket e\rrbracket. \\]

Here \\(\simeq\_{\mathfrak G}\\) is an independently defined geometric equivalence, such as ambient isotopy, homeomorphism, graph isomorphism or a designated class of deformations.

Furthermore, require that geometric composition commutes with \\(r\\).

For a fixed \\(T\\) and \\(\mathfrak G\\), characterize the maximal subtheories \\(E\\) admitting such a realization.

This formalizes the question of **how much mathematical reasoning can be absorbed into the geometry itself**, rather than requiring explicit rewrite rules.

## **Problem 5. Diagrammatic normalization**

**Input.** A sound and complete diagrammatic rewrite calculus \\((D,R)\\).

**Problem.** Determine whether there exists an orientation or alternative finite set of local rewrite rules \\(R'\\) satisfying:

\\[ d\leftrightarrow\_{R'}^\*e \iff d\leftrightarrow_R^\*e, \\]

such that rewriting modulo geometric equivalence is terminating and confluent.

If such an \\(R'\\) exists, construct a normalization algorithm \\(N\\) satisfying

\\[ N(d)\simeq\_{\mathfrak G}N(e) \iff T\vdash\llbracket d\rrbracket=\llbracket e\rrbracket. \\]

Determine the computational complexity of normalization and the maximal intermediate diagram size.

When equality in \\(T\\) is undecidable, an effective canonical normalization satisfying these requirements cannot exist. A suitable secondary problem is to characterize fragments admitting normalization.

# **III. Diagrammatic proof theory**

## **Problem 6. Fully complete geometric proof representation**

**Input.** A deductive theory \\(T\\), a congruence \\(\equiv_T\\) on its proofs, and a geometric class \\(\mathfrak G\\) with a specified equivalence \\(\simeq\_{\mathfrak G}\\).

**Problem.** For each judgment \\(J\\), construct a class of geometric proofs

\\[ G_T(J)\subseteq\mathfrak G \\]

and a map

\\[ r_J:\mathsf{Proof}\_T(J)\longrightarrow G_T(J) \\]

satisfying:

**(a) Intrinsic correctness.** There is an effective geometric correctness criterion characterizing membership in \\(G_T(J)\\), which does not require a formal derivation of \\(J\\) as auxiliary input.

**(b) Surjectivity modulo geometric equivalence.**

\\[ \forall g\in G_T(J),\ \exists p\in\mathsf{Proof}\_T(J): r_J(p)\simeq\_{\mathfrak G}g. \\]

**(c) Exact proof identity.**

\\[ r_J(p)\simeq\_{\mathfrak G}r_J(q) \iff p\equiv_T q. \\]

**(d) Geometric composition.** Every designated operation on proofs corresponds to an admissible geometric operation.

**(e) Sequentialization.** There is a terminating algorithm recovering a formal derivation from a correct geometric proof.

Together, these requirements yield the bijection

\\[ \frac{\mathsf{Proof}\_T(J)}{\equiv_T} \cong \frac{G_T(J)}{\simeq\_{\mathfrak G}}. \\]

Determine for which triples \\((T,\equiv_T,\mathfrak G)\\) such a representation exists.

Crucially, the equivalence on proofs must be fixed before constructing the geometric language. Otherwise, the researcher could simply define proof equivalence to mean equality of their proposed diagrams.

## **Problem 7. Geometric proof normalization**

**Input.** A geometric proof representation \\(r\\) and a specified proof reduction relation \\(\longrightarrow_T\\).

**Problem.** Construct a finite local geometric rewrite system \\(\longrightarrow_G\\) satisfying:

**Forward simulation.**

\\[ p\longrightarrow_T q \implies r(p)\longrightarrow_G^\*r(q). \\]

**Backward simulation.**

\\[ r(p)\longrightarrow_G g \implies \exists q: \begin{cases} p\longrightarrow_T^\*q,\\\ r(q)\simeq\_{\mathfrak G}g. \end{cases} \\]

Additionally require that irreducibility is preserved and reflected:

\\[ p\text{ is normal} \iff r(p)\text{ is geometrically irreducible}. \\]

Characterize when proof normalization, cut elimination or computational reduction admits such a geometric realization.

A stronger variant requires weak bisimulation between the two reduction systems, with explicit identification of administratively irrelevant steps.

## **Problem 8. Constructive geometric proof correctness**

**Input.** A class \\(G_T(J)\\) of completed geometric proofs.

**Problem.** Construct a class \\(P_T(J)\\) of partial geometric proofs, an initial state \\(i_J\\), and a finite collection of local extension operations generating a transition relation \\(\longrightarrow\\).

Require:

\\[ G_T(J)\subseteq P_T(J), \\]

and the following properties.

**Completeness of construction.**

\\[ \forall g\in G_T(J),\ i_J\longrightarrow^\*g. \\]

**Correctness of completion.**

\\[ p\text{ is completed}\iff p\in G_T(J). \\]

**Preservation of partial well-formedness.**

\\[ p\in P_T(J),\ p\longrightarrow q \implies q\in P_T(J). \\]

**Decidable local extension.** Given a finite partial proof, its elementary extensions can be effectively described.

Investigate the stronger condition

\\[ \forall p\in P_T(J),\ \exists g\in G_T(J): p\longrightarrow^\*g. \\]

The stronger condition states that every admissible partial proof is extendable to a complete proof. It should be posed separately because it can conflict with effective proof construction in theories with undecidable provability.

This problem is especially relevant to interactive proof construction: a geometric correctness criterion for finished proofs alone does not solve it.

## **Problem 9. Higher-dimensional realization of combinatorial proofs**

**Input.** A combinatorial proof language \\(N_T\\), such as a proof-net calculus, and a family of geometric classes \\(\mathfrak G_n\\) indexed by dimension.

**Problem.** Construct an integer \\(n\\), a class of geometric proofs

\\[ S_T\subseteq\mathfrak G_n, \\]

and a geometrically defined projection

\\[ \pi:S_T\longrightarrow N_T. \\]

Require:

\\[ \forall N\in N_T,\ \exists S\in S_T:\pi(S)=N, \\]

and

\\[ \pi(S)\equiv\_{N_T}\pi(S') \iff S\simeq\_{\mathfrak G_n}S'. \\]

Require additionally that proof composition and proof normalization commute with \\(\pi\\), either strictly or modulo explicitly specified equivalences.

Determine:

- The minimum dimension \\(n\\) admitting such a realization.
- Whether the realization can be constructed effectively.
- Whether correctness of a combinatorial proof is equivalent to the existence of a geometric lift.
- Whether distinct geometric lifts of the same combinatorial proof are geometrically equivalent.

This is the generalized form of the relationship you described between proof nets, proofs without syntax, string diagrams and surface diagrams.

# **IV. Diagrammatic realizations of mathematical entities**

The following problems are different from the preceding ones. They concern realizing the mathematical structure of a particular class of entities, rather than constructing a language complete for an entire theory.

For Problems 10–17, fix a mathematical structure

\\[ X= (X;\\{f_i\\},\\{R_j\\},\\{\iota_k\\}), \\]

where \\(f_i\\) are operations, \\(R_j\\) are relations, and \\(\iota_k\\) are distinguished invariants.

Also fix an independently specified geometric structure

\\[ Y= (Y;\\{g_a\\},\\{S_b\\},\\{\nu_c\\}). \\]

The underlying sets \\(X\\) and \\(Y\\) may be replaced by many-sorted structures when necessary.

## **Problem 10. Faithful geometric realization**

**Input.** Mathematical and geometric structures \\(X\\) and \\(Y\\).

**Problem.** Construct an injective map

\\[ r:X\hookrightarrow Y \\]

such that every designated mathematical relation \\(R_j\\) corresponds to a designated geometric relation \\(S\_{\alpha(j)}\\):

\\[ R_j(x_1,\ldots,x_k) \iff S\_{\alpha(j)}(r(x_1),\ldots,r(x_k)). \\]

Require that membership in \\(r(X)\\) is characterized by an independently meaningful geometric condition \\(C\\):

\\[ y\in r(X)\iff C(y). \\]

If \\(X\\) and \\(Y\\) are effectively presented, require computability of \\(r\\), its inverse on its image, and the membership criterion.

The classification variant asks for all realizations satisfying these conditions, up to a specified geometric equivalence.

This is stronger than an encoding problem: both the relations and the admissible geometric configurations must have mathematical significance.

## **Problem 11. Geometric realization of operations**

**Input.** A mathematical structure \\(X\\), an admissible geometric structure \\(Y\\), and specified families of mathematical and geometric operations.

**Problem.** Construct a faithful realization \\(r:X\hookrightarrow Y\\) and an assignment

\\[ f_i\longmapsto g\_{\alpha(i)} \\]

satisfying

\\[ r(f_i(x_1,\ldots,x_k)) = g\_{\alpha(i)}(r(x_1),\ldots,r(x_k)). \\]

For partial operations, additionally require reflection of definedness:

\\[ f_i(x_1,\ldots,x_k)\downarrow \iff g\_{\alpha(i)}(r(x_1),\ldots,r(x_k))\downarrow. \\]

Require that any designated equations between the geometric operations, restricted to \\(r(X)\\), correspond exactly to equations between their associated mathematical operations.

Determine the largest sub-signatures of \\(X\\) that can be simultaneously realized by the admissible geometric operations.

For example, this problem can be instantiated with group multiplication and geometric gluing, or differentiation and geometric constructions on curves.

## **Problem 12. Geometric realization of equivalence relations**

**Input.** A mathematical structure \\(X\\), an equivalence relation \\(E\\) on \\(X\\), and a geometric class \\(Y\\) with an equivalence \\(\simeq\\).

**Problem.** Construct a map \\(r:X\to Y\\) satisfying

\\[ x\\,E\\,x' \iff r(x)\simeq r(x'). \\]

Characterize the image of the induced injection

\\[ X/E\hookrightarrow Y/{\simeq}. \\]

Determine whether \\(r\\) can simultaneously preserve the operations and relations that descend to \\(X/E\\).

Important instantiations include realizing mathematical equivalence by geometric symmetry, deformation, isotopy, congruence or path connectivity.

## **Problem 13. Geometric realization of invariants**

**Input.** A mathematical structure \\(X\\), invariants

\\[ \iota_j:X\longrightarrow V_j, \\]

and a family of independently defined geometric quantities

\\[ \nu_k:Y\longrightarrow W_k. \\]

**Problem.** Construct a faithful realization \\(r:X\hookrightarrow Y\\), an assignment \\(j\mapsto\alpha(j)\\), and prescribed admissible changes of scale \\(h_j\\) satisfying

\\[ \nu\_{\alpha(j)}\circ r=h_j\circ\iota_j. \\]

Require each \\(h_j\\) to be injective on the range of \\(\iota_j\\).

Determine which families of invariants admit simultaneous realization and characterize obstructions to simultaneous realization.

Potential geometric quantities include length, area, volume, dimension, curvature, winding number, connectivity and homological invariants.

The admissible changes of scale must be restricted in advance. Otherwise, arbitrary numerical encodings would weaken the problem substantially.

## **Problem 14. Geometric realization of transformation systems**

**Input.** A mathematical transition system

\\[ (X,\longrightarrow_X) \\]

and a geometric class \\(Y\\) with independently specified elementary moves \\(\longrightarrow_Y\\).

**Problem.** Construct an injective realization \\(r:X\hookrightarrow Y\\) satisfying

\\[ x\longrightarrow_X x' \iff r(x)\longrightarrow_Y r(x'). \\]

Require that geometric moves starting from \\(r(X)\\) remain in \\(r(X)\\).

Consequently, finite sequences of elementary mathematical transformations correspond exactly to finite sequences of elementary geometric moves.

A stronger metric variant asks for

\\[ d_X(x,x')=d_Y(r(x),r(x')), \\]

where the distances are induced by specified costs on elementary transitions.

Example: realize permutations as permutohedron vertices so that swapping adjacent positions corresponds exactly to edge traversal. The illustrated hexagon is the adjacent-transposition graph of S₃.

The general problem asks which mathematical transformation systems admit analogous geometric realizations.

## **Problem 15. Geometric realization of dynamical systems**

**Input.** A dynamical system \\((X,\Phi)\\), where

\\[ \Phi:\mathbb R\_{\geq0}\times X\longrightarrow X \\]

is a continuous semiflow, and an admissible class of geometric or physical dynamical systems.

**Problem.** Construct a system \\((Y,\Psi)\\) in the admissible class and a topological embedding \\(r:X\hookrightarrow Y\\) satisfying

\\[ r(\Phi_t(x))=\Psi_t(r(x)) \\]

for all \\(x\in X\\) and \\(t\geq0\\).

Require that \\(r(X)\\) is invariant under \\(\Psi\\) and geometrically characterized.

Investigate variants imposing preservation and reflection of:

- Equilibria and periodic trajectories.
- First integrals.
- Stability.
- Symmetries.
- Accessible control states.

This problem captures physical simulation as a diagrammatic realization of a mathematical system, rather than simply as an animation of computed values.

## **Problem 16. Geometric realization of optimization problems**

**Input.** A constrained optimization problem

\\[ \min\_{x\in F\subseteq X} f(x) \\]

and an admissible family of geometric objective functions.

**Problem.** Construct an embedding \\(r:X\hookrightarrow Y\\), a geometrically defined feasible region \\(K\subseteq Y\\), and an admissible geometric quantity \\(g:Y\to\mathbb R\\), satisfying

\\[ r(F)=K \\]

and

\\[ f(x)\leq f(x') \iff g(r(x))\leq g(r(x')). \\]

Require additionally, where applicable, that local minima, critical points and descent directions correspond under \\(r\\).

A dynamical variant asks for a physically realizable evolution on \\(K\\) whose asymptotically stable equilibria correspond exactly to the desired optima.

This provides a formal way of asking whether an optimization problem can be realized through shortest paths, mechanical equilibrium, geometric dissection or energy minimization.

## **Problem 17. Geometric realization of universal properties**

**Input.** A category \\(\mathcal C\\), a specified family of universal constructions \\(\mathcal U\\), and a category of geometric structures \\(\mathcal G\\) with independently defined geometric constructions.

**Problem.** Construct a fully faithful functor

\\[ F:\mathcal C\hookrightarrow\mathcal G \\]

such that every designated universal construction \\(U\in\mathcal U\\) is preserved and reflected by \\(F\\).

In addition, require that \\(F(U)\\) is obtained by an admissible geometric construction rather than by transporting the definition of \\(U\\) along \\(F\\).

For a designated pushout, for example, require

\\[ F(B\amalg_A C) \cong F(B)\amalg\_{F(A)}F(C), \\]

where the pushout on the right is realized by a specified geometric gluing operation.

Determine which classes of universal constructions admit simultaneous geometric realization.

# **V. Multiple simultaneous diagrammatic languages**

## **Problem 18. Jointly faithful geometric realizations**

**Input.** A mathematical structure \\(X\\) and a finite family of admissible geometric classes \\(Y_1,\ldots,Y_n\\).

**Problem.** Construct maps

\\[ r_i:X\longrightarrow Y_i \\]

which need not individually be injective, but for which the product map

\\[ r=(r_1,\ldots,r_n): X\longrightarrow\prod_iY_i \\]

is injective.

For each distinguished relation \\(R_j\\) on \\(X\\), require an admissible geometric predicate \\(P_j\\), defined using one or more of the \\(Y_i\\), satisfying

\\[ R_j(x_1,\ldots,x_k) \iff P_j(r(x_1),\ldots,r(x_k)). \\]

Require that the joint image admits an intrinsic geometric characterization:

\\[ r(X)= \left\\{ (y_1,\ldots,y_n):C(y_1,\ldots,y_n) \right\\}. \\]

Determine the minimum families of realizations covering the designated mathematical structure, and characterize trade-offs between different families.

A useful stronger requirement is that every presentation realizes at least one distinguished relation or operation by admissible geometric means that the other presentations cannot collectively realize.

This gives a precise notion of productive redundancy: retaining information in multiple presentations while exposing distinct aspects of that information geometrically.

## **Problem 19. Diagrammatic translation**

**Input.** Two diagrammatic languages \\(D_1,D_2\\), theories \\(T_1,T_2\\), and an interpretation

\\[ F:T_1\longrightarrow T_2. \\]

**Problem.** Construct a geometric translation

\\[ \widehat F:D_1\longrightarrow D_2 \\]

satisfying

\\[ \llbracket\widehat F(d)\rrbracket_2 = F(\llbracket d\rrbracket_1). \\]

Require preservation of geometric composition, well-formedness and deduction:

\\[ d\longrightarrow_1^\*e \implies \widehat F(d)\longrightarrow_2^\*\widehat F(e). \\]

When \\(F\\) is conservative, investigate whether deduction can also be reflected.

For a family of theory interpretations, require coherent translations:

\\[ \widehat{G\circ F} \simeq \widehat G\circ\widehat F, \qquad \widehat{\mathrm{id}}\simeq\mathrm{id}. \\]

The stronger geometric version requires translations themselves to be generated by a finite collection of admissible geometric operations.

## **Problem 20. Simultaneous geometric manipulation**

**Input.** A mathematical state space \\(X\\), geometric presentations

\\[ r_i:X\longrightarrow Y_i, \\]

and admissible transition relations on \\(X\\) and the \\(Y_i\\).

**Problem.** Construct partial update operations

\\[ u_i:X\times Y_i\rightharpoonup X \\]

satisfying the following laws.

**Put–Get.**

\\[ r_i(u_i(x,y))=y. \\]

**Get–Put.**

\\[ u_i(x,r_i(x))=x. \\]

**Put–Put.**

\\[ u_i(u_i(x,y),z)=u_i(x,z), \\]

whenever the relevant updates are defined.

**Transition soundness.**

\\[ x\longrightarrow_X u_i(x,y) \\]

whenever the update changes the state.

**Transition completeness.** Every designated elementary mathematical transition is realizable as an admissible interaction in at least one presentation.

All other presentations are updated by evaluating

\\[ r_j(u_i(x,y)). \\]

Manipulation of one geometric presentation determines an updated mathematical state, from which every presentation is recomputed.

The three update laws constitute a strong specification. A secondary problem is to determine which laws can be relaxed when interactions are ambiguous, history-dependent or nondeterministic.

# **VI. Declarative dragging and geometric interaction**

## **Problem 21. Continuous realization of elementary reasoning**

**Input.** A diagrammatic calculus \\(D\\), its elementary rewrite relation \\(R\\), and a finite-dimensional geometric configuration space \\(C\\).

**Problem.** Construct a realization

\\[ r:D\longrightarrow C \\]

and a stratification of \\(C\\) into admissible interaction states.

For every elementary rewrite \\(d\to_R e\\), construct a continuous path

\\[ \gamma:[0,1]\longrightarrow C \\]

such that

\\[ \gamma(0)=r(d),\qquad \gamma(1)=r(e). \\]

Require:

1. Every intermediate configuration satisfies the specified interaction constraints.
2. Every admissible elementary interaction between realized diagrams corresponds to a valid elementary rewrite.
3. Each rewrite can be initiated by manipulating a bounded number of geometric control points.
4. Rewrites localized to a subdiagram can be realized while fixing the geometric realization of its complement outside the designated interaction region.
5. The admissible path families are effectively parameterized.

The intermediate configurations need not themselves denote completed mathematical expressions. Instead, their relationship to the elementary transformation must be explicitly specified.

Determine which diagrammatic calculi admit such realizations, and the minimum required configuration-space dimension.

This is a direct formalization of the requirement that mathematical reasoning be performable through dragging rather than through selecting textual commands.

## **Problem 22. Geometric interaction coherence**

**Input.** A diagrammatic rewrite calculus and a continuous realization of its elementary rewrites.

**Problem.** Let \\(\mathcal R_D\\) be the category of diagrams and finite rewrite sequences modulo a specified equivalence on derivations. Let \\(\mathcal P_C\\) be a category of admissible geometric paths modulo a specified path equivalence.

Construct a fully faithful functor

\\[ F:\mathcal R_D\hookrightarrow\mathcal P_C \\]

extending the elementary interaction realization.

In particular, for parallel rewrite sequences \\(p,q\\), require

\\[ p\equiv_Dq \iff F(p)\simeq_CF(q). \\]

Additionally require that independent rewrites correspond to geometrically independent interactions.

This is the higher-dimensional analogue of geometric coherence. Problem 4 concerns equivalence of diagrams; this problem concerns equivalence of ways of transforming diagrams.

## **Problem 23. Bounded-complexity interaction realization**

**Input.** A diagrammatic calculus equipped with a size function

\\[ |{-}|:D\longrightarrow\mathbb N \\]

and an elementary rewrite system.

**Problem.** Construct a geometric interaction realization with explicit bounds on:

\\[ \begin{aligned} &\text{Number of geometric primitives},\\\ &\text{Number of control points per elementary move},\\\ &\text{Time required to compute admissible transitions},\\\ &\text{Time required to update presentations},\\\ &\text{Maximum intermediate configuration complexity}. \end{aligned} \\]

Require polynomial bounds in diagram size and, for specified local interactions, bounds depending only on the matched subdiagram and its interface.

Establish lower bounds on these quantities or prove that particular bounds are incompatible with soundness and completeness.

This problem prevents a technically complete but computationally or interactively unusable diagrammatic language from being treated as a satisfactory solution.

# **VII. Classification and systematic discovery**

The preceding problems specify desired constructions. There is a further class of problems concerned with discovering which constructions should be investigated in the first place.

## **Problem 24. Classification of diagrammatic realizations**

**Input.** A mathematical structure \\(X\\), a family of geometric classes

\\[ \mathfrak G_1,\ldots,\mathfrak G_n, \\]

and a specified collection of realization requirements selected from Problems 10–17.

**Problem.** Classify the realizations satisfying those requirements, modulo admissible geometric isomorphism.

For realizations \\(r:X\to Y\\) and \\(r':X\to Y'\\), define equivalence by the existence of an admissible geometric isomorphism \\(h\\) satisfying

\\[ h\circ r=r'. \\]

Determine whether the equivalence classes:

- Admit a finite classification.
- Admit an effective enumeration.
- Admit a decidable equivalence relation.
- Admit canonical representatives.
- Admit a finite generating family under designated composition operations.

This is the general problem of enumerating the diagrammatic possibilities for a particular mathematical structure.

## **Problem 25. Maximal simultaneous realization**

**Input.** A finite set \\(M\\) of distinguished mathematical features and a specified family of admissible geometric realizations.

A feature may be an operation, relation, invariant, equivalence, transformation system or universal construction.

**Problem.** For each realization \\(r\\), define its coverage by

\\[ \operatorname{Cov}(r)= \left\\{ m\in M: r\text{ realizes }m \text{ according to its specified requirement} \right\\}. \\]

Characterize the inclusion-maximal achievable subsets of \\(M\\).

Then, given a complexity budget \\(B\\), solve

\\[ \max\_{\mathcal R} \left| \bigcup\_{r\in\mathcal R}\operatorname{Cov}(r) \right| \\]

subject to

\\[ \operatorname{Cost}(\mathcal R)\leq B. \\]

A multiobjective variant replaces the cost function with a vector measuring geometric complexity, computational complexity, interaction complexity and presentation count.

This formalizes the selection of complementary diagrammatic representations rather than merely maximizing their number.

## **Problem 26. Obstructions to diagrammatic realization**

**Input.** A mathematical theory or structure \\(X\\), a geometric class \\(\mathfrak G\\), and a specified set of realization requirements \\(P\\).

**Problem.** Construct necessary conditions for the existence of a realization

\\[ r:X\longrightarrow Y,\qquad Y\in\mathfrak G, \\]

satisfying \\(P\\).

Identify invariants \\(I\\) and geometric restrictions \\(Q\\) such that

\\[ \exists r\text{ satisfying }P \implies Q(I(X)). \\]

Seek complete obstruction theories, for which the converse also holds.

Where existence fails, determine the minimal relaxation of \\(P\\), or the minimal enlargement of \\(\mathfrak G\\), permitting a realization.

This is important because a negative result about a particular geometric class should help determine the next geometric class to investigate.

# **VIII. How the problems would be instantiated**

For a given subject, the research specification would be produced by filling in the parameters of these problems.

For example, for finite permutations:

| Parameter              | Possible instantiation                                             |
| ---------------------- | ------------------------------------------------------------------ |
| Mathematical structure | Symmetric groups \\(S_n\\)                                         |
| Operations             | Multiplication, inversion, adjacent transposition                  |
| Relations              | Weak order, conjugacy, divisibility of reduced words               |
| Invariants             | Inversion count, cycle type, parity, order                         |
| Transformations        | Multiplication by designated generators                            |
| Geometric classes      | Wiring diagrams, graphs, polytopes, matrices, point configurations |
| Geometric operations   | Gluing, edge traversal, reflection, permutation of coordinates     |
| Geometric quantities   | Graph distance, dimension, connectivity, orientation               |

Problem 13 then produces separate realization problems for inversion count, parity, cycle type and other invariants. Problem 14 produces realization problems for the different transformation systems. Problem 25 asks which collection of geometric languages realizes the largest portion of the mathematical structure.

The important distinction is that the research problems are generated from **the mathematical structure being studied**, not from an inventory of visualizations already known.

# **IX. Remaining foundational decisions**

There are three parameters that cannot be eliminated from these specifications without substantially weakening them.

**1. Admissible geometry.** A definition of geometric structures, predicates and operations that excludes arbitrary syntax encodings. The geometric primitives must be fixed independently of the theory being realized.

**2. Distinguished mathematical structure.** A specification of which mathematical operations, relations and invariants are to be realized. Otherwise, trivial or irrelevant realizations may satisfy the formal conditions.

**3. Computational and interaction complexity.** Explicit resource bounds determining when a formally correct realization is suitable for the game.

The collection of problems above is a proposed formal research programme, not an established classification. In particular, I have deliberately not assumed that all theories admit finite local calculi, decidable proof correctness modulo arbitrary proof equivalence, canonical normalization, or finite-dimensional faithful geometric realizations.

The central methodological principle is that each research question should specify a **structure-preserving and, where appropriate, structure-reflecting correspondence between independently defined mathematical and geometric structures**. That is what prevents the researcher from satisfying the problem merely by drawing conventional mathematical syntax.

"""
Yeah, so this wasn't really what I asked for. So what you've given me is essentially given a particular domain, what are the formal mathematical questions we would be asking about that domain, as well as some guidance on specific kinds of problems. This is useful, but it's not what I was asking about. What I was asking about instead were ambitious, broadly applicable conjectures, unresolved problems, research asks, formal research asks, whose solution would eliminate major ambiguities in this problem space
"""

The distinction is between **a family of research problems to instantiate for each domain** and **foundational research problems whose solutions would improve our ability to develop diagrammatic mathematics for arbitrary domains**.

You are asking for the latter. For example, a theorem characterizing exactly which equational theories admit complete planar diagrammatic calculi would be substantially more valuable than a specification for constructing such a calculus for any individual theory.

The objective is to establish a general theory of diagrammatic mathematics, resolving questions about existence, expressiveness, geometric realization, proof identity and discovery.

## **1. A characterization theorem for intrinsically diagrammatic languages**

This is arguably the most foundational problem. Without solving it, there is no mathematically justified distinction between a genuine diagrammatic language and conventional syntax drawn as a graph.

**Research problem.** Develop a presentation-independent characterization of diagrammatic theories satisfying the following requirements:

- Every free symmetric monoidal category admits a diagrammatic presentation.
- The characterization extends to existential graphs, proof nets and higher-dimensional surface calculi.
- Diagrammaticity is preserved under equivalence of theories.
- The characterization distinguishes geometrically meaningful presentations from arbitrary graph encodings of formal syntax.
- The characterization is expressed in terms of intrinsic mathematical properties of the theory and its presentation.

More precisely, construct a category \\(\mathbf{Diag}\\) of diagrammatic languages and a forgetful functor

\\[ U:\mathbf{Diag}\longrightarrow\mathbf{Th}, \\]

where \\(\mathbf{Th}\\) is an appropriate category of mathematical theories.

Characterize the essential image of \\(U\\), its fibres and the existence of adjoints to \\(U\\).

In particular, determine whether a theory has a universal diagrammatic presentation.

**What this would resolve:** what counts as a diagrammatic language, whether diagrammaticity is fundamentally a property of a theory or a choice of presentation, and whether there is a principled procedure for diagrammatizing a theory.

There is a genuine foundational tension here: diagrammaticity might not be invariant under equivalence of theories. A satisfactory solution could establish that impossibility and identify the additional structure a theory must carry.

## **2. A universal geometric coherence theorem**

Existing coherence theorems establish correspondences between particular categorical structures and particular diagrammatic geometries. The research objective here is to generalize the process of establishing these correspondences.

**Research problem.** Let \\(\mathcal P_n\\) be the class of finitely presented \\(n\\)-dimensional categorical theories. Construct a dimension-indexed family of geometric categories \\(\mathcal G_n\\) of decorated stratified piecewise-linear complexes with boundary.

Determine whether there exists an effective construction

\\[ P\longmapsto \mathcal G(P) \\]

and a dimension-preserving equivalence

\\[ F(P)\simeq\mathcal G(P), \\]

where \\(F(P)\\) is the free categorical structure presented by \\(P\\), satisfying:

1. Categorical composition is realized by geometric gluing.
2. Identities are realized by geometric cylinders or their dimension-appropriate analogues.
3. Structural equations are realized by a fixed, theory-independent class of geometric deformations.
4. Nonstructural equations are realized by decorated cells associated with the generating equations of \\(P\\).
5. The construction is compatible with truncation, suspension and change of presentation.
6. Geometric correctness can be checked without recovering an underlying syntactic expression.

Establish the most general class of categorical theories for which such a theorem holds, together with necessary and sufficient conditions on their presentations.

A construction that separately introduces geometric moves for every categorical structural axiom would not satisfy condition 3.

**Existing foundation:** The string diagram rewrite theory developed by Bonchi, Gadducci, Kissinger, Sobociński and Zanasi establishes exact correspondences between rewriting modulo certain categorical structures and hypergraph rewriting.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://arxiv.org\&sz=32)

arXiv+1



**What this would resolve:** whether developing a complete diagrammatic calculus for a new domain can be reduced to presenting its mathematics as an appropriate categorical theory, with coherence and geometric correctness following from a general theorem.

## **3. The geometric dimension hierarchy of mathematical theories**

Different mathematical theories might intrinsically require different geometric dimensions. Establishing whether this is true would help determine when to use graphs, string diagrams, surface diagrams or higher-dimensional structures.

**Research problem.** Let \\(\mathcal T\\) be the class of finitely presented many-sorted equational theories.

For each \\(n\\), define \\(\mathcal D_n\subseteq\mathcal T\\) to be the theories admitting complete compositional diagrammatic presentations by finite decorated stratified complexes of dimension at most \\(n\\), subject to the following uniform restrictions:

- Mathematical substitution is realized by gluing.
- Diagrammatic equivalence is generated by geometric deformation and finitely many bounded-support moves.
- The translation preserves the interfaces corresponding to variables.
- Translation increases expression size by at most a polynomial.
- Auxiliary geometric structure is independent of the particular theorem being expressed.

Determine whether the hierarchy

\\[ \mathcal D_0\subseteq\mathcal D_1 \subseteq\mathcal D_2\subseteq\cdots \\]

stabilizes.

In particular, establish or refute the conjecture

\\[ \exists n\in\mathbb N: \quad\mathcal D_n=\mathcal T. \\]

If it stabilizes, determine the least such \\(n\\). If it does not, construct a family of theories whose minimum diagrammatic dimension is unbounded.

A stronger version replaces equational theories with essentially algebraic, first-order or dependent type theories.

A crucial qualification is that purely computational graph encodings must be excluded. The interesting dimension is the minimum dimension required to preserve the designated mathematical structure, not merely to store expressions.

**What this would resolve:** whether a finite inventory of geometric languages can suffice for mathematics generally, or whether fundamentally new diagrammatic geometries will continually be necessary.

## **4. A general theorem of proofs without syntax**

Hughes established soundness and completeness for classical propositional logic using combinatorial proofs defined by graph homomorphisms.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://annals.math.princeton.edu\&sz=32)

Annals of Mathematics



The foundational question is how far this programme can be generalized independently of the particular logic.

**Research problem.** Let \\(\mathcal L\\) be the class of finitely presented propositional logics admitting a finitary cut-free sequent calculus in which every premise formula is a subformula of a conclusion formula.

Determine whether there exists an effective construction assigning to every \\(L\in\mathcal L\\):

- A finite relational signature \\(\Sigma_L\\).
- A translation \\(J\mapsto B_L(J)\\) from sequents to finite \\(\Sigma_L\\)-structures.
- An isomorphism-invariant class \\(\mathcal C_L\\) of finite \\(\Sigma_L\\)-structures.
- A class \\(\mathcal M_L\\) of homomorphisms defined by structural conditions.

Such that

\\[ L\vdash J \iff \exists P\in\mathcal C_L,\ \exists h:P\to B_L(J),\ h\in\mathcal M_L. \\]

Require additionally:

1. Membership in \\(\mathcal C_L\\) and \\(\mathcal M_L\\) is decidable in polynomial time.
2. The translation of sequents is compositional with respect to logical connectives.
3. Identity proofs and cut composition correspond to operations on relational structures and homomorphisms.
4. The correctness conditions do not quantify over sequent derivations.
5. The relational structures do not record inference-rule applications or the derivation's ancestor relation.
6. Permutations of independent inference rules induce isomorphic combinatorial proofs.

Characterize the largest subclasses of \\(\mathcal L\\) admitting such a construction.

Then investigate extensions to quantified, modal, higher-order and dependent logics.

**What this would resolve:** whether proof nets and combinatorial proofs are manifestations of a general construction applicable to logical theories, or whether each logic requires substantially independent proof-geometric research.

## **5. The surface realization conjecture for combinatorial proofs**

This directly addresses your suspicion about the relationship between proofs without syntax and higher-dimensional diagrammatic languages.

Dunn and Vicary have constructed three-dimensional proof diagrams for nonsymmetric multiplicative linear logic with units, and explicitly relate their projections to proof nets.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://pure-oai.bham.ac.uk\&sz=32)

Pure OAI+1



**Research problem.** Construct a geometric realization of the category of classical propositional combinatorial proofs in which:

- Formulas modulo their structural equivalences are represented by decorated boundary complexes.
- Combinatorial proofs are represented by decorated stratified surfaces.
- Proof composition corresponds to gluing.
- Combinatorial proof identity corresponds exactly to a specified geometric deformation equivalence.

Writing \\(\mathcal C\\) for the combinatorial proof category and \\(\mathcal S\\) for the surface category, seek an equivalence

\\[ \mathcal C\simeq\mathcal S \\]

induced by a geometric projection.

In particular, require a projection \\(\pi\\) such that

\\[ \pi(S)\cong\pi(S') \iff S\simeq\_{\mathrm{geom}}S', \\]

and such that a candidate combinatorial proof satisfies its correctness criterion if and only if it admits an admissible geometric lift.

The stronger conjecture is that a common geometric framework exists for:

- Multiplicative linear proof nets.
- Classical combinatorial proofs.
- Intuitionistic combinatorial proofs.
- Their first-order extensions.

Within this framework, the differences between the logics should be expressed by restrictions on admissible decorations, branching and geometric gluing, rather than by unrelated notions of geometry.

**What this would resolve:** whether proof nets, proofs without syntax and surface proofs can be understood as different manifestations of a unified geometry of mathematical deduction.

## **6. A geometric representation theorem for dependent type theory**

A general solution here could provide diagrammatic access to substantially more mathematics than a collection of individual equational calculi.

**Research problem.** Construct a geometric model of intensional Martin-Löf type theory, initially with dependent products, dependent sums, identity types, natural numbers and a universe.

Specifically, construct a category with families using geometric structures such that:

| Type-theoretic operation | Required geometric realization                                               |
| ------------------------ | ---------------------------------------------------------------------------- |
| Context extension        | Geometric extension or fibration                                             |
| Substitution             | Pullback or geometric gluing                                                 |
| Dependent sum            | Geometric composition of fibrations                                          |
| Dependent product        | A geometric construction satisfying the dependent product universal property |
| Identity type            | A geometric path or higher-dimensional relation                              |
| Transport                | Geometric lifting                                                            |
| Induction                | A geometric extension principle                                              |

Require an equivalence with the syntactic initial model of the type theory, not merely a sound semantic model.

For terms \\(s,t:A\\), require

\\[ r(s)\simeq\_{\mathrm{geom}}r(t) \iff s\equiv\_{\mathrm{def}}t, \\]

where \\(\equiv\_{\mathrm{def}}\\) is definitional equality, while propositional equality is represented by inhabitants of the appropriate geometric identity type.

Require also that the construction extends uniformly when new inductive types and axioms are introduced.

The principal challenge is to obtain an intrinsically geometric presentation rather than an interpretation in spaces in which the original type-theoretic syntax remains necessary for manipulation.

**What this would resolve:** whether a general-purpose diagrammatic foundation of mathematics is possible, reducing the need to develop independent foundational proof languages for each mathematical domain.

## **7. A decomposition theorem for mathematical theories**

The question of which domains deserve separate calculi is itself a structural mathematical problem.

A useful theorem would identify mathematically natural factors of a theory without relying on traditional subject boundaries.

**Research problem.** Let \\(\mathbf{Law}\\) denote the category of finitely presented many-sorted Lawvere theories, equipped with the tensor product of theories.

Call a nonunit theory \\(T\\) tensor-indecomposable when

\\[ T\simeq A\otimes B \\]

implies that either \\(A\\) or \\(B\\) is equivalent to the tensor unit.

Determine the largest class of theories admitting finite factorizations

\\[ T\simeq T_1\otimes\cdots\otimes T_n \\]

into tensor-indecomposable theories, unique up to permutation and equivalence.

If unique factorization fails, characterize the ambiguity and investigate whether there is a canonical space or lattice of decompositions.

Develop analogous decomposition results for:

- Coproducts of theories, representing freely combined operations.
- Pushouts, representing combinations over a common subtheory.
- Distributive laws, representing interacting algebraic structures.

Ultimately, seek a decomposition theorem in which every factor belongs to a class admitting a particular independently developed diagrammatic calculus, and the combination operations preserve diagrammatic completeness.

**What this would resolve:** whether a principled decomposition of mathematics into reusable diagrammatic domains is possible, and how separate diagrammatic languages should interact.

The tensor product is a proposed starting point, not an assumption that all mathematically useful decompositions are tensor factorizations.

## **8. A completeness theorem for the combination of diagrammatic languages**

Even if complete calculi exist individually, one needs a general method of combining them without inventing a new calculus every time.

**Research problem.** Let

\\[ T_1\xleftarrow{f_1}T_0\xrightarrow{f_2}T_2 \\]

be a span of finitely presented mathematical theories, with complete diagrammatic calculi \\(D_0,D_1,D_2\\).

Let

\\[ T=T_1\amalg\_{T_0}T_2 \\]

be the pushout theory.

Construct a geometric combination operation

\\[ D=D_1\amalg^{\mathrm{geom}}\_{D_0}D_2 \\]

such that

\\[ \llbracket D\rrbracket\simeq T. \\]

Require that:

- The geometric combination is computable from the three calculi and their interpretation maps.
- All geometric primitives and rewrite rules originate from the three calculi or from a fixed finite collection of interface constructions.
- No independent search for mathematical identities in \\(T\\) is required.
- The resulting calculus is sound and complete.
- If the original calculi admit terminating, confluent rewriting, characterize when the combined calculus admits it.

Extend the theorem to combinations mediated by distributive laws rather than just pushouts.

The goal is to characterize when **diagrammatization commutes with theory composition**.

**What this would resolve:** whether a library of complete diagrammatic languages can be assembled into courses in a modular way, with completeness inherited rather than reproved.

## **9. A universal realization theory for mathematical structures**

The previous problems focus on languages for reasoning. This one concerns the manipulable geometric figures you described.

A broad representation theorem would be more useful than an enumeration of individual visualizations.

**Research problem.** Let \\(\mathbf{Str}\_\Sigma\\) be the category of finite structures over a finite relational signature \\(\Sigma\\).

Construct a finite collection of geometric structure categories

\\[ \mathcal G_1,\ldots,\mathcal G_k \\]

and a finite, theory-independent family of geometric predicates built from:

- Incidence.
- Intersection.
- Inclusion.
- Connectivity.
- Orientation.
- Metric comparison.
- Geometric symmetry.

Determine whether there exists a fully faithful functor

\\[ F\_\Sigma: \mathbf{Str}\_\Sigma \longrightarrow \prod\_{i=1}^{k}\mathcal G_i \\]

satisfying all of the following:

1. Every relation in \\(\Sigma\\) is preserved and reflected by a geometric predicate from the designated family.
2. Homomorphisms and embeddings correspond to independently defined geometric maps.
3. Automorphisms correspond to geometric symmetries.
4. Products, substructures and quotients are preserved wherever the corresponding constructions exist.
5. Geometric complexity is polynomial in the size of the finite structure.
6. The construction is uniform in \\(\Sigma\\).

An important stronger version requires that selected first-order definable relations are themselves realized geometrically, without running a general-purpose first-order model checker.

Determine the least number of geometric categories needed, their necessary dimensions, and which preservation requirements are mutually incompatible.

**What this would resolve:** whether a general construction can convert mathematical structure into meaningful geometric figures, rather than requiring a new visualization idea for every class of mathematical entities.

The critical distinction from standard graph encodings is preservation of mathematical maps, constructions, symmetries and predicates simultaneously.

## **10. The finite geometric basis conjecture**

This is a stronger and more directly relevant conjecture about the discovery of diagrammatic presentations.

Suppose one has infinitely many possible geometric realizations of a mathematical structure. Is there some finite family from which all meaningful realizations arise?

**Research problem.** Let \\(T\\) be a finitely presented theory, and let \\(\mathbf{Real}(T)\\) be the category whose objects are faithful interpretations of \\(T\\) into a fixed universe of geometric theories, and whose morphisms are structure-preserving geometric interpretations commuting with the interpretation of \\(T\\).

Fix the following admissible operations on realizations:

- Finite products.
- Restriction to substructures.
- Quotients by geometric equivalences.
- Definable projections.
- Composition of interpretations.

Determine whether \\(\mathbf{Real}(T)\\) is finitely generated under these operations, up to equivalence.

That is, establish or refute:

\\[ \exists R_1,\ldots,R_n: \quad \mathbf{Real}(T) = \operatorname{Cl}(R_1,\ldots,R_n). \\]

If the conjecture fails, characterize theories admitting finite geometric bases and identify weaker finiteness properties.

A stronger conjecture asks for an effective algorithm computing a minimal basis from a finite presentation of \\(T\\).

**What this would resolve:** whether the task of enumerating diagrammatic possibilities for a mathematical domain has a principled stopping condition.

This could explain, for instance, whether the wiring, cycle, matrix and permutohedral presentations of permutations belong to a finite generating family of fundamentally distinct presentations.

## **11. A duality theory of complementary diagrammatic presentations**

Your idea of positive redundancy suggests a mathematical notion of complementarity stronger than joint injectivity.

**Research problem.** Let \\(X\\) be a mathematical structure and let \\(\mathcal V(X)\\) be a specified class of geometric views

\\[ v:X\to Y_v. \\]

Let \\(\mathcal M(X)\\) be the lattice of definable mathematical relations and partial operations on \\(X\\).

For \\(S\subseteq\mathcal V(X)\\), define \\(G(S)\subseteq\mathcal M(X)\\) to be the mathematical structure realizable using only the independently specified geometric operations and predicates of the views in \\(S\\).

Investigate whether geometric realizability induces a Galois connection

\\[ G:\mathcal P(\mathcal V(X)) \rightleftarrows \mathcal P(\mathcal M(X)):H \\]

or a related closure system in which geometrically expressible mathematical structures admit canonical generating families.

In particular, determine:

1. Whether there is a mathematically natural lattice of diagrammatic information.
2. Whether joins correspond to combining simultaneous geometric presentations.
3. Whether this lattice admits finite bases, irreducible elements or canonical decompositions.
4. Whether genuinely complementary presentations can be characterized without reference to an externally assigned usefulness score.
5. Whether minimal jointly complete families are computable for finitely presented theories.

A satisfactory theory must distinguish informational equivalence from geometric expressiveness. Two views may each determine the entire mathematical state while making different operations geometrically realizable.

**What this would resolve:** why multiple representations of the same mathematical entity are useful, which representations complement one another, and whether complementary presentations can be systematically discovered.

## **12. A universal theorem of geometric manipulability**

Ultimately, declarative dragging requires more than a static geometric representation. It requires geometric realizations of transformations.

**Research problem.** Let \\(R\\) be a finite local graph rewrite system, and let \\(\mathcal R\\) be its category of finite rewrite sequences modulo the exchange of independent rewrites.

Determine whether there exists a uniform construction of a stratified geometric configuration space \\(C_R\\) and a directed path category \\(\Pi^\rightarrow(C_R)\\) such that

\\[ \mathcal R\simeq\Pi^\rightarrow(C_R)|\_V, \\]

where \\(V\\) is the distinguished set of completed diagram configurations.

Require:

1. Each elementary rewrite corresponds to a continuous manipulation of a bounded number of geometric handles.
2. The bound depends only on \\(R\\), not on the size of the diagram.
3. Local rewrites fix the geometric configuration outside a neighborhood of the matched subgraph.
4. Independent rewrites give rise to independent geometric motions.
5. The number of geometric primitives grows polynomially with graph size.
6. The elementary motions are generated by a fixed finite library of geometric interaction types.
7. Path equivalence reflects precisely the equivalence of rewrite sequences.

Determine whether such a construction exists for all finite local graph rewrite systems, or characterize the maximal class for which it exists.

The construction must do more than draw the configuration graph of a rewrite system. Its geometry must realize the internal structure and locality of the rewritten graphs.

**What this would resolve:** whether declarative dragging interfaces for complete mathematical calculi can be generated from the calculi themselves, rather than requiring individual interface design for every mathematical operation.

## **Relative importance of the problems**

| Problem                          | Major ambiguity eliminated                                        |
| -------------------------------- | ----------------------------------------------------------------- |
| 1. Intrinsic diagrammaticity     | What qualifies as a genuine diagrammatic language?                |
| 2. Universal coherence           | Can complete calculi be systematically derived?                   |
| 3. Dimension hierarchy           | What kinds of geometric languages are necessary?                  |
| 4. General proofs without syntax | Which logics admit intrinsic geometric proofs?                    |
| 5. Surface realization           | Are different proof-geometric programmes unified?                 |
| 6. Diagrammatic type theory      | Is a general diagrammatic foundation possible?                    |
| 7. Theory decomposition          | Which mathematical domains need separate languages?               |
| 8. Combination completeness      | How can independently developed calculi be assembled?             |
| 9. Universal realization         | Can geometric figures be systematically derived from mathematics? |
| 10. Finite geometric basis       | Can diagrammatic possibilities be exhaustively enumerated?        |
| 11. Complementarity duality      | Which simultaneous representations are worthwhile?                |
| 12. Universal manipulability     | Can interactive interfaces be derived from calculi?               |

For the research programme you described, I would prioritize **Problems 1, 4, 5, 7, 9, 10 and 11**. These concern the mathematical design space itself, rather than merely the implementation of languages occupying that space.

These are proposed foundational research problems, not a verified list of recognized open conjectures in the literature. I have checked some of their mathematical precedents, but not established the novelty or unresolved status of every formulation. Several also depend on a satisfactory resolution of Problem 1: without a sufficiently restrictive notion of admissible geometry, universal representation theorems risk being satisfied by mathematically uninteresting encodings.

"""
I got this response back from a researcher. What do you think it tells us? And what does it mean for the project overall?

"""
There is a precise obstruction here, but it does not make your requirements mutually inconsistent. The distinction is between:
and
The first can be invariant under equivalence of theories. The second cannot depend only on the equivalence class of the presented theory if it must distinguish geometric composition from an arbitrary encoding of that composition.
I cannot establish the requested characterization covering all the listed calculi. What follows establishes that obstruction, calculates the essential image, fibres, and adjoints of a precise presentation functor, and identifies where that construction falls short of your requirement concerning arbitrary graph encodings.
1. The exact obstruction to presentation independence
Let
interpret presentations as theories, and fix a notion � of equivalence of theories. Suppose � means that a presentation � satisfies the intended geometric criterion.
Proposition 1: descent of a presentation predicate
There exists an equivalence-invariant predicate � on theories satisfying
for every presentation � if and only if
Proof. If �, equivalence invariance of � gives (1). Conversely, if (1) holds, define �, for � in the essential image of �, using any presentation whose interpretation is equivalent to �. Condition (1) makes that definition independent of the choice. ∎
This elementary observation has a concrete consequence even for free symmetric monoidal categories.
Two calculi for the same symmetric monoidal theory
Consider the permutation category �:
Tensor on objects is addition; tensor on permutations is block sum. This is the free symmetric monoidal category on one generating object and no generating nonstructural arrows. Its graphical calculus uses wire matchings. More generally, symmetric monoidal coherence identifies equality in the free calculus with isomorphism of the corresponding typed diagrams. �
arxiv.org
Now compare two presentations.
Wire presentation. A permutation � is a matching between � input ports and � output ports. Composition identifies corresponding boundary ports and traces the resulting wires. Tensor takes disjoint unions, with the prescribed boundary order.
Serialized presentation. Encode � by a labelled path spelling the list
Equip these paths with operations defined by
and
Decoding is an isomorphism of symmetric monoidal categories. Nevertheless, composition in the serialized presentation is not path concatenation: concatenating two paths of length � gives length �, whereas the code of their composite has length �.
Consequently:
Any criterion accepting the wire presentation and rejecting the serialized presentation cannot be recovered solely from the interpreted symmetric monoidal category.
It can distinguish them by retaining the relation between graph incidence and composition.
What remains invariant
Define instead
This is automatically invariant under equivalence, whether or not � satisfies (1).
Thus your requirements are compatible if:
equivalence invariance concerns existence of an admissible presentation;
the distinction between geometry and arbitrary encoding concerns individual presentations.
Indeed, once � and � have been defined, the essential image of � is equivalence-saturated by definition. The substantive work is specifying admissible presentations and translations.
2. Native gluing and local rewriting do not suffice
A possible response to the preceding example is to require that composition be actual gluing and that equations be generated by local transformations. That excludes the particular path serialization above. It does not exclude all presentations assembled from semantic operation tables.
Proposition 2: every small category has a local path presentation
For a small category �, introduce one directed edge
for every arrow � of �. Expressions are composable paths. Composition is path concatenation.
Use the reductions
where � denotes traversal of � followed by �.
These reductions terminate because each strictly decreases path length. An irreducible path is either empty or a single nonidentity edge. Evaluation is preserved by every reduction, and determines the irreducible path uniquely:
Therefore the quotient path category is isomorphic to �, and the reductions are confluent. For finite �, both the generating graph and the rule set are finite. ∎
This presentation has genuine boundary gluing, rules inspecting at most two adjacent edges, and terminating normalization. Its rules nevertheless record the entire composition table.
If such a presentation is supposed to be rejected, then gluing, locality, soundness, completeness, and normalization do not jointly provide the required criterion. Something further must constrain the permitted generators, equations, or their relation to the theory.
This is a limitation of those proposed criteria. It is not a proof that every category must count as diagrammatic.
3. A complete calculation of a presentation functor
There is a precise construction answering your questions about essential images, fibres, adjoints, and universal presentations after fixing an algebraic doctrine. It also demonstrates why those answers alone do not characterize geometry.
Fix a set � of sorts and a finitary many-sorted equational theory. Write
for its free-algebra and underlying-set adjunction.
Here � can itself be a category of mathematical theories. For example, PROPs form a many-sorted algebraic category, with sort � for arrows �, composition and tensor as typed operations, and identities and symmetries as constants. Baez–Coya–Rebro prove the corresponding monadicity and presentation theorem. �
math.ucr.edu
3.1 Presentations and translations
Define � as follows.
A presentation is a pair
where � is an �-sorted family of generators and � is an algebra congruence on �.
A morphism
is a sorted function � such that
Thus translations send generators to generators and preserve equations up to deductive consequence.
Define
Using a congruence records all consequences of the equations. Starting with a set of generating equations and taking its generated congruence gives the same construction.
3.2 Essential image and right adjoint
For �, let
evaluate each generator named � as �. Put
Then
Proof. A presentation morphism � is exactly a sorted function � whose free extension
identifies every pair in �. By the quotient universal property, these are exactly the algebra homomorphisms �. Hence
naturally.
The evaluation � is surjective in every sort because each � has its own generator. Quotienting by its kernel therefore gives �. ∎
Consequently:
the essential image is all of �;
� is fully faithful;
every � has a universal presentation in the terminal direction.
The corresponding standard-presentation adjunction for monoids is stated explicitly by Henry–Mimram; the proof above gives the many-sorted version with the specified translations. �
lix.polytechnique.fr
This universal presentation names every element and records every true equation. Its existence establishes no distinction between geometric syntax and arbitrary encodings.
3.3 The fibres classify generating families
To make the fibre invariant under quotient conventions, use marked presentations:
A morphism � must satisfy
Define � to have:
generating families �, meaning that � is surjective in every sort;
morphisms � given by sorted functions � satisfying �.
Then
Proof. A marked presentation gives the family assigning each generator its value in �. Its free extension is surjective, and its kernel is exactly the presentation congruence.
Conversely, a generating family � gives
with its induced isomorphism to �. Equation (7) becomes exactly �. ∎
This gives an explicit fibre characterization, rather than only a description of its members.
3.4 Terminal and initial presentations
The family
is terminal in �. It corresponds to �.
An initial presentation exists if and only if � is generated by closed terms, equivalently if the canonical homomorphism
is surjective in every sort.
Proof. If (9) is surjective, the empty generating family is initial.
Otherwise every generating family � has at least one nonempty sort. Define another generating family by
There are two distinct morphisms from � to �:
Thus no generating family can be initial. ∎
So, with these translations, a universal terminal presentation exists, while a universal initial presentation fails whenever nonconstant generators are necessary.
3.5 Existence of a further left adjoint
The same calculation determines whether
exists:
For necessity, suppose �. Then
This identifies the unit � as an isomorphism. The adjunction therefore makes � an initial marked presentation of �, so the preceding criterion applies.
Conversely, if every � is surjective, set
The unique map from the empty generator family defines � precisely when the canonical � factors through �. That factorization is unique and is exactly a homomorphism �. This proves the adjunction.
For PROP presentations, the left adjoint does not exist: the free PROP on a nonstructural generator has arrows that cannot be generated from identity and symmetry constants alone.
3.6 Changing translations changes the answer
Suppose instead that a translation may send each source generator to an arbitrary target term, with target terms identified modulo the target equations.
Then specifying � is exactly specifying a homomorphism
The resulting presentation functor is fully faithful and essentially surjective, hence an equivalence.
Therefore the two translation conventions give different results:
Translations
Result
Generators map to generators
Fibres classify generating families; terminal presentations exist; initial presentations satisfy criterion (9).
Generators map to terms modulo equations
The presentation category is equivalent to the category of interpreted theories.
The category of translations is essential to your question. It determines how much presentation structure survives.
4. What the established graphical theorems retain
The requested examples already have rigorous presentation theorems, but each theorem specifies additional structure.
Calculus
Established result and retained structure
Symmetric monoidal string diagrams
The free calculus is characterized using typed input/output ports, graph incidence, tensor, composition, and symmetry. Equality is isomorphism of the corresponding diagrams. It is not arbitrary planar isotopy with crossings ignored. �
arxiv.org
Existential graphs
Brady–Trimble’s manuscript reformulates Peirce’s Beta and proves that its diagram calculus, modulo deformation and surgery, is isomorphic to the relation category of a free categorical predicate theory. Its structure includes quantification and negation, beyond bare graph incidence. A separate modern calculus of first-order diagrams has a soundness-and-completeness theorem for relational interpretations. �
ncatlab.org +1
Multiplicative proof nets
Lamarche–Straßburger construct the free �-autonomous category, including multiplicative units. Their theorem uses specified proof-net correctness conditions and an equivalence relation on nets; arbitrary labelled graphs do not define its arrows. �
lix.polytechnique.fr
Gray surface diagrams
Hummon constructs the free Gray-category on a Gray-computad using a specified surface calculus and its permitted evolutions. This establishes a particular three-dimensional categorical case. �
escholarship.org
These results justify particular diagrammatic languages. They do not, by themselves, select a common criterion distinguishing all such languages from every unwanted graph encoding.
The equivalences used also matter. For example, the same category � admits the symmetric monoidal structures
They are identical as underlying categories but are not symmetrically monoidally equivalent. Any equivalence of the underlying categories preserves terminal sets. A strong monoidal equivalence between these two structures would instead have to send the terminal singleton—the first tensor unit—to the empty set—the second tensor unit. That is impossible.
Thus an underlying category cannot determine which boundary-combination operation its diagrams should express.
A prospective unified theory needs to retain enough data to specify at least:
boundary types and incidence relations;
admissible gluing or substitution operations;
transformations treated as equality;
directed deductions and any higher equalities between deductions.
This list is additional structure to investigate, not a proved necessary-and-sufficient characterization. Proposition 2 shows why even a specification of gluing and local transformations needs further constraints if semantic-table presentations are to be excluded.
5. A relative intrinsic characterization is available
There is an established theorem close to the structural part of your request: the nerve theorem for monads with arities.
Fix a category �, a small dense category of arities �, and a monad � satisfying the monad-with-arities condition. Let � be the full category of free �-algebras on those arities, and let
be the restricted free-algebra functor. The algebraic nerve
is fully faithful, with exact essential-image criterion
Here �. Berger–Melliès–Weber prove this theorem. Their examples include ordinary algebraic theories, categories using path arities, and higher categorical structures using globular arities. �
arxiv.org
Equation (11) gives an intrinsic characterization relative to specified arities. It is an essential-image theorem for �, not yet for the � in your question. Its applicability to ordinary algebraic theories also means that satisfying such a nerve theorem cannot itself be the desired distinction.
The remaining step would be to characterize which arities, gluing operations, and translations count as geometric—and prove that this choice has the requested coverage and excludes the specified encodings.
6. What is settled, and what is not
The following conclusions have been established above.
Presentation-level geometry cannot descend through semantic equivalence when equivalent presentations must receive different judgments. Proposition 1 gives the exact necessary and sufficient condition for descent; the permutation example exhibits its failure.
Existence of a geometric presentation can remain equivalence-invariant. This is compatible with rejecting another presentation of the same theory. Your requirements need not abandon equivalence invariance; they must distinguish these two predicates.
Universal presentations can exist without characterizing geometry. The terminal presentation � names all elements and records all equalities. Its universality is exact, but supplies no criterion separating geometric structure from encoding.
Adjoints do not supply an effective procedure by themselves. For example, an algorithm deciding membership in � would decide equality of arbitrary terms in �. The construction of the adjunction proves no such algorithm.
What remains unproved is the central positive characterization: a single admissibility criterion, with a specified notion of translation, covering the requested calculi and rejecting the intended arbitrary encodings. The obstruction does not prove that such a criterion cannot exist. It proves that the distinction cannot be recovered solely from the equivalence class of the interpreted theory.
"""
"""

The distinction is clear. I incorrectly treated the foundational research as a means of facilitating game development, rather than as the project itself.

The existing game teaches Euclid's *Elements*. Diagrammatic maximalism is an independent mathematical research programme whose results may inform a sequel. The existing game's development, implementation and curriculum are outside the scope of this investigation.

The standards for this research programme should therefore be:

- **Resolve foundational ambiguity.** Identify mathematical questions whose resolution determines what diagrammatic maximalism should entail.
- **Seek general results.** Prioritize characterization theorems, representation theorems, classification theorems, constructive procedures and impossibility results over individual examples.
- **Pursue unresolved problems.** A difficult open problem is a research target, not a justification for bypassing it.
- **Distinguish resolution from reformulation.** Recasting an unresolved problem in a different mathematical framework does not constitute solving it.
- **Treat negative results constructively.** An impossibility theorem should establish precisely which requirements are incompatible and inform the formulation of a stronger, viable alternative.
- **Maintain mathematical rigor.** Neither practical usefulness nor intuitive plausibility substitutes for a proved result.

Under these standards, the researcher's response constitutes partial progress. It eliminates certain candidate characterizations of diagrammaticity but leaves the central characterization problem unresolved. My subsequent suggestion to proceed without resolving it was irrelevant to the project's purpose.

Going forward, the criterion for evaluating research directions is how much they advance a rigorous, general understanding of **diagrammatic maximalism itself**, not whether they facilitate the production of educational software.
