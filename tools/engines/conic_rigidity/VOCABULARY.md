# Vocabulary and diagram semantics

| Term | Exact meaning in this package |
|---|---|
| Rational | A reduced fraction of two integers, with nonzero positive denominator. Python uses Fraction and JavaScript uses BigInt numerator/denominator pairs. |
| Squared-distance matrix D | Symmetric nonnegative rational matrix with Dii=0. It need not be Euclidean. Its entry is a squared distance, not a distance. |
| Centered Gram matrix G | -JDJ/2, with J=I-11ᵀ/n. Indices name labelled vertices. G1=0. |
| Embedding | Coordinates whose squared pairwise distances are D. The certificate writes G=W diag(q) Wᵀ; real coordinates are Wij sqrt(qj). |
| Congruence | A↦TATᵀ with invertible T. It preserves inertia; it does not preserve eigenvalues. |
| Inertia | Ordered triple (positive,negative,zero) counting eigenvalues with multiplicity. |
| LDL pivot | A scalar or 2-by-2 block in a congruence factorization. A pivot is not an eigenvalue. |
| Face dimension in the explorer | The matrix order r of the reduced PSD cone S⁺ʳ. Its dimension as a real vector space is r(r+1)/2. |
| Face basis U | A full-column-rank matrix. The face is {UZUᵀ:Z⪰0}. |
| Exposing certificate | A linear combination Y=ΣyiUᵀBiU⪰0, with yᵀb=0, forcing feasible Z to satisfy im Z⊆ker Y. |
| Terminal certificate | The same combination with yᵀb<0; Y may equal zero. |
| Strong infeasibility | Positive distance between an affine matrix subspace and the PSD cone. A strict separating PSD matrix proves it. |
| Weak infeasibility | Empty intersection and zero distance. This package requires an infeasibility chain plus an exact symbolic PSD approximation curve. |
| Search exhaustion | No certificate found in the finite rational search. It proves neither feasibility nor infeasibility. |
| Framework | A labelled simple graph with distinct rational vertex positions affinely spanning R² or R³. Edges impose fixed squared lengths. |
| Equivalent frameworks | Same graph and equal squared lengths on every edge. |
| Congruent frameworks | Equal squared distances on every pair of labelled vertices; equivalently related by a Euclidean isometry after embedding into a common dimension. |
| Infinitesimal flex | A vector u in ker R(p). A nontrivial flex here is orthogonal to all evaluated translations and rotations and is nonzero. |
| Finite flex | A continuous noncongruent family preserving every edge length. A nontrivial infinitesimal flex alone does not prove such a family exists. |
| Self-stress | Edge weights ω satisfying R(p)ᵀω=0. |
| Stress matrix Ω | Ωij=-ωij on edges, zero on nonedges, Ωii=Σjωij. Thus Ω1=0 and equilibrium is ΩP=0. |
| Stress signs | Positive weight is called tension; negative is compression. This is a bar-framework sign convention, not a cable/strut feasibility assertion. |
| No conic at infinity | The only symmetric Q with (pi-pj)ᵀQ(pi-pj)=0 on every edge is Q=0. Tested by rational rank. |
| Universal rigidity certified | PSD equilibrium stress has rank n-d-1 and the no-conic condition holds. False means the submitted stress fails this sufficient criterion; it is not a proof of non-rigidity. |
| Laman predicate | Exactly 2n-3 edges and every vertex subset of size k≥2 induces at most 2k-3 edges. It characterizes generic minimal planar rigidity, not rank at every placement. |

## Declared native operations and warranted claims

The structural model precedes the SVG rendering. Vertex labels, edge incidence, rational coordinates, affine pencils, equality constraints and certificate identities determine every claim. Camera projection, screen length, color and accidental crossings do not change the mathematical input.

For a coordinate-defined Euclidean configuration, symmetry and nonnegativity of squared distance follow from the norm formula on every admissible state. For G=W diag(q) Wᵀ with qj>0, PSD follows from a sum of squares for every W. These parameterizations exclude the corresponding illegal states by construction. The source-binding identities D_ij=Gii+Gjj-2Gij and G=-JDJ/2 remain exact verifier obligations when an independently supplied D is fixed. The factorization is redundant under changes of coordinates; no bijection between raw factor records and Euclidean congruence classes is claimed.

For a face parameterization UZUᵀ with Z⪰0, membership in that face follows automatically. The exposing equations, complete kernel basis and retained affine right-hand sides are separately checked obligations. Compression of A(x) alone is not a legal facial-reduction gesture.

The four-bar control uses a rational parameterization of the unit circle, so all four bar lengths are invariant under that declared gesture. A vertex poke changes the framework and recomputes its invariants. A flip selects a separate certified equal-length realization. An infinitesimal-displacement control draws p+εu and explicitly reports bar-length changes; it does not assert a finite flex.

PSD signs, ranks, equilibrium and exact spectra displayed in HTML are consequences of rational calculations tied to the selected input. The signs on a plot alone cannot certify a source matrix. Facial-reduction panels are linked views of checked equalities, not a claim that generic SVG placement enforces semidefinite feasibility. This is the distinction required by the pinned project framework and Q56's native-interface analysis.

## Precision boundary

The checker has no floating-point constants or sibling imports. Browser BigInt arithmetic establishes the displayed rational invariants. Pixel positions and optional approximate eigenvalue positions are presentation quantities. Exact characteristic polynomials and inertia remain available even when eigenvalues are irrational. No claim about human reading time, usability, or perceptual superiority follows from the tests.
