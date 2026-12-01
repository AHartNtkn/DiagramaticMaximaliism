# Q64 mathematical and visual vocabulary

[SCHEMA.md](SCHEMA.md) specifies the wire format. [PROOFS.md](PROOFS.md) proves the meanings below. Identifiers name entries within finite enumerations. A group operation, matrix shape, selected basis, normalization, weight or cross-reference is input structure. Subject names supplied in [FIXTURES.md](FIXTURES.md) help a reader decode the controls and have no role in inference.

## Mathematical relations

| Term | Exact meaning |
|---|---|
| Incidence Galois connection | For left subset A and right subset B, all their pairs are incident iff A is included in the common left neighbors of B, equivalently B is included in the common right neighbors of A. Both derivations reverse inclusion. |
| Formal concept | A pair (A,B) in which each subset is precisely all common neighbors of the other. A is its extent and B its intent. The formal concepts are ordered by extent inclusion, equivalently reverse intent inclusion. |
| Closure / cover | Closure is two successive derivations. A cover is strict inclusion of closed extents with no strictly intermediate closed extent. Swapping extent and intent reverses every cover. |
| Fixed space / pointwise stabilizer | The common kernel of the matrices A_h−I. The pointwise stabilizer of a subspace consists of group elements fixing every basis vector of that subspace. |
| Setwise stabilizer / normal / characteristic | The setwise stabilizer sends a subset or subspace onto itself. A normal subgroup is setwise fixed by every inner automorphism. A characteristic subgroup is setwise fixed by every abstract automorphism of its group. Normality of a fixed field over the base uses the proved Galois hypotheses. |
| Intrinsic under a symmetry group | The truth of a predicate is invariant under all indicated symmetries, or a selected subspace, subgroup or subset is setwise fixed by them. These two assertions have different types. |
| Conjugate orbit / orbit polynomial | The subgroup orbit consists of all gHg⁻¹. A root orbit under H gives the product of T−r over the distinct roots r in that orbit. In the validated splitting field its coefficients belong to the fixed field. |
| Hermitian pairing | ⟨x,y⟩=Σ_j w_j x_j overline(y_j), with positive real rational weights. It is linear in x. The raw row matrix X has weighted row Gram X W X* and unweighted column Gram X*X. |
| Orthogonal projection | In an orthonormal row system, the part of x in the selected row span is Σ_i ⟨x,v_i⟩ v_i over selected rows. Its subtraction leaves a perpendicular residual. A full orthonormal basis gives exact reconstruction. |
| Character and multiplicity | A character is the trace of a group action by linear isomorphisms. In a complete orthonormal system of proved characters, the projected coefficient of a genuine character is the multiplicity of that irreducible. A group-algebra central idempotent acts as the isotypic projector on a supplied module. |
| Adjoint / induction / restriction | The reverse of a linear map M is its unique weighted adjoint, W_source⁻¹ M* W_target. A validated subgroup embedding and its class-fusion pullback identify M as restriction and the adjoint as induction. |
| Specialization preorder | x≤y iff every open neighborhood of x includes y. Opens are upper subsets in this orientation. Quotienting by x≤y and y≤x makes the order antisymmetric. Complement exchanges opens and closed subsets. |
| Continuity / quotient map | A map is continuous iff each target open has open inverse image. A surjection defines a quotient map precisely when its target opens are exactly the sets with open inverse image. |
| Synchronization | User selection or verified edit determines the other pane by the displayed exact mathematical map. Recomputing after an edit is distinct from proving a quotient commutes with an earlier derivation. |

## Gram, selection and edit conventions

Exact cyclotomic coefficients are lists in increasing powers of the specified primitive root. The field embedding fixes which conjugation is used, and rational lists compare entrywise. In a valid character system the coefficient of target row j in the restriction of source row i is ⟨Mv_i,u_j⟩. Reversing the direction conjugates that coefficient. Integer multiplicities in the disclosed controls are real.

A selected subgroup determines a fixed field via a rational kernel. Selecting that fixed field recovers its pointwise stabilizer. Symmetry links use its setwise stabilizer. These operations have different outputs at a nonnormal subgroup. In the topology pane, an open selects its complement and its inverse image along the supplied map. The finite incidence closure in the point/open relation is upward closure, whereas topological closure is downward closure. Duplicate column supports remain distinct attributes for concept analysis. This implementation recognizes a topology only for a full extensional enumeration of its opens, without duplicate supports.

## Native grammar and source binding

A native grammar fixes its allowable states, how a state decodes, and which read is available directly. **A** means every allowable native state obeys the law and all the stated legal cases are expressible. **L** means validity additionally needs the grammar's local enforcement rules. **E** means an external verifier or calculation is required. **U** means the grammar does not support the claim. The ledger below has no law assigned L. The source_binding column always has E because taking an arbitrary raw input to the specified grammar requires verification. The classification fixes the grammar and target law, following the [Q56 review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q56.md).

| grammar | law | tier | source_binding | proof | counterexample |
|---|---|---|---|---|---|
| relation_polarity | closure_and_antitone_duality | A | E | P1 | null |
| permutation_simplex | invariant_subset_equals_fixed_vector | A | E | P2 | null |
| orthogonal_coordinates | projection_and_pythagoras | A | E | P3 | null |
| weighted_adjoint | inner_product_adjointness | A | E | P4 | null |
| upper_sets | continuity_equals_monotonicity | A | E | P5 | null |
| reflection_stencil | equality_equals_reflection | A | E | P6 | null |
| enclosure_columns | inclusion_equals_enclosure | A | E | P6 | null |
| raw_pairing | source_orthogonality | E | E | P3 | {"matrix":[[1,1],[0,1]],"weights":[1,1]} |
| fixed_planar_projection | full_metric_fidelity_above_dimension_two | U | E | P7 | {"vectors":[[0,0,0],[0,0,1]],"projection":[[1,0,0],[0,1,0]]} |
| rendered_gallery | human_immediacy | U | E | P8 | null |

The relation grammar permits arbitrary incidences and decodes only actual derivations. The permutation simplex permits subsets of a vertex basis and permutations acting by those same coordinates. The orthogonal-coordinate grammar permits orthonormal axes, coefficient selection and perpendicular residual. The adjoint grammar permits one matrix and positive diagonal metrics and derives its reverse. The upper-set grammar permits finite preorders, their full upper-set families and point maps. The two stencils have the marks and rules below. A raw pairing permits arbitrary numeric values, so external verification decides which satisfy orthogonality. The fixed planar projection drops coordinates after the displayed two. The rendered gallery makes no behavioral measurement.

## Tasks, scenes and six-coordinate Pareto comparison

Normality yields an equality task between membership of x and of gxg⁻¹, for every (g,x). Row orthogonality yields equality between every exact row-Gram coefficient and the corresponding identity coefficient, flattening all scalar basis coordinates. Continuity yields subset inclusion between the Boolean strings for x≤y and f(x)≤f(y). In each case the two lists a,b have length n. Only the subset task restricts its inputs to bits.

| Layout | Native read | Marks and attached scalars | Sequential | Parallel | Derived-answer cells |
|---|---|---|---:|---:|---:|
| summary | scalar | One point (0,2i) with value a_i−b_i for equality or 1[a_i>b_i] for inclusion | n | n | n |
| paired | scalar | Two points (0,2i),(2,2i) with values a_i,b_i respectively | 2n | 2n | 0 |
| spatial, equality | reflection | Choose c one greater than the maximum absolute value of every entry of a and b. Draw (−c−a_i,2i),(c+b_i,2i), with fixed reflection axis x=0 | 2n | 1 | 0 |
| spatial, subset | enclosure | Point (2i,a_i) and closed rectangle [2i−1/2,2i+1/2]×[−1,b_i] | 2n | 1 | 0 |

There are three scenes per task. The task kind determines which spatial row applies. Rows index i from 0. Spatial values are empty. Equality coordinates preserve each difference b_i−a_i and the equality predicate; the original two scalar lists remain in the certified task. They cannot in general be reconstructed from the bare points: for n=1, a=b=0 and a=b=−1 both give points (−1,0),(1,0). Coverage here says every scalar pair has a drawing, not that bare drawings are in bijection with scalar pairs. The subset scene directly records its Boolean point/rectangle ordinates. Summary and paired have no rectangles. For n=0 every scene has no marks or values and all six numeric coordinates are zero. The empty universal task is true.

The sequential count uses individual scalar site reads in the worst case for the independent n-row family. The parallel count admits the declared native primitive, with scalar reads still available. The two scalar layouts admit no whole-scene native call. Spatial admits one fixed whole-point-set reflection test or whole-union enclosure test. These geometric predicates inspect marks and do not take the domain task's answer as an argument. Source checks and the arithmetic that derives the task strings precede the readings. Single fixture answers and families constrained by group or topology laws do not inherit independent-family lower bounds. [Proof P6](PROOFS.md).

The marks count includes all points and rectangles. Area equals (max_x−min_x+1)(max_y−min_y+1) for their exact bounding coordinates, including rectangle corners. Crossings count proper crossings of declared stroke segments. This vocabulary declares no stroke segments, hence each scene has zero by this convention. The measure omits boundaries of filled rectangles and does not measure clutter. Derived-answer cells count stored derived per-index comparisons. Geometry can still require source computations even when this count is zero.

The frontier retains every layout attaining a nondominated vector (sequential, parallel, marks, area, crossings, derived_answer_cells) among the three scenes. All six coordinates are minimized. A competitor dominates exactly if it is at most the other in all six coordinates and strictly smaller in one. Ties survive, and output names are sorted only for serialization. No coefficients combine these objectives into a scalar. Exact rational bounds and integer marks make this certificate reproducible. See the pinned [Q58 spatial-quality review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q58.md).

## Display fidelity

A visible normality orbit or reflection communicates its declared symmetry test. A visible projection shows coefficients relative to the selected orthonormal rows. When only two real axes are displayed, distance in the whole space requires the remaining coordinates or their residual norm. Reindexing may change the printed order, the representative basis and the marks' coordinates. Transport preserves the semantic subspace, incidence, predicate and represented data. A geometric call count measures the specified algorithmic interface. Human perception and timing require separate empirical evidence. [Proofs P6–P8](PROOFS.md).
