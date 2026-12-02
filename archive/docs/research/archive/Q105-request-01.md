# Q105-request-01 · Algebraic & Invariant-Driven Carrier Discovery Beyond Small-Pool Enumeration

- **Question ID:** `Q105`
- **Dispatch ID:** `Q105-request-01`
- **Pinned repository state:** [`7b30325`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/7b30325)
- **Self-contained assignment:** Researchers receive only this file and have internet access. All essential context and commit-pinned public links are included below.

---

## 1. Mathematical Context & Core Gap

The repository now has two exact, domain-agnostic table-free carrier discovery compilers ([`carrier_discovery`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/7b30325/tools/engines/carrier_discovery) and [`multipoint_carrier_discovery`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/7b30325/tools/engines/multipoint_carrier_discovery)):

- They prove that anti-one-hot table-free carrier discovery is strictly **grammar-relative** (requiring bounded native programs, strict compression $d < n$, prohibition of distinct-port affine-rescaled indicator banks, and full-domain Tier-$\mathsf{A}$ law absorption).
- They cover 31 multi-point and staged mixed profiles across affine, Euclidean, order, mixed, permutation, Householder, and projective ($\mathbb{Q}/\mathbb{F}_p$) families, together with exact obstructions ($T_{\mathrm{hard}}$).

**The scalability & theoretical bottleneck:** Both compilers discover carriers by **combinatorial brute-force enumeration**—scanning $2^{|A|}-2$ Boolean partitions or searching bounded finite coordinate pools. As a result, a single 7-element Fano plane takes ~3 minutes, structures of size $|A| = 12\text{--}64$ (such as $A_4$, $S_4$, $D_8$, $B_3$, distributive lattices of rank 4–6, or mid-size incidence geometries) are completely unreachable, and **parameterized finite families** (e.g., $C_n$, $D_n$, $S_n$, Boolean lattices $2^k$, chain products) cannot be handled uniformly.

---

## 2. Exact Mathematical Problem Statement

Develop a general, domain-agnostic theory and executable compiler for **algebraic and invariant-driven table-free carrier discovery** that replaces brute-force subset/pool enumeration with **exact structural decomposition and algebraic representation synthesis**, while strictly preserving anti-one-hot compression ($d \ll |A|$) and proving sharp tractability boundaries.

### Part A — Structure-Driven Discovery & Complexity Separation Theorems

1. **Congruence, subdirect & automorphism-driven factor reduction:**
   - Prove a general **subdirect-factorization discovery theorem**: given any finite algebra/relational structure $A$, compute its lattice of congruences (or meet-irreducible congruences) and decompose $A \hookrightarrow \prod_i A / \theta_i$ into subdirectly irreducible (SI) components; prove exact conditions under which table-free carrier realizations (and Tier-$\mathsf{A}$ law absorption) on the SI factors lift directly to compressed product carriers on $A$ without ever enumerating subsets of $A$, and exhibit the sharp counterexample where a **non-factorable** joint relation couples factors and blocks componentwise synthesis.
2. **Polynomial-time exact algebraic synthesis families (zero brute-force pool search):**
   - Formulate and prove exact **polynomial-time** (in $|A|$ and table size) table-free synthesis and obstruction algorithms—with strict anti-one-hot compression $d < |A|$—for at least **four contrasting algebraic/geometric families**:
     1. **Universal & compressed matrix-affine quotients** (linear algebra over $\mathbb{Q}$ / $\mathbb{F}_p$): compute the exact universal affine quotient $V/W$, detect full collapse, and extract minimal-dimension faithful invariant-subspace projections (addressing the sharp gap between universal affine dimension and least faithful affine dimension);
     2. **Birkhoff / distributive & bounded-width order-lattice carriers** (via join-irreducibles $J(L)$, Dilworth chain decomposition, and Dedekind–MacNeille / FCA polarity): synthesize exact minimum-dimension coordinate $(\min, \max)$ carriers in polynomial time or emit the exact $M_3$ / $N_5$ obstruction;
     3. **Faithful low-degree permutation & orthogonal/reflection carriers for finite groups, quandles & actions**: use subgroup/coset-action decomposition (minimal faithful transitive/intransitive core-free subgroup indices, orbit-stabilizer modules, and exact rational/cyclotomic Gram matrices $G = X X^T$) to synthesize compressed permutation ($m \ll |G|$, e.g. $S_4$ on 4 strands instead of 24!) and low-dimensional reflection/Euclidean carriers without enumerating $m^{|A|}$ maps;
     4. **Finite-field projective / linear incidence carriers** (via collineation/desarguesian coordination or exact rank/matroid realizability tests over $\mathbb{F}_p$ and $\mathbb{Q}$): replace exponential coordinate-pool search with exact algebraic coordinatization or exact characteristic obstructions (e.g., Fano $\det = -2$ forcing $\operatorname{char} = 2$).
3. **Sharp complexity separation & anti-one-hot barrier preservation:**
   - Prove a clean **tractability boundary theorem** separating the polynomial-time algebraic discovery families above from provably **NP-hard** (or $\exists\mathbb{R}$-hard) minimum-dimension carrier discovery problems (e.g., minimum-dimension Euclidean rational realization of arbitrary metric/distance tables, or general projective incidence realizability over $\mathbb{Q}$), explicitly characterizing where exact algebraic synthesis succeeds in polynomial time versus where bounded search or an exact obstruction certificate is necessary.
   - Prove that every synthesized carrier satisfies a strict **anti-one-hot compression criterion** (explicitly disallowing trivial regular-representation blowup $d = |A|$ or indicator-bank lookups, and certifying full-domain Tier-$\mathsf{A}$ equational absorption).

### Part B — Executable Invariant-Driven Discovery Engine & Checker

Deliver a clean, **pure Python standard-library** compiler (`engine.py`) and independent mathematical verifier (`checker.py`) using exact rational / finite-field arithmetic (zero floats, zero domain-name branching):

1. **Input:** An opaque finite algebraic/relational specification (carrier elements, operation tables, relations, and equational laws, with arbitrary obfuscated identifiers and **no domain tags**), scaling cleanly to $|A| \in [2, 64]$ in seconds.
2. **Output:**
   - Structural invariant summary (congruence/subdirect decomposition, automorphism/orbit structure, affine quotient dimension, order/lattice join-irreducibles where applicable);
   - A **Pareto frontier of compressed, table-free carriers** across the declared algebraic families (recording exact dimension $d < |A|$, native operation/relation expressions, absorbed Tier-$\mathsf{A}$ laws, and exact runtime);
   - Exact **algebraic obstruction witnesses** (e.g., $M_3/N_5$ sublattice witness, affine-collapse basis, characteristic/determinant obstruction, or non-factorable relation witness) for families that cannot realize the structure.
3. **Mathematical verifier:** Independently checks every synthesized carrier's faithfulness, strict anti-one-hot compression, exact native evaluation on all source tuples, full-domain Tier-$\mathsf{A}$ law absorption, Pareto non-dominance, and every obstruction witness.

---

## 3. Contrasting Scale & Separation Probes (No Domain Monographs)

Validate the single domain-agnostic compiler (sub-second to few-second runtimes, zero domain hints) on at least **six contrasting probes spanning $|A| = 7$ to $|A| \ge 24$**:

1. **$S_4$ (order 24, opaque multiplication/inverse/unit tables):** Must discover a compressed 4-strand permutation carrier ($m = 4 \ll 24$) and/or 3D tetrahedral reflection/Euclidean carrier in $< 1\text{s}$, never falling back to a 24-element regular representation.
2. **Distributive lattice $2^4$ or chain product $C_3 \times C_4$ (size 12–16):** Must discover exact minimum-dimension Birkhoff $(\min, \max)$ carrier ($d = 2$ for $C_3 \times C_4$, $d = 4$ for $2^4$) via join-irreducibles in $< 1\text{s}$.
3. **Non-distributive $M_3 \times C_2$ or $N_5$ control:** Must emit an exact $M_3/N_5$ lattice obstruction to $(\min,\max)$ realization while still checking subdirect factors cleanly.
4. **Fano plane (7 points) & projective plane $PG(2, 3)$ (13 points):** Must synthesize exact $\mathbb{F}_2$ / $\mathbb{F}_3$ projective coordinates in $< 1\text{s}$ (compared to 181s under pool enumeration!) and certify characteristic obstructions over $\mathbb{Q}$.
5. **Dihedral quandle $R_8$ or $D_6 \times C_2$ (size 8–24):** Must combine subdirect/orbit decomposition with reflection/matrix-affine synthesis to emit a genuine cross-family Pareto frontier.
6. **Non-factorable coupled relation obstruction:** A direct-product algebra augmented with a cross-factor relation that breaks naive componentwise lifting, demonstrating the sharp subdirect-lifting boundary.

---

## 4. Scope Hygiene & Completion Condition

- **Strictly mathematical verification (no security theater):** Do **not** include SHA-256 hashing, freeze manifests, tamper detection, forgery suites, or byte-for-byte reproduction infrastructure. Focus 100% on mathematical theorems, exact algebraic algorithms, clean code, runtime scaling, and thorough unit/property tests.
- **Zero domain cheating:** Must work identically under arbitrary random renaming/reindexing of elements, operations, and relations.

**Completion condition:**
1. `PROOFS.md` proving all Part A decomposition, polynomial-time synthesis, anti-one-hot compression, and complexity-separation theorems;
2. `SCHEMA.md` documenting exact input/output formats;
3. Pure-stdlib `engine.py`, independent mathematical `checker.py`, unit/property `test_suite.py`, and the 6+ scale/separation probes running cleanly with exact arithmetic and zero floats.
