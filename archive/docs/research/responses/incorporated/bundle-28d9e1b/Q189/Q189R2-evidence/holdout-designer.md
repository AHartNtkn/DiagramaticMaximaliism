# Independent formal holdout derivation

I read only `DISCOVERY.md` and `holdout-source.json` as substantive inputs. No target parts, equations, boundary, geometry, or earlier example was supplied. No external arithmetic feedback was used. This is a new-agent/no-history formal exercise, not human usability evidence.

Exact arithmetic and every finite equality below are reproduced by `python3 holdout_designer_check.py`; `holdout-design.json` records all rows, bases, and certificates.

## Affine recognition and annihilator

The 27 distinct source rows equal `a + U` over F_3, with `a = (0, 0, 0, 1, 0, 1)`, `dim U = 3`, and basis:

```text
(1, 0, 0, 1, 0, 1)
(0, 1, 0, 1, 1, 0)
(0, 0, 1, 0, 1, 2)
```

In coordinate order copper, willow, harbor, quartz, meadow, orbit, the annihilator has dimension 3, 27 vectors including zero, and 13 nonzero rows modulo nonzero scalar multiplication. One basis is:

```text
(2, 2, 0, 1, 0, 0)
(0, 2, 2, 0, 1, 0)
(2, 0, 1, 0, 0, 1)
```

## All support-minimal circuit equations

Each equation is modulo 3. Its full one-equation solution set equals the source projection onto exactly its displayed names. All projected row lists and equation solution lists are printed in the JSON certificate.

| Circuit | Equation | Arity | Projection rows |
|---|---|---:|---:|
| C1 | `copper + willow + 2*quartz = 2 (mod 3)` | 3 | 9 |
| C2 | `copper + 2*harbor + 2*orbit = 2 (mod 3)` | 3 | 9 |
| C3 | `willow + harbor + 2*meadow = 0 (mod 3)` | 3 | 9 |
| C4 | `quartz + 2*meadow + 2*orbit = 0 (mod 3)` | 3 | 9 |
| C5 | `copper + willow + 2*meadow + 2*orbit = 2 (mod 3)` | 4 | 27 |
| C6 | `copper + 2*harbor + 2*quartz + meadow = 2 (mod 3)` | 4 | 27 |
| C7 | `willow + harbor + 2*quartz + orbit = 0 (mod 3)` | 4 | 27 |

## Exhaustive circuit-basis costs

Of 35 three-circuit subsets, 29 are bases and 6 are dependent. Every basis reconstructs all and only the 27 native rows by agreement.

| Scalar incidences | Number of bases |
|---:|---:|
| 9 | 4 |
| 10 | 12 |
| 11 | 12 |
| 12 | 1 |

All tied minimum bases:

| Basis | Circuits | Incidences | Optional concrete-rule schema count |
|---|---|---:|---:|
| B01 | C1, C2, C3 | 9 | 3 |
| B02 | C1, C2, C4 | 9 | 3 |
| B05 | C1, C3, C4 | 9 | 2 |
| B13 | C2, C3, C4 | 9 | 2 |

The last column counts equations up to contact permutation and nonzero whole-equation scaling. It is one explicitly declared convention. A parameterized weighted-sum law gives one schema for every basis; counting named equations separately gives three. The procedure does not specify learned-rule equivalence, learning costs, or a tradeoff against incidences, so it does not establish a unique overall winner.

Every minimum basis gives three cells with three scalar contacts each. Contacts print their coefficients and take marks `0`, `1`, or `2`; a cell is legal exactly when its weighted sum equals its constant modulo 3. Equal declared observation identities have equal values. Crossings have no identification meaning, and orientation gives no input/output direction. The p=2 even-parity polygon rule does not apply. The three four-contact circuit factors remain certified reusable alternatives.

## Derived resources

No pins were supplied externally. Identification nevertheless derives all three unary pins:

- Project to C3, identify every contact with `t`, and obtain `1*t = 0 (mod 3)`, hence `t = 0`.
- Project to C2, identify every contact with `t`, and obtain `2*t = 2 (mod 3)`, hence `t = 1`.
- Project to C1, identify every contact with `t`, and obtain `1*t = 2 (mod 3)`, hence `t = 2`.

Renaming C3 supplies `z = x + y`. Addition, the derived pins, agreement, and hiding construct every finite affine system over F_3; distinct pins agreed on one identity construct contradiction. Conversely, all supplied operations preserve affine relations or emptiness. This identifies the native closure without introducing uncertified independent factors.

## Independently chosen native handoff

Make the projection retaining quartz, meadow, and orbit available for later native agreements. Hide copper, willow, and harbor. Report exact feasibility and the number of hidden assignments, and preserve the option to query copper later.

This independently selected triple has a nontrivial boundary constraint and a positive-dimensional hidden fiber, so the same handoff exercises boundary feasibility, counts, and a later named probe. No geometry or preassigned perimeter determined this choice.

This choice was reported before any reviewer feedback. The retained order is `(quartz, meadow, orbit)`; the hidden order is `(copper, willow, harbor)`.

The exact boundary equation is:

```text
quartz + 2*meadow + 2*orbit = 0 (mod 3)
```

It admits 9 assignments and has dimension 2. As an expansion witness, use source basis B01 (C1, C2, C3); the boundary row is the linear combination `(2, 1, 1)` of those source rows. This use does not prefer that basis over its tied rivals. The JSON prints the augmented matrix reduced with hidden columns first.

The kernel of projection to the retained names has basis `((1, 2, 1, 0, 0, 0),)` in source coordinate order, hence dimension `1`. Each feasible boundary has exactly `3` hidden assignments.

### Minimal additional interface for later copper queries

The copper linear form takes restriction `(1,)` on the kernel basis and has rank `1`. Expose one F_3 handle `phase_copper = copper`. For every feasible boundary, all three copper values occur, so boundary feasibility and the count alone cannot recover it. One handle is necessary and sufficient; the remaining hidden multiplicity is one.

An affine decoder for the entire native assignment, with `q = quartz`, `m = meadow`, `o = orbit`, and `t = phase_copper`, is:

```text
copper = t
willow = q + 2*t + 2
harbor = t + 2*o + 1
quartz = q
meadow = m
orbit = o
```

All equations use arithmetic modulo 3, and the interface requires `q + 2*m + 2*o = 0`. Every one of the 9 boundary assignments and 3 handle values decodes to exactly one source row. Setting the handle to zero defines an affine section; changing it adds a multiple of the displayed kernel vector.

## Limits of the result

The finite circuit-basis search is exhaustive, but it is not an optimization over all constructions with extra resources or hidden helpers. Neither the native table nor the procedure selects an intended boundary, a promised probe set, a unique drawing layout, or an empirical learning-cost model. The handoff makes its boundary and probe policy explicit. No claim about human usability follows from this exercise.
