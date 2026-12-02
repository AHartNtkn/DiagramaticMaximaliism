# Independent post-freeze holdout

## Scope and chronology

The holdout author was dispatched only after the root recorded freeze-manifest
SHA-256 `7d03bd54ed8f650b5c56e08e7708cd3584a460af57eef3b42d3b4ce4b38b0593`.
For implementation context the author read only `SCHEMA.md`,
`DEVELOPMENT-MECHANISMS.md`, and `FREEZE.json`. The author did not inspect or
execute `engine.py`, `checker.py`, development inputs, development receipts,
`PROOFS.md`, or prior agents' work. All author writes are in this new directory.
The author selected this hybrid after reading those three files. Input and
semantic expectation bytes were committed before asking the root to replay the
frozen executables. The author's scripts use only the Python standard library.

The one fresh OS-entropy draw was
`6d01f0b4d196a589755868ee5d6d99f0`, recorded at
`2026-12-02T02:23:32.013156+00:00`. The deterministic harmless parameter is
`k = 2 + int(seed,16) % 11 = 5`. No seed search was used. Every possible seed
gives a positive k and the same feasibility outcomes. The budget is k/2 = 5/2.

Hashes establish byte identity, not authenticated chronology or independence.
Chronology additionally depends on the session events and retained first-replay
logs. This file is the author's process declaration, not a cryptographic proof
of when its contents were conceived.

## The selected combination

The same candidate lift must obey native group operations, modular gluing of a
central extension, the quotient-section equation, and a rational linear budget.
The development inventory does not list this combination in any one of its four
instantiations: algebra supplies sections and normalization, convex supplies
exact inequalities and incidence transport, and topology supplies modular
gluing. Here they constrain the same lift; there is no disjoint juxtaposition
of independently feasible tasks. Descriptive identifiers do not select solvers.

Let B = Z/2. Write each target element as a = x + 2z, with x,z in {0,1}.
Define, for epsilon in {0,1},

    (x,z) *_epsilon (y,w)
      = ((x+y) mod 2, (z+w+epsilon*x*y) mod 2).

Epsilon=0 gives the split group Z/2 × Z/2. Epsilon=1 gives Z/4 in the stated
integer encoding. The cocycle identity

    xy + ((x+y) mod 2)t = yt + x((y+t) mod 2)  (mod 2)

is checked on all eight triples. Native tables independently satisfy
associativity, both unit laws, both inverse laws, and commutativity. Coordinate
axioms identify each table with the displayed multiplication. Both projections
p(a)=a mod 2 preserve every native operation.

## Positive unified realization and exact boundary

A native section rho:B→G must send 0 to 0 and 1 to 1+2z. Preservation of
1+1=0 requires

    (1,z) *_epsilon (1,z) = (0,epsilon) = (0,0).

Consequently epsilon must be zero. On these SAME section coordinates impose

    0 <= k(rho(1)-1)/2 <= k/2.

Since the section equation makes rho(1)=1+2z, this is 0 <= kz <= k/2.
For z in {0,1} and k>0 it forces z=0. The budget excludes the otherwise valid
split section rho(1)=3. The split instance has exactly one solution,
rho(0)=0 and rho(1)=1. The twisted instance has none: every odd a has a+a=2
in Z/4, while preservation requires zero. Each native section search has
4^2=16 candidates and 11 tests: one nullary, four binary, two unary, two
section, and two budget tests. No explicit injectivity tests are requested;
the section equation itself implies injectivity.

Two four-candidate formulations accompany each section task. The native
formulation chooses its generator image a. The coordinate formulation chooses
(x,z) and sets a=x+2z. Its loop test is 2x=0 modulo 2 in the split case and
2x=0 modulo 4 in the twisted case. These are precisely the generator-square
conditions, not additional feasibility oracles. All three formulations have
solution counts 1 for split and 0 for twisted. The first coordinate witness is
(x,z)=(1,0). The native witness is a=1.

## Normalization and non-collapse

For both targets e(a)=a mod 2 is idempotent and coherent with each native
operation. The steps 2→0 and 3→1 lower the rank floor(a/2); every state reaches
its normal form in at most one step. The fixed states are {0,1}. In the split
target they are closed under raw operations. In the twisted target they are
not: 1+1=2 and inv(1)=3. The normalized operations e∘f on {0,1} agree exactly
in the two targets and define B.

The absorption law bundle requires doubling zero, inverse equal to identity,
and commutativity. The identity normalizer absorbs the entire bundle in the
split target, giving declared tier A/level 0. In the twisted target its first
two laws fail. The checked repair normalizer absorbs the entire bundle, giving
declared tier L/level 1. This is a minimum in the two-entry candidate catalogue,
not an ambient lower bound or a uniform complexity claim.

The quotient observer computes a native-data fingerprint, without inspecting
feasibility. It encodes the projected addition table on representatives 0,1
with weights 1,2,4,8, the projected inverse table with weights 16,32, the
projected zero with weight 64, adds 128 times the target cardinality, and adds
the budget 5/2. For both groups this is 6+32+0+512+5/2 = 1105/2.
Thus the two tasks have identical stated observation and distinct exact
feasibility. The expected non-descent witness is state pair [0,1]. This proves
non-factorization through this finite observer. It does not prove a claim
about every observer, real rationalization, or arbitrary infinite extensions.

## Change of substrate and coverage

Native generator states are enumerated a=0,1,2,3. Bit pairs are enumerated
(0,0),(0,1),(1,0),(1,1), so a=x+2z gives row permutation [0,2,1,3].
The column map is the identity on loop, readout, nonnegative cost, and capacity.
The Chu equations hold entry by entry for both groups. Reverse maps and both
round-trip composition declarations are checked. These six transports have
surjective row and column maps and exact images of their required extents.

The inclusion of the two split normal forms has row map [0,1] and all four
columns. With the budget required its transported extent is [1], equal to the
full required extent [1]. If only the first three tests are required, the full
extent is [1,3], while the transported extent remains [1]. The resulting
coverage defect is target row 3. Both inclusions miss target rows [2,3]; both
have matching pulled-back requirements. This distinguishes row surjectivity
from exact coverage of a particular feasibility task.

## Reproduction and comparison

`python3 -I holdout/build_holdout.py --verify` derives all input and expectation
bytes again and refuses a mismatch. `--out DIRECTORY` writes the same two
artifacts if absent and refuses to replace nonidentical bytes.

`python3 -I holdout/check_expected.py --audit-only` independently checks the
native table arithmetic and predicted feasibility before replay. After the
root's first frozen replay, `python3 -I holdout/check_expected.py
holdout/input.receipt.json` compares the receipt against committed expectations.
The receipt comparison is exact except for generated native homomorphism test
names/order, their incidence digest, and the particular twisted homomorphism
dual, whose ordering is not fully specified by the schema. Those are left to
the frozen independent checker; the independent comparison still requires a
nonempty increasing in-range dual for the impossible native section.

Only `input.json` is a new discoverable input. `EXPECTED.txt` uses a different
extension deliberately. `COMMITMENT.txt` hashes all author files except itself;
the root must record its hash before invoking either production executable.
