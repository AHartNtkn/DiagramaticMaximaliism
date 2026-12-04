# Choose a witness that agrees across a subject

Every vertex in a graph can be marked. Which mark could you give to someone who only knows the graph up to renaming? Likewise, every point of a plane field admits a unit arrow. Which arrows could you show while someone moves continuously over the surface? The two inputs have different meanings. On the classes below, both give integer compatibility equations. A solution decodes to a native selection. A contradiction identifies the requirement the drawing must relax.

Use Python with SymPy 1.14 or a compatible release providing Smith normal decomposition. Run these commands from the repository root with fresh output directories.

## Compare renamed selections

```sh
python3 tools/dm.py run compatible_choices build examples/star.json /tmp/choice-star
python3 tools/dm.py check compatible_choices examples/star.json /tmp/choice-star
python3 tools/dm.py run compatible_choices build examples/complete-graph.json /tmp/choice-complete
```

Open the generated `diagram.html`. In the star, expand a renaming that exchanges two leaves. Their individual marks move while **ash**, the center, remains fixed. In the complete graph on the same four vertices every vertex can move. The diagram then offers the four vertices as one invariant set. The common integer obstruction has order two in this example. A two-vertex answer would still break a symmetry. [Star source](examples/star.json) · [Complete graph](examples/complete-graph.json)

Give a list of token names, named relations with arities and tuple lists, optional rational scores on the tokens, and an ordered list of witness variables. Their formula admits equality, disequality, named relations, rational score comparisons, Boolean operations and finite quantifiers; `true` admits all assignments. Set `compatibility.mode` to `all_renamings` for names that carry no preferred order. For `identity_frame` the source enumeration is retained. Literal token constants in the witness rule carry extra native meaning. The construction enumerates legal tuples, derives native automorphisms, then searches for coordinates on the nonempty tuple set in which the induced action is affine over a prime field. A missing affine chart leaves this joint method inapplicable. Direct intersection of fixed-tuple sets remains available for a general finite action.

Each comparison in the recognized chart gives equations for a fixed tuple. Their integer solutions give **all** fixed tuples in the original names. Multiple such tuples leave a choice to the designer. When none exist, each automorphism orbit is a stable plural answer and a smallest orbit gives the smallest nonempty invariant set. Returning that set changes what the reader gets when asking for one individual.

## Inspect an arrow and its obstruction

```sh
python3 tools/dm.py run compatible_choices build examples/prescribed-disk.json /tmp/choice-disk
python3 tools/dm.py run compatible_choices read examples/prescribed-disk.json /tmp/choice-disk --face 0 --weights 2/7 1/7 4/7
python3 tools/dm.py run compatible_choices build examples/released-disk.json /tmp/choice-free
python3 tools/dm.py check compatible_choices examples/released-disk.json /tmp/choice-free
```

Both disks have the same tilted plane at every point. The prescribed boundary arrow turns twice on the first edge. With every edge prescribed, the disk cannot carry a continuous unit arrow agreeing with its boundary. The calculation identifies winding 2 on its face. The repaired rule agrees with the given boundary and omits the face center. At that center request a separate local choice with `--weights 1/3 1/3 1/3 --local`. Releasing one edge lets two turns there cancel the winding. The recovered global arrow and the checked relative obstruction both refer to the original three coordinates. [Fixed boundary](examples/prescribed-disk.json) · [Released edge](examples/released-disk.json)

Give an orientable triangulated surface as `triangles` indexing `normals`. Each rational vertex normal extends affinely over incident triangles and must remain nonzero. Unit witnesses are perpendicular to the normal. Optional `fixed_vertices` and `fixed_edges` prescribe directions. An edge is keyed by its increasing indices. Each rational polynomial path piece gives its interval and the three raw vector coordinates in ascending powers of the edge parameter. Normalization supplies a unit vector. The reader uses barycentric coordinates in the **oriented vertex order returned for the face**. Its symbolic expressions evaluate the prescribed or reconstructed continuous arrow; the figure's decimal components are approximations.

The compiler derives local frames, paths on edges and the signed winding around each face. Turning a free edge changes the windings of its incident faces with the signs in the incidence matrix. Solving those integer equations cancels every face winding exactly when a global section exists. On failure the drawing retains all boundary and join data and omits one face center in each sealed region with nonzero total winding. Local center charts additionally permit readings at the omitted points with a different agreement promise.

The native source, rather than an answer table, supplies the comparisons or the plane constraints. The designer supplies what a witness means and which compatibility law to require. Checking recompiles the local data, checks the unimodular matrix transformations and evaluates the native decoder. Canonicalization and affine-chart discovery can be factorial. The explicit matrices are dense. For the finite verdict alone, fixed-point intersection after deriving the action is cheaper. A dual-graph calculation also suffices for this surface class. The shared integer calculation gives a common interpretation of choices and obstructions. The mathematical surface result allows higher-dimensional semialgebraic matrix input; this executable uses the three-coordinate affine normals described here. [Two constructions, proofs and assessment](../../../archive/docs/research/addressed/Q149.md)
