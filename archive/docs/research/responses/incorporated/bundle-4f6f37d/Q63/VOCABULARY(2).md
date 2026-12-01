# Q63 vocabulary and conventions

The notation below names exact relations. The formal results are proved in `PROOFS.md`; the JSON fields are specified in `SCHEMA.md`.

| Term | Exact meaning |
|---|---|
| Semantic value | An element of a declared set S, with a declared equality. For braids this is equality in fixed-n B_n; for abstract graphs it is the labeled adjacency relation, with relabeling transported explicitly; for incidence it is the bipartite point–block relation. |
| Drawing | An element x of a declared set D of valid geometric or combinatorial data. |
| Decoder | A function d:D→S. A raw intersection is not a decoded vertex unless the decoder says so. |
| Semantic edit sensitivity | For a specified valid edit e:x→y, the truth value d(x)≠d(y). This belongs to the edit, not to an unqualified mark. |
| Invalid edit | A proposed edit whose target is outside D. It has no sensitivity verdict. |
| Contract violation | Failure of a specified operation/law interface. This is distinct from a change in the decoded value of one drawing. |
| Feature count b | A specified map D→N, such as number of unmarked transverse primitive-pair intersections. It need not be invariant under ambient isotopy. |
| Decoding fiber | The inverse image d⁻¹(s). An empty fiber is a realizability failure, not a drawing with a positive burden. |
| Fiber minimum μ(s) | min{b(y):d(y)=s}, defined only for a nonempty fiber. |
| Legal-move relation R | A specified relation on D preserving d. It can include redraws or constrained deformations beyond ambient isotopy. |
| Reach_R(x) | States reachable from x by a finite sequence of R moves, including the empty sequence. |
| Sector minimum ν_R(x) | min{b(y):y∈Reach_R(x)}. For reversible moves it is constant on every move-connected class. |
| Sector gap | ν_R(x)−μ(d(x)). A positive gap diagnoses restricted reachability, not a global medium obstruction. |
| Removable excess | b(x)−ν_R(x), an exact count when both quantities are proved. No canonical subset of individual crossings is asserted. |
| Incidental geometric datum | A datum erased by the declared decoder/forgetful map. A crossing in an abstract graph drawing is such a datum; a braid crossing sign is not erased by the braid decoder. |
| Forced incidental burden | Positive fiber minimum for an incidental geometric count, with a nonempty fiber and a proved lower bound attaining an upper witness. |
| Native ambient transformations G | The declared action used for absorption and symmetry. Plane homeomorphisms, Euclidean isometries, and spatial braid isotopies are different contracts. |
| Ambient isotopy | A continuous family of ambient homeomorphisms beginning at the identity. It preserves the intersection incidence of an immersed drawing. |
| Layout deformation | A continuous path of valid drawing data. It may change unmarked crossing/tangency incidence and need not arise from one ambient homeomorphism of the entire drawing. |
| Redraw | Replacement by another valid drawing of the same semantic value. K4’s one-crossing-to-zero-crossing example uses this legal-move contract. |
| A / L / E / U | Q56’s relative law-package tiers: native ambient absorption; local rule support; external support; unsupported under the declared interface. External invariant computations are evaluator packages, not additional defining laws. |
| Universal cue | A cue true throughout the declared Q58 comparison family. This does not itself establish a semantic theorem. |
| Discriminative cue | A nonuniversal true cue that belongs to an inclusion-minimal certificate for the specified task at the selected state. |
| Incidental cue | A nonuniversal true cue outside every inclusion-minimal task certificate. False cues are reported as `NotTrue`. |
| Warrant bridge | A proved implication p(D(I,λ))⇒F(I) over a declared family. Rendering conventions alone are insufficient. |
| Scalar reader call | One read from the fixed numeric-coordinate/coefficient catalogue. No semantic identifiers or stored answers are readable. |
| Spatial reader call | One declared domain-independent predicate, here point-on-selected-support or connectivity of a selected star plus a selected mark. Selector/preparation contracts are explicit. |
| Exact reader cost | Optimal worst-case adaptive call depth over the specified finite workload. It is not a duration or a human-performance measurement. |
| Marked-point incidence | A labeled point is incident with a named primitive iff its exact coordinates lie on that primitive’s support. Unmarked intersections create no additional decoded points. |
| Segment support | The full affine line through two distinct stored endpoints. The displayed segment must additionally span all incident marked points. |
| Circle | x²+y²+ux+vy+w=0 with exact coefficients and strictly positive radius squared. It is not a projective pseudoline. |
| Curved support count | Number of named incidence primitives declared as circles. This is not integrated curvature, the number of graph bends, or a claim about topological straightness. |
| Crossing count in incidence | Number of unmarked transverse primitive-pair intersections. Pair events and distinct geometric locations are different definitions; the supplied Fano events have distinct locations. Tangencies are reported separately. |
| Graph planarization | Replace each declared crossing of two original edges by a new four-valent vertex used only to certify the drawing. Alternating half-edge pairing recovers the two original edges. |
| Rotation system | One cyclic order of neighbors at each graph vertex. Face cycles of the dart permutation determine a cellular orientable-surface embedding. |
| Surface atlas | Polygon copies of the face boundaries, with equal edge labels glued in opposite directions. Repeated labels denote identified vertices/edges, not additional semantic vertices/edges. |
| Genus | The orientable closed-surface integer g determined by χ=2−2g. Nonorientable genus is not used. |
| Graph crossing minimum | Minimum over good topological plane drawings; the rational witnesses may bend at crossing sites. It is not the rectilinear crossing number or a minimum-bend theorem. |
| Aut_vis(V) | Semantic permutations induced by the declared ambient transformations preserving the drawing. Its ambient group is always named. |
| Typed automorphism | A graph permutation preserving point/line vertex colors. Point–line dualities are excluded from the Fano point-automorphism group. |
| Primitive-colored stabilizer | Incidence automorphisms preserving which block uses a circle. It is an upper constraint, not automatically a geometric symmetry group. |
| Pareto dominance | Componentwise cost inequality, inclusion of absorbed-law sets, and inclusion of actual semantic symmetry subgroups, with at least one strict improvement. Equal group orders do not imply subgroup inclusion. |
| Exact finite-catalogue frontier | Nondominated candidates in the submitted, verified catalogue. It is not an enumeration of every possible drawing in every medium. |
| UNKNOWN | The implemented search/proof vocabulary did not decide the requested claim. It does not mean impossible, false, or positive burden. |
| Isolated checker | `checker.py` executes with `python3 -I` using only standard-library modules and the explicit certificate input. It imports no producer or sibling module. |
| Freeze | SHA-256 commitment to the executable/tests/training/schema/proof bytes before a held-out input is supplied. It proves subsequent byte integrity relative to the recorded digest, not an external timestamp or absence of all prior mathematical knowledge. |
