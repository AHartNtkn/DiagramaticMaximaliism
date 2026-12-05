# Independent audit of the held-out transfer fixture

## Provenance and audit boundary

The producer froze `PROTOCOL.md` with SHA-256 `4b045f1592de16a24bfaf079276d657cfab120d7b4b8e89c7f574cc89955b362` before this fixture was supplied. The fixture author read that protocol, independently chose the two native systems, and supplied `inputs/heldout.json` without a dictionary, quotient, probe, or drawing. The fixture author did not inspect the implementation before supplying the fixture and did not disclose an expected result before the producer ran it. This audit reads the resulting JSON and checks it against the native definitions without importing or inspecting the engine.

The transfer test succeeds for this fixture. This is within-session independent transfer, not evidence of statistical generality or a human reading-speed advantage.

## Native systems

The left device has charge states `0,1,2`. Its native requests are

\[
p(q)=\min(2,q+1),\qquad d(q)=0.
\]

The right device has orientation states `N,S`. Its requests are the constant maps

\[
n(x)=N,\qquad s(x)=S.
\]

The goal supplies comparison of sequential effects and retained distinctions between request histories. It does not identify a pulse with a north-setting field or a south-setting field.

All compositions below are in execution order: `f*g` means first execute `f`, then execute `g`, so `(f*g)(x)=g(f(x))`.

## Independently derived effect monoids

Let `c_i` denote the constant charge map with value `i`. The left effect monoid is exactly

\[
M_L=\{I,p,c_0,c_1,c_2\}.
\]

Indeed, `d=c_0`, `p*p=c_2`, and `d*p=c_1`. The five transformations, as vectors of outputs at inputs `0,1,2`, are distinct:

| Effect | Native recipe | Output vector |
| --- | --- | --- |
| `I` | empty request sequence | `(0,1,2)` |
| `p` | pulse | `(1,2,2)` |
| `c_0` | discharge | `(0,0,0)` |
| `c_1` | discharge, pulse | `(1,1,1)` |
| `c_2` | pulse, pulse | `(2,2,2)` |

Closure follows from

\[
c_i*c_j=c_j,\quad p*c_i=c_i,\quad
c_i*p=c_{\min(2,i+1)},\quad p*p=c_2,
\]

together with the identity laws. The right effect monoid is exactly

\[
M_R=\{I,n,s\},\qquad a*b=b\quad(a,b\in\{n,s\}).
\]

These computations agree with the engine's sizes `5,3`, native recipes, output vectors, and multiplication tables.

## Maximum common quotient and all correspondence choices

A common quotient has at most three elements because `M_R` has three. There is a three-element common quotient: retain `I`, retain `c_0`, and identify `p,c_1,c_2`.

Precisely, write `u,v` for the two distinct constant effects in `M_R`. Define

\[
 h(I)=I,\quad h(c_0)=v,\quad
 h(p)=h(c_1)=h(c_2)=u.
\]

This is a surjective homomorphism. A direct native verification uses one of two state maps. If `u=n`, set `pi(0)=S` and `pi(1)=pi(2)=N`. If `u=s`, set `pi(0)=N` and `pi(1)=pi(2)=S`. In either case,

\[
\pi(p(q))=h(p)(\pi(q)),\qquad
\pi(d(q))=h(d)(\pi(q))
\]

for every charge state. Thus each primitive commutes with its corresponding orientation action under `pi`, and composition extends that equality to every request sequence.

There are exactly two such bridges. To prove completeness, let `h:M_L -> M_R` be any surjective unital homomorphism. If `h(p)=I`, then `h(c_2)=I`. Since `c_i*c_2=c_2`, this would imply `h(c_i)*I=I`, hence `h(c_i)=I` for all three constants. The map would not be surjective. Therefore `h(p)` is one of the constants, say `u`. Then `h(c_2)=u` and `h(c_1)=h(c_0*p)=u`. Surjectivity forces `h(c_0)` to be the other constant, `v`. Both choices of `u` work. A common quotient of size three induces an isomorphism on the three-element right monoid, so this also proves that no other maximum quotient relation is missing.

Accordingly, the two admissible dictionaries are:

| Charge request | Bridge 1 | Bridge 2 |
| --- | --- | --- |
| pulse | orient north | orient south |
| discharge | orient south | orient north |

The result JSON retains both. Its ordering is arbitrary; the two choices have equal mathematical standing.

## The derived probe is minimal and its certificates are correct

No supplied primitive maps to the identity quotient class. A word of length one therefore cannot have the same quotient effect as its empty proper prefix. There is no eligible length-one probe.

In the common quotient, either nonidentity class is idempotent. A repeated letter `aa` therefore has the same quotient effect as its one-letter prefix `a`.

For the letter that admits the pulse lift,

\[
p*p=c_2\ne p.
\]

The native state `0` witnesses the inequality: one pulse gives `1`; two pulses give `2`. The matching right primitive is either `n` or `s`, according to the bridge, and both are idempotent. Its one-step and two-step effects are equal at both native orientation states.

For the other letter, the left lift is discharge, which is already idempotent; the right lift is also idempotent. It supplies no discrepancy. A length-two word with two distinct nonidentity letters has the quotient effect of its last letter, differing from its one-letter prefix, and is ineligible. Thus there is exactly one shortest probe per bridge, with length two. The reported answer sets `{false}` on the left and `{true}` on the right and the native certificates are correct.

**Quantifiers matter.** The status called “always different” means that every permitted lift assignment yields unequal native functions. It does not mean that their outputs differ at every input. Here one pulse and two pulses give equal outputs at charge states `1` and `2`; they differ at state `0`. A caption implying pointwise disagreement for every initial charge would be false. The right equality, by contrast, holds at both right input states because it is equality of functions.

## What is unconditional and what remains conditional

The following consequence holds under both bridges: the left device distinguishes one pulse from two pulses as transformations, while its matched right setting action does not distinguish one use from two uses. Discharge agrees with its matched right setting action about repetition. This is a nontrivial comparison of retained history information, not merely a conclusion that the monoids are nonisomorphic.

A named statement that pulse corresponds specifically to orient north is conditional on Bridge 1. The input provides no physical calibration choosing that bridge. It would be inappropriate to infer that north means charged, that south means discharged, or that one device models the other physically. If the designer wishes to use the orientation as a physical indicator of the predicate `q>0`, one attainable grounding is to specify or calibrate the orientation assigned to `q=0`. Either choice selects one of the two drawings. That grounding is unnecessary for the invariant repetition discrepancy.

The derived quotient forgets the distinction between charge states `1` and `2` and, at the effect level, identifies the distinct transformations `p,c_1,c_2`. It retains identity versus either nonidentity reset-like effect. The right quotient loses no effect distinctions.

## Native predictions before revealing certificates

For either dictionary, the reader can predict from the common idempotent route and the two native status marks:

1. In the charge account, replacing one pulse by two pulses can change the final charge for some input.
2. In the orientation account, repeating the matched setting request cannot change its final orientation for any input.

The concealed native check then reveals `0 -> 1` versus `0 -> 2` on the left and either `N/N` or `S/S` on the right. The chosen dictionary changes the named right orientation, while leaving both prediction statements intact.

## A presentation change and a substantive change

A native change of coordinate `z=2-q` rewrites the charge actions as

\[
p'(z)=\max(0,z-1),\qquad d'(z)=2.
\]

Conjugating every left transformation by the bijection `q -> 2-q` preserves identity, composition, and equality. The five effects, the maximum quotient, both bridges, and the minimal probe are transported bijectively. Reordering either state enumeration or renaming the native requests similarly preserves the result, provided primitive effects and use costs are preserved.

Changing the charge capacity from two units to one is substantive. Its state set becomes `{0,1}`, pulse becomes the constant map to `1`, and discharge is the constant map to `0`. Its effect monoid is now isomorphic to the orientation monoid. The maximum common quotient has size three and both quotient maps are injective. Consequently every eligible native effect-equality probe agrees at all lengths; the repetition discrepancy dissolves. The two orientation choices still remain unless grounded.

Adding a composite request as a new unit-cost primitive is not automatically a pure presentation change: it changes the access and cost contract and may change which bounded probes are available. No stronger invariance is asserted here.

## Scope of the validation

The independent check verifies the source tables, generated effects, native multiplication, both maximum quotient maps, probe minimality, the supplied counterexample, and the two mutations above. It does not independently certify profiling timings or establish an empirical reading advantage. The input hash (computed from Python JSON serialization with sorted keys) and the protocol file hash are checked by the accompanying complete script `heldout-independent-check.py`, which imports neither the engine nor its implementation helpers.


## Executed mutation results

The two mutations were subsequently written as native input fixtures and run through the unchanged producer and independent certificate checker. No engine or renderer source was edited for these tests.

| Native input | Derived effect sizes | Maximum quotient size | Maximum bridges | Shortest discrepancy | Certified conclusion |
| --- | --- | --- | --- | --- | --- |
| `heldout.json` | 5, 3 | 3 | 2 | Length 2; one per bridge | Pulse repetition changes a native effect on the left only |
| `heldout_represented.json` | 5, 3 | 3 | 2 | Length 2; one per bridge | Entire bridge and probe families transported by the native reencoding |
| `heldout_dissolved.json` | 3, 3 | 3 | 2 | None | Both projections bijective, so every effect-equality probe agrees at every length |

The presentation fixture uses remaining capacity `z=2-q`, renames pulse to `lower_gap`, renames discharge to `restore_gap`, and reverses their enumeration order. The right state enumeration is reversed, the states become `bearing_beta,bearing_alpha`, and the requests become `write_beta,write_alpha`. Its left witness is now `gap_two -> gap_one` for one lower-gap request and `gap_two -> gap_zero` for two. This is exactly the original witness under the state-coordinate bijection.

The complete script `heldout-independent-check.py` now checks both mutation files as well as the original. It establishes a bijection between the original and recoded native effects, verifies conjugacy of every multiplication, transports the full family of cross-account quotient relations, and compares every shortest probe and every native lift under that transport. It also verifies that the capacity-one result has two bijective bridges and no discrepancy at any length. Thus the presentation comparison is stronger than merely matching summary counts. The separate `checker.py` accepted both executed mutation result files, including their complete bridge families and the all-length claim.

Reproduce the mutation producer and certificate checks from the `q196` directory:

```bash
python3 engine.py inputs/heldout_represented.json --out results/heldout_represented.json
python3 engine.py inputs/heldout_dissolved.json --out results/heldout_dissolved.json
python3 checker.py results/heldout_represented.json results/heldout_dissolved.json --protocol PROTOCOL.md
python3 heldout-independent-check.py
```

## Source record

`heldout-provenance.json` records the message sequence and the following exact identifiers:

| Source | SHA-256 |
| --- | --- |
| Frozen protocol file bytes | `4b045f1592de16a24bfaf079276d657cfab120d7b4b8e89c7f574cc89955b362` |
| Original native fixture, canonically serialized as described below | `34c5baeb57d075a262424d5482774582feb84785275c5af60656d8f3cbbc8c91` |

The input digest is computed from the UTF-8 encoding of `json.dumps(fixture, sort_keys=True)` with Python's default separators and no trailing newline. It is not the digest of the formatted JSON file's raw bytes.

The record states that the method protocol was read before this independently chosen native fixture was created. The expected bridge and probe were withheld from the producer until the producer reported its first run; they were first disclosed in the subsequent audit. The fixture author knew the frozen method and privately checked applicability, so this is an independently supplied within-session transfer case, not an experiment whose fixture author was ignorant of the method. The later mutations are deliberate robustness checks, not fresh held-out discovery trials. The source record documents this sequence; hash checks establish file identity, not a separate cryptographic proof of message chronology.
