# Q64 — Coupled dualities from opaque finite data

**Request:** Q64-request-01.  
**Context:** the framework and Q55/Q56/Q58 reviews at commit `b228ca4`.  
**Deliverable:** one exact structural synthesizer, an independently written standalone checker, universal proofs, the disclosed controls, a post-freeze control and an offline interactive gallery.

**Verification status:** the mathematical derivations, certificate replays,
renaming/basis/edit/forgery checks, frozen-byte verification and independent
fourth transfer passed. The final unit run executed 42 tests: 41 passed and
one optional real-browser interaction test was skipped. JavaScript calculations
and event synchronization were checked directly; browser visual layout remains
unverified. This qualification is part of the delivered status.

## 1. Resolution and its exact scope

The uniform construction is a **typed structural inference system**. Its inputs
are finite incidence matrices, binary operation tables, permutation actions,
rational multiplication tensors and linear actions, weighted cyclotomic
pairings, and finite maps. Identifiers are opaque. An identifier, filename or
subject name never selects a mathematical inference branch.

The engine applies the same operations to every compatible record:

1. Incidence induces two antitone derivations and their complete closed-set
   lattices.
2. A binary table is tested for the group axioms. A successful test licenses
   subgroup enumeration, conjugation, all abstract automorphisms and normal
   quotients.
3. A rational algebra and action are checked before common kernels are
   interpreted as fixed fields.
4. A positive weighted pairing is tested for row and column orthogonality.
   Trace witnesses and an independently verified group/class interpretation
   establish the stronger irreducible-character claim.
5. A finite set family is tested as the complete family of opens. Only then
   does it license the specialization preorder, closed-family complement and
   continuity/monotonicity comparison.

This resolves the ambiguity in “no domain tags”: identifiers do not encode the
answer, but dimensions, incidence, scalar arithmetic and action links are
necessarily part of the input. An untyped collection of identical bytes cannot
uniquely determine different intended meanings. In particular, a matrix can
describe an arbitrary polarity, a proposed full open family or a proposed
subbasis. The latter two contracts can give different answers on the same
incidence. Likewise, negating the trivial row of an orthonormal character table
preserves both Gram laws while making its value at the identity negative.
Therefore Gram tests alone cannot prove character status. These are explicit
obstructions, proved in P3 and P8, rather than unimplemented semantic guesses.

The formal result is universal over the declared primitive vocabulary. It is
not a claim that the engine discovers every intended mathematical semantics,
that one blind test proves such universality, or that an exact algebraic check
proves a human perceptual advantage. The proofs and executable boundaries are
part of the resolution. See [SCHEMA.md](SCHEMA.md), [VOCABULARY.md](VOCABULARY.md)
and [PROOFS.md](PROOFS.md).

## 2. The mathematical framework

### 2.1 Incidence and closed dual lattices

For any finite relation R ⊆ X×Y define

\[
 A^\uparrow=\{y\in Y:\forall x\in A,\ xRy\},\qquad
 B^\downarrow=\{x\in X:\forall y\in B,\ xRy\}.
\]

Then

\[
 A\subseteq B^\downarrow
 \iff A\times B\subseteq R
 \iff B\subseteq A^\uparrow.
\]

The two derivations reverse inclusion. Their composites are extensive,
monotone and idempotent, and restrict to mutually inverse antitone bijections
between their fixed subsets. A formal concept is the exact pair
(A,A↑) with A=A↑↓. Meets are intersections; joins are closures of unions.
The program enumerates all concepts and all Hasse covers, including those
arising from the empty subset. This is a theorem for every finite binary
relation, not a conclusion fitted to the controls. [P1](PROOFS.md).

The right Hasse pane uses the same concept-pair index and reversed inclusion.
Selecting either closed subset therefore determines the other without a new
choice. Renaming rows and columns transports both derivations because the
quantifiers range over corresponding finite sets.

### 2.2 Symmetry, exact fixed fields and quotient synchronization

For a verified action of G on Qⁿ, define

\[
 V(H)=\bigcap_{h\in H}\ker(A_h-I),\qquad
 T(U)=\{g\in G:A_g u=u\text{ for every }u\in U\}.
\]

Testing a basis of U suffices by linearity. The checker computes the common
kernel independently. Merely testing which named ambient basis vectors are
fixed is insufficient: swapping e₁ and e₂ fixes e₁+e₂ while fixing neither
vector separately.

For the field claim, the checker verifies the rational unit and multiplication
on basis vectors, associativity on basis triples, and multiplicativity of
every supplied matrix. It derives the primitive polynomial from
1,u,…,uⁿ and proves irreducibility by a complete Kronecker interpolation test.
The primitive power basis then identifies the algebra with Q[t]/(p).
Exactly n distinct automorphisms establish that it is a degree-n Galois
extension of Q with the full supplied group.

For this verified field E,

\[
 T(V(H))=H,\quad V(T(K))=K,
 \quad gV(H)=V(gHg^{-1}).
\]

Consequently the full subgroup lattice is antitone to the full intermediate
field lattice, and H is normal exactly when every g preserves V(H) setwise.
This is setwise equality, not pointwise fixation by every element of G.
For a normal N, restriction of automorphisms gives

\[
 G/N\cong\operatorname{Aut}_{\mathbb Q}(V(N)).
\]

Each coset's action is specified exactly by a raw matrix and the certified
fixed-space basis. All representatives agree on that basis. The tests check
every representative and every coset product for all eight normal fixed fields
in the two field controls: 70 ordered quotient products. For a nonnormal H the
applicable quotient is the normalizer quotient N_G(H)/H, not G/H. [P2](PROOFS.md)
and [the quotient tests](test_invariance.py).

Characteristic subgroups use the entire abstract automorphism group of G.
Normal subgroups use only inner automorphisms. The engine enumerates both,
which distinguishes the three normal, noncharacteristic order-two subgroups
of V₄. “Intrinsic” is always relative to the stated symmetry action.

### 2.3 Weighted dual bases, projections and reciprocity

Use a positive rational diagonal W and the linear-first convention

\[
 \langle x,y\rangle_W=\sum_j w_jx_j\overline{y_j}.
\]

If X is the row matrix, weighted row orthogonality is XWX*=I. When X is
square this is equivalent to X*X=W⁻¹. The checker derives the cyclotomic
polynomial Φₘ and performs exact arithmetic in Q[z]/Φₘ, including conjugation
z↦z⁻¹; it does not substitute floating-point complex numbers.

For orthonormal rows χᵢ,

\[
 c_i=\langle v,\chi_i\rangle_W,\qquad
 P_Iv=\sum_{i\in I}c_i\chi_i,
 \quad
 \|v\|^2=\sum_{i\in I}|c_i|^2+\|v-P_Iv\|^2.
\]

The residual is perpendicular to the selected row span, giving uniqueness of
the projection. A change of coordinates transports the subspace and projector.
Changing a module basis preserves its character by trace invariance. The
coefficients are irreducible multiplicities only after actual matrix-action
and trace witnesses establish genuine characters. Each distributed sample is
also checked against a permutation-action trace.

The certificate additionally exports each central group-algebra idempotent

\[
 e_i=\frac{\chi_i(1)}{|G|}\sum_{g\in G}
       \overline{\chi_i(g)}\,g.
\]

The independent checker verifies their convolution products and their sum.
On any supplied module action, eᵢ acts as its isotypic projector; this is more
precise than identifying a class-function projection with a module subspace
without specifying that module. [P3](PROOFS.md).

For M taking source class values to target class values, the unique weighted
adjoint is

\[
 M^\dagger=W_{\rm source}^{-1}M^*W_{\rm target}.
\]

An injective group homomorphism, exact conjugacy fibres and the corresponding
pullback matrix identify M as restriction. Counting fixed cosets in an induced
module proves that M† is induction. This gives

\[
 \langle\operatorname{Ind}_H^G\chi,\psi\rangle_G
 =\langle\chi,\operatorname{Res}_H^G\psi\rangle_H.
\]

Without those embedding hypotheses, the same matrix formula establishes an
adjoint and makes no representation-theoretic assertion. The two-dimensional
plots are coordinate sections; omitted dimensions are stated explicitly.
A faithful metric drawing of an entire real Euclidean space of dimension
greater than two in the plane is impossible. [P4 and P7](PROOFS.md).

### 2.4 Finite topology, preimages and quotients

The topology detector requires an extensional full family containing empty and
whole sets, closed under pairwise union and intersection. It computes

\[
 x\leq y\iff\forall U\text{ open},\ x\in U\Longrightarrow y\in U.
\]

This is a preorder. The engine takes its indistinguishability quotient when
necessary; it does not silently assume T₀. In this convention the open sets
are precisely upper sets, closed sets are lower sets, incidence closure on the
point side is upward closure, and topological closure is downward closure.

A map f is continuous exactly when all target-open preimages are open, and
exactly when x≤y implies f(x)≤f(y). Failure gives both an explicit ordered pair
and a target open with a nonopen preimage. For a surjection, the exact quotient
topology is the collection of every target subset whose preimage is open.
The checker enumerates these subsets and tests equality with the submitted
target topology. [P5](PROOFS.md).

## 3. Disclosed numerical controls

All following data are regenerated from `fixtures/controls.json`; the prose
names occur only in the decoding guide. The controls use six finite groups,
eleven actions, two rational fields, five pairings, three restriction maps,
two topologies and two point maps. [FIXTURES.md](FIXTURES.md).

### 3.1 Field and symmetry results

| Control | Intermediate degrees over Q, by subgroup enumeration | Normal subgroups | Characteristic subgroups |
|---|---|---:|---:|
| Q(√2,√3), group V₄ | 4, 2, 2, 2, 1 | 5 of 5 | 2 of 5 |
| Q(∛2,ω), group S₃ | 6, 2, 3, 3, 3, 1 | 3 of 6 | 3 of 6 |
| Dihedral group D₄ of order 8 | No field extension asserted for this control | 6 of 10 | 4 of 10 |

The three proper nontrivial biquadratic fields are Q(√2), Q(√3) and Q(√6).
They are normal over Q but their corresponding order-two subgroups are not
characteristic in V₄.

For t=∛2 and ω²+ω+1=0, the sextic field has exactly the three conjugate
nonnormal cubic fields Q(t), Q(tω) and Q(tω²), and the unique quadratic field
Q(ω), which is normal. The engine obtains these as rational fixed subspaces.
It derives the primitive polynomials

\[
 T^4-10T^2+1,\qquad
 T^6+3T^5+6T^4+3T^3+9T+9.
\]

Root orbits produce exact irreducible factors over every intermediate field.
For x³−2, subgroup orders 1, 2, 3, 6 produce factor-degree lists respectively
(1,1,1), (1,2), (3), (3). For a cubic fixed field generated by a root a the
printed factor coefficients verify
(T−a)(T²+aT+a²)=T³−2.

### 3.2 Characters, projections and branching

All five pairings pass exact row and column orthogonality and their actual
matrix traces establish complete irreducible character systems. The regular
and natural-action projections give:

| Control | Regular-character multiplicities | Natural-action multiplicities |
|---|---|---|
| S₃, rows trivial/sign/standard | (1,1,2) | (1,0,1) |
| D₄, four sign rows then dimension-two row | (1,1,1,1,2) | (1,0,1,0,1) |
| C₂ | (1,1) | (2,1) for the restricted three-letter action |
| C₃ | (1,1,1) | (1,1,1) for the three-letter action |
| C₄ | (1,1,1,1) | (1,1,1,1) for the square-vertex action |

In the row orders from the decoding guide, the target-row by source-row
restriction coefficient matrices are

\[
 B_{C_2\leq S_3}=\begin{pmatrix}1&0&1\\0&1&1\end{pmatrix},\quad
 B_{C_3\leq S_3}=\begin{pmatrix}1&1&0\\0&0&1\\0&0&1\end{pmatrix},
\]

\[
 B_{C_4\leq D_4}=\begin{pmatrix}
 1&1&0&0&0\\0&0&0&0&1\\0&0&1&1&0\\0&0&0&0&1
 \end{pmatrix}.
\]

Their transposes give induction multiplicities. This transposition uses the
proved orthonormal character bases. In raw class-value coordinates the weights
in M† remain essential. The complex-conjugation regression checks this
distinction on a nonreal cyclic example. [test_checker.py](test_checker.py).

### 3.3 The circle/path control and single edit

The crown order has strict arrows 0<1, 2<1, 2<3, 0<3 and seven opens. The path
has arrows 0<1, 2<1, 2<3 and eight opens. Their order complexes are respectively
a four-edge cycle and a three-edge path. This does not identify a four-point
space homeomorphically with the usual infinitely many-point circle. The path
also has an explicit finite-space contraction by successive comparable
retractions. [P5](PROOFS.md).

The map from crown to path with images (2,1,2,3) is continuous and monotone.
Changing only the first image gives (0,1,2,3). It is discontinuous and
nonmonotone: 0≤3 holds in the source and fails for the images in the target.
The target open {0,1}, mask 3, has nonopen preimage {0,1}. Independently checking
all 4⁴=256 maps finds exactly 23 continuous maps, the same 23 monotone maps.
The runnable audit is in [FINAL-REVIEW.md](FINAL-REVIEW.md).

## 4. What the geometry does and does not absorb

The ten-entry ledger assigns seven universal native laws to A, source
orthogonality to E, and the planar-isometry and human-immediacy claims to U.
No local enforcement system is introduced, so L is empty. Every source
binding remains E: a geometric consequence does not certify that an arbitrary
raw field, group, pairing or topology was initialized correctly.

The normality scene compares membership of x and gxg⁻¹ for every pair (g,x).
The equality stencil places, at height 2i, the points
(−c−aᵢ,2i) and (c+bᵢ,2i), with c=1+max(|aᵢ|,|bᵢ|). Reflection across x=0
preserves the full point set exactly when every aᵢ=bᵢ. It draws all compared
values; it does not replace them with a precomputed yes/no label.

For continuity, the Boolean comparison aᵢ≤bᵢ is drawn as a point (2i,aᵢ)
and a rectangle [2i−1/2,2i+1/2]×[−1,bᵢ]. All query points lie in the rectangle
union exactly when every implication holds. The checker recomputes the source
bits, every mark and the native predicate.

For each of the 35 disclosed tasks, the engine produces three candidates:
summary cells, paired scalar cells, and the applicable spatial stencil. The
checker computes the unweighted Pareto frontier in six minimized coordinates:
sequential site reads, parallel reads, mark count, rational bounding area,
proper segment crossings and stored derived-answer cells. There are no stroke
segments in these particular stencils, so their segment-crossing coordinate is
zero; it is not a clutter measure. [VOCABULARY.md](VOCABULARY.md).

On the declared independent n-row task family, summary cells require n
worst-case scalar reads and paired coordinates require 2n. A spatial reader
with the declared whole-scene reflection/enclosure primitive uses one call.
The proofs include adversarial lower bounds. These are not optimal reading
costs for a reader exploiting the algebraic constraints of a single subgroup
or topology instance, and they are not measurements of human reading time.

The equality stencil preserves per-row differences and the equality predicate,
but it does not uniquely encode both scalar arrays: (a,b)=(0,0) and (−1,−1)
both yield (−1,0),(1,0). The certified companion task retains the source arrays.
No injective source encoding is claimed for that bare picture. The visible
two-axis character plots likewise do not claim full higher-dimensional metric
fidelity. These limits prevent attributing source algebra or omitted data to
the drawing. [P6–P8](PROOFS.md).

## 5. Invariance, edits and adversarial verification

[test_invariance.py](test_invariance.py) checks full identifier replacement,
three seeded simultaneous changes of finite enumerations, a rational
nonpermutation change of algebra basis and a similarity change of matrix
coordinates. Masks, matrix indices, action rows, field coordinates, character
rows/columns, class maps, subgroup embeddings and point maps are transported
together. The comparison is of decoded mathematical data, not literal RREF
arrays or identical screen coordinates. Seven transformed documents also pass
separate `-I` checker processes.

The sensitivity controls alter one datum at a time:

- In S₃, the selected subgroup {1} is normal. Adding one transposition gives a
  valid two-element subgroup which is nonnormal. The corresponding mirror
  predicate changes truth value.
- Changing one rational coefficient of a pairing breaks orthogonality and the
  character claim.
- Changing one image of the crown-to-path map breaks both continuity and
  monotonicity and supplies the exact witnesses stated above.

Ten single-cell certificate forgeries are rejected, covering subgroup data,
fixed spaces, root factors, Gram data, central idempotents, adjoints, maps,
geometry and ledger entries. Section omission is tested independently. Updating
only the raw-input hash does not rescue either stale edited certificate.
Boolean/integer confusion, duplicate JSON keys, malformed shapes, out-of-range
indices and invalid links are checked. [INVARIANCE-REPORT.md](INVARIANCE-REPORT.md)
and [test_checker.py](test_checker.py).

The standalone checker imports only Python standard-library modules. A test
copies it into a detached directory with hostile sibling files named after
producer modules and a standard-library module, sets a hostile PYTHONPATH, and
executes `python3 -I -O`. Replay succeeds without importing those files.
Checks use explicit exceptions and continue to operate with Python assertions
disabled. The certificate is bound to canonical raw JSON by SHA-256, but every
claimed result is recomputed; the hash is not treated as a proof.

Two independent implementations also agree on all 689 binary relations with
at most three rows and columns, all 256 combinations of two-element operation
tables and two-point actions, and 392 integral monic quadratics/cubics checked
against the rational-root criterion. Exact commands and scoped claims are in
[CHECKER-REVIEW.md](CHECKER-REVIEW.md) and [FINAL-REVIEW.md](FINAL-REVIEW.md).

## 6. Frozen transfer protocol

The freeze was created at **2026-11-30 23:33:30.867864 UTC**. Its manifest digest,
published before the independent chooser selected a fourth input, is

`1f8c82c1d7fe8308db1a8aa0cb25d4f8d18aea4c12c358ac543a5eff203e52e4`.

The 19 frozen files cover all top-level Python source, the schema, proofs,
vocabulary, blind protocol, disclosed raw input and disclosed certificate.
No fourth-world detector or renderer may be added after this commitment.
The pre-existing runner discovers additional raw JSON files, and the
pre-existing gallery accepts them through `--extra`.

The chooser's decision, independent expected invariants, actual input hashes,
isolated replay, negative controls and transfer boundaries are recorded in
[BLIND-TRANSFER.md](BLIND-TRANSFER.md). The complete replay record is
[verification.json](verification.json). The digest establishes integrity under
the SHA-256 collision-resistance assumption. The conversation commitment and
subsequent chooser record provide the available ordering evidence; the hash
alone is not an authenticated timestamp or a statistical independence proof.

### 6.1 Actual fourth control: edge–cut duality of K₅

The fresh chooser registered this choice at **23:34:14.259229 UTC**, after
verifying the already published manifest and before encoding the input.
It supplied one 10×15 Boolean incidence matrix: ten edges versus fifteen
unordered nontrivial vertex cuts, with incidence meaning that both endpoints
lie on the same side of a cut. The engine received opaque row/column IDs and
bits, without vertex labels, partitions, ranks or predicted answers.

For an edge family A, each cut incident to every edge is constant on each
connected vertex class of A. Conversely, a union of such classes defines a
compatible cut. Any vertices in distinct classes can be separated by one of
these cuts. Therefore A↑↓ is exactly all edges whose endpoints belong to the
same connected class. These are the complete edge families associated with
partitions of five vertices. Their dual cut families consist of all cuts
coarser than those partitions, proving the antitone correspondence directly.

The independent partition calculation and frozen engine agree on:

| Checked quantity | Result |
|---|---:|
| Closed edge/cut pairs | 52 |
| Hasse covers | 160 |
| Partitions by 1,2,3,4,5 blocks | 1,15,25,10,1 |
| Compatible cuts for a k-block partition | 2^(k−1)−1 |
| Individually checked paired-node selections | 104 |
| Concepts/covers after one incidence-bit edit | 59 / 174 |

The counts follow from S(5,k) and the k(k−1)/2 ways to merge two blocks:
15+75+60+10=160 covers. The independent verifier compared every concept pair
and every cover, not merely the totals. The isolated checker rejected the
stale certificate, the stale certificate with an updated input hash, and a
deleted-cover forgery. It accepted the newly synthesized edited certificate.

The frozen renderer generated both dual panes without modification. All 52
node selections from each pane synchronized the expected opposite support and
detail strings. The mathematical graph interpretation belongs to the
independent proof; the engine establishes the closed-set duality and does not
claim graph recognition. This input generated zero spatial-comparison tasks,
since its raw data supplies none of the group, pairing or point-map tasks in
the frozen vocabulary. Its ten universal ledger records remain unchanged.
No new quality metric, detector or renderer was added for it.

All 19 frozen files verified after the transfer and after the final complete
replay. The independent construction and negative checks are reproducible with
`python3 -I holdout/graph_control.py check`.

## 7. Reproduction and inspection

From the extracted directory:

```sh
python3 run_all.py
python3 -I -O checker.py fixtures/controls.json controls.cert.json
python3 -I -O checker.py fixtures/blind.json blind.cert.json
python3 freeze.py verify
```

Python 3.10 or later suffices for all exact computation. The gallery is one
offline HTML file and needs no remote dependencies. Node is used by the
JavaScript unit tests. The optional browser integration test additionally
requires Playwright and Chromium.

The shipped JavaScript has been exercised directly: 22 disclosed navigation
pages, 56 selector changes and 25 diagram/selection clicks. Its finite-map
tests verify many-to-one preimages and a discontinuous map which splits a
specialization equivalence class. A minimal DOM test double does not perform
CSS layout, rasterization or accessibility-tree validation. The available
Chromium executable was missing, and the cloud browser rejected local-file
navigation under its security policy. No workaround was attempted. Browser
visual layout remains unverified and is not reported as passed.

### 7.1 Completion ledger

| Requested obligation | Delivered evidence |
|---|---|
| Universal soundness proofs | P1–P8, independently reviewed; assumptions and false stronger readings explicit |
| One unforked tag-free engine | Frozen engine.py; structural dispatch only; exact ID and enumeration transports tested |
| Standalone isolated checker | Frozen checker.py; no sibling imports; detached `-I -O` replay passes |
| Three disclosed worlds | Both fields, five genuine character systems, three subgroup embeddings, two spaces and both maps |
| Native laws and spatial comparisons | Ten ledger entries; 35 disclosed tasks, 105 exact candidate scenes and unweighted fronts |
| Edits and quotients | Single-edit failures, exact preimages, every normal fixed-field quotient action and all 70 coset products |
| Relabelling, basis and forgery tests | Full unit suite plus scoped independent exhaustive audits and detached transformed replays |
| Pre-disclosure freeze | 19 files; published manifest digest; subsequent independent choice record |
| Fourth transfer | K₅ edge–cut duality; every one of 52 concepts, 160 covers and 104 node selections verified |
| Offline gallery | Embedded data, no network dependencies; JS witness and DOM-event tests passed |
| Real-browser visual inspection | **Not verified**: executable unavailable and local-file navigation blocked; one optional test skipped |

The remaining limitation concerns browser rendering, not an unproved field,
character, topology, polarity or synchronization identity. A literal
interpretation of the completion condition that requires every optional
browser integration test to run has not been met; this report does not label
that unavailable check as successful. The complete mathematical and executable
evidence is delivered so that this boundary is inspectable.

## 8. References

The universal arguments are supplied in full in [PROOFS.md](PROOFS.md). Their
standard mathematical background can be checked against:

1. [The Stacks Project, Theorem 9.21.7: Fundamental theorem of Galois theory](https://stacks.math.columbia.edu/tag/09DW).
2. [Etingof et al., *Introduction to Representation Theory*, Chapters 4–5](https://math.mit.edu/~etingof/representationtheorybook.pdf).
3. [J. P. May, *Finite Topological Spaces*, Sections 2–3](https://math.uchicago.edu/~may/FINITE/REUNotes2010/FiniteSpaces.pdf). This report fixes its own specialization-order orientation explicitly.
4. [Pinned framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/docs/framework.md), [Q55](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q55.md), [Q56](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q56.md), and [Q58](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q58.md).
