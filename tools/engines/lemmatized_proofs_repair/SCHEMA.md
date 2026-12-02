# Spatial proof and nonlinear repair JSON schema

## 1. Entry points, common data and statuses

Run `python engine.py request.json -o certificate.json`, then
`python checker.py certificate.json --request request.json`. The Python APIs
are `engine.solve(request)` and `checker.verify(certificate, request=None)`.
The checker raises `ValueError` for a false or unsupported positive certificate;
the command-line checker prints a verification record and exits with status
one on failure. It imports no synthesis module.

All input is ordinary JSON. Numerical coefficients are JSON integers or exact
rational strings such as `"-7/12"`. Decimal JSON numbers, infinity and NaN
are rejected. A rational string denotes its exact rational value. Boolean
values are not numerical coefficients. Indices, exponents and dimensions are
integers of the stated ranges. Polynomial coefficient arrays use ascending
powers, and trailing zero coefficients have no mathematical significance.

Every engine result is an envelope with exactly these common fields:

| Field | Meaning |
|---|---|
| `version` | `"Q116-certificate/1"`. |
| `request` | The original exact JSON request. |
| `status` | The same status as `result.status`. |
| `result` | The selected mathematical module's result, specified below. |

| Status | Meaning |
|---|---|
| `PROVED` | A proof/primitive certificate passed the synthesis policy's exact checks. It must still pass the independent checker. |
| `CERTIFIED` | A repair, chart or topology certificate. Its `conclusion` or certificate rule specifies whether it proves existence, nonexistence, or an optimum in a declared class. |
| `INCONCLUSIVE` | No requested existence/nonexistence decision. Some topology/chart diagnostics may still have independently checked certificates. No high-degree instance is declared impossible merely because a policy does not cover it. |
| `INVALID_INPUT` or `INVALID` | The solver declined malformed input. The generic checker acknowledges that no theorem is asserted; it does not certify that rejection as a mathematical impossibility. |

`checker.verify` returns `valid`, `mathematical_status`, and `meaning`.
For positive certificates, `valid=true` means the positive assertions in the
supported schema were independently verified. For `INCONCLUSIVE`, it means
only that no existence/nonexistence theorem was asserted and any emitted
topology/chart mathematical certificates checked. Unsupported-scope diagnostic
text is not treated as a theorem.

The dispatcher branches on the mathematical schema `kind`, never a probe,
theorem, shape, coordinate or user-given name.

## 2. Proof and quadric requests

Set `kind="proof"`. Geometric premise identifiers must be globally distinct
across `points`, `planes` and `quadrics`. Scalar variable names are distinct
strings matching `[A-Za-z_][A-Za-z_0-9]*`. `label` is optional display metadata
and has no mathematical effect. Unknown top-level proof fields, including a
supplied `dag`, are rejected.

| Field | Type and interpretation |
|---|---|
| `variables` | List of scalar variable names; defaults to empty. |
| `points` | Record from identifiers to two affine planar or three affine spatial scalar coordinates. |
| `planes` | Record from identifiers to four scalars `[n0,n1,n2,d]`, meaning `n.x+d=0`. |
| `quadrics` | Record from identifiers to symmetric `4 x 4` scalar matrices `Q`, meaning `(x,y,z,1)^T Q (x,y,z,1)=0`. |
| `assumptions` | List of records with `relation` equal to `nonzero` or `positive`, and a division-free polynomial `expression`. Rational-string constants are allowed. These are the only permitted parameter restrictions; no post-hoc guard is added. |
| `premises` | For incidence synthesis, collinearity records with `relation="collinear"` and a three-identifier `points` list. Their equations must be identities in the supplied coordinate family. |
| `claim` | One of the three relations below. |

### Scalar expression grammar

A scalar is an integer, rational string, variable string, or a record with
exactly one of these operator keys:

| Key | Value |
|---|---|
| `add`, `mul` | A list of scalar expressions. |
| `sub`, `div` | A two-element list of scalar expressions. |
| `neg` | One scalar expression directly. |
| `pow` | A two-element list `[expression, nonnegative_integer]`. |

Operations have their ordinary exact field meaning on the syntactic domain
of the expression. Every original divisor must be nonzero, even if a later
cancellation, zero multiplication or exponent zero erases it from the reduced
rational function. This condition is checked independently.

### Claim forms

**Incidence.** `relation="collinear"` and `intersections` is a list of three
entries. Each entry has two two-identifier endpoint lists. It requests a
projective line through the three pairwise line meets. Endpoint pairs are
unordered mathematical data; the identifiers are not reserved theorem names.

**Quadric section.** `relation="squared_distance_ratio"`, plus `quadric`,
`plane` and `vertex` premise references. Optionally `sphere` references a
supplied spherical quadric. When omitted, the sphere is discovered from the
axial quadric and tangency equation. The output gives a focus, a directrix
line in the section plane, and a positive squared ratio valid for every point
of the section. This interface supplies no auxiliary geometry or proof DAG.

**Primitive evaluation.** `relation="construct"` declares one requested
operation and its exact input parameters. It is distinct from non-leaking
theorem synthesis.

| `operation` | Remaining claim fields |
|---|---|
| `sphere` | `center`: spatial point reference; `radius_squared`: scalar. |
| `cone` | `vertex`: spatial point reference; `axis`: three scalars; `opening_squared`: scalar. |
| `plane_sphere_circle` | `sphere`: quadric reference; `plane`: plane reference. |
| `tangent_plane` | `quadric`: quadric reference; `point`: spatial point reference. |
| `sphere_sphere_circle` | `first`, `second`: quadric references. |
| `line_quadric` | `quadric`: quadric reference; `point`: spatial point reference; `direction`: three scalars. |

Negative-radius circles, lines wholly incident with a quadric, unsupported
symbolic root extensions, or unproved guards yield `INCONCLUSIVE`. A
zero-radius plane section denotes a singleton. Fixed-degree line intersections
give all real roots; constant irrational roots use exact isolating intervals.
Specialization that can change the line equation's degree is not silently
discarded. Sphere equation normalization requires the normalization scalar
to be nonzero throughout the input parameter domain.

### Proof output

The result has `status="PROVED"`, integer `depth`,
`ambient_logical_minimum=[]`, a textual `scope`, and `certificate`:

| Certificate field | Meaning |
|---|---|
| `nodes` | Ordered records `id`, `op`, `args`, `value`, `depth`, and operation-specific exact data. Each argument is an earlier node identifier. |
| `output` | Identifier of the constructed line, metric witness or primitive result. |
| `claim` | The reconstructed conclusion, checked against the original goal. |
| `lemmas` | Exact premise indices and argument references for structural matching and composition. |
| `identities` | Dot-product incidence identities or the quadratic-matrix focal/directrix identity. |
| `obligations` | Nonzero-vector and positive-scalar certificates: constant, assumption-factor, signed even-monomial or polynomial Bézout unit identities. |
| `support` | Fixed per-operation capability rules, one rule per actual DAG node, all capability-subset closures, and all inclusion-minimal supports that replay this pruned DAG. |

Premise/frame nodes have depth zero; constructor depth is one plus maximum
argument depth. The checker rejects unused constructed nodes. The support
scope is `replay_of_this_pruned_visual_DAG`; it is not minimization over all
proofs of the theorem. Additional logical ambient support is empty because
the semantics already supplies coordinate-field arithmetic.

## 3. Convex multi-constraint repair

Set `kind="convex_repair"`.

| Field | Meaning |
|---|---|
| `coordinates` | Nonempty list of distinct coordinate labels, of length `n`. |
| `center` | `n` exact coefficients specifying a proposed common strict point. |
| `constraints` | Nonempty list of records `quadratic`, `linear`, `constant`. Their shapes are `n x n`, length `n`, and scalar. Each denotes `x^T Q x + linear^T x + constant <= 0`. |
| `field` | Optional selected-real-root descriptor described below. |

Every quadratic matrix must be symmetric positive semidefinite. The center
must make every inequality strict. The engine proves both conditions exactly.
A failed condition gives `INCONCLUSIVE` for this construction, not proof that
the feasible set admits no retraction. Linear inequalities use a zero matrix.

### Ordered algebraic coefficients

A field descriptor has `polynomial`, an ascending rational coefficient array,
and `interval`, two rational endpoints. The open interval must contain exactly
one distinct real root and neither endpoint may be a root. The polynomial
need not be irreducible. All field operations mean evaluation at this selected
real root.

With `field` present, a matrix, vector or scalar entry may also be a record
with `numerator` and optional `denominator`, each a rational polynomial array.
It denotes their quotient evaluated at the selected root. The denominator
defaults to `[1]` and must have nonzero value there. Ordinary rational entries
are automatically embedded into the same ordered field.

### Convex output

The result has `kind="convex_repair"`, `status="CERTIFIED"`, and a
`certificate` with the coordinate labels, exact center, optional normalized
field descriptor, and one constraint record for each input inequality. Each
record gives the original coefficients, `ldl.lower`, `ldl.diagonal`, `slack`,
`gradient`, `gradient_l1` and `quadratic_l1`.

`inradius` gives a positive rational `radius`, `norm="euclidean"`, the exact
`residuals`, and the coefficient inequality proving the margin. The
`retraction` record specifies the fixed `radial_max_gauge` algebraic map:

\[
g_i(v)=\frac{B_i(v)+\sqrt{B_i(v)^2+4s_iA_i(v)}}{2s_i},\qquad
R(x)=c+\frac{x-c}{\max(1,g_1(x-c),\ldots,g_m(x-c))}.
\]

Here `A=v^T Q_i v`, `B=gradient_i^T v`, and `s=slack_i`. The square root is
the nonnegative real root. The equation `s*g^2-B*g-A=0` and root choice specify
the gauge exactly even for linear inequalities. Values of this map can require
a further algebraic extension; they are never approximated by rationals.

`seams.rule="max_agreement"` supplies the exact equality at ties. The `reach`
record asserts infinite metric-projection reach of the **closed convex set**,
with `boundary="not_claimed"` and
`metric_projection_identity="not_claimed"`. The rational interior radius is
a separate quantity.

## 4. Rational plane curves and view enrichment

Set `kind="curve"`.

| Field | Meaning |
|---|---|
| `coordinates` | Exactly two distinct coordinate labels. |
| `implicit` | Sparse polynomial terms `{"powers":[i,j],"coefficient":r}` with nonnegative integer exponents. Repeated monomials are summed. |
| `parameterization` | `numerators` and `denominators`, each a two-element list of rational polynomial arrays. These are the two coordinate functions of the supplied parametrization. |
| `projection` | `linear`: two rational coefficients; optional `constant`, default zero. |
| `normalization_inverse` | Optional sparse `numerator` and `denominator` plane polynomials. If absent, the inverse is synthesized by exact linear algebra. A supplied inverse is fully checked. |

The executable positive slice requires implicit degree 2, 3 or 4 and reduced
parameter coordinate degrees at most 4. Inverse synthesis searches bivariate
degree at most 4; a supplied inverse witness can have higher degree and must
pass the same exact identities and complete coverage checks.
It certifies a minimal absolutely irreducible implicit equation, complete real
affine coverage, and divergence at parameter poles and infinity. All real
exceptional points, event parameters and singular points used in this slice
must be rational and exactly enumerated. Ordinary cusps and transverse real
nodes are supported. Regular projection critical points must be folds.
Unlisted real roots, a missing real normalization fiber, a finite affine image
at parameter infinity, or a higher singularity gives `INCONCLUSIVE`.

### Curve output

The result has `kind="curve"`, `status="CERTIFIED"`, and `certificate`:

| Field | Meaning |
|---|---|
| `implicit`, `implicit_degree` | Exact equation and its degree. |
| `parameterization` | Reduced coordinate fractions, pole root certificate and infinity assertion. |
| `identity` | The identically zero numerator after substituting the parametrization. |
| `minimal_degree` | All lower-degree monomials, their cleared pullback coefficient columns, rank and pivot columns. |
| `normalization_inverse` | Synthesized or supplied `U/V`, its identity, coordinate recovery identities modulo the implicit polynomial, complete exceptional parameter roots, exceptional plane fibers and elimination certificates. |
| `coverage` | `"entire_real_affine_curve"`, asserted only after complete real exceptional-fiber checking. |
| `singularity_elimination`, `singularities` | Complete exact real singular locus and all normalization parameters, Taylor jets, determinant tests and classification per singular point. |
| `normalization` | Parameter domain, inverse continuity, regular-immersion status and the parameter-line topology. Distinct node parameters remain distinct. |
| `projection` | Reduced view fraction, derivative, all critical parameters, critical-point types, monotone interval sheets, exact endpoint limits, reconstruction polynomial and endpoint gluing rule. |
| `enriched_repair` | The explicit retained-parameter graph retraction and view-commutation rule described below. |

Univariate root certificates give the exact polynomial, squarefree part,
sorted rational roots, remaining factor, Sturm chain, sign variations at
infinity and zero unresolved real-root count. Resultant-fiber certificates
give the selected polynomial pair, eliminated variable, nonzero resultant,
all its real roots, and all specialized gcd fibers. The checker verifies the
resultant by exact determinant polynomial identities, including degree drops.

Every `projection.sheets` record has an integer `id`, open
`parameter_interval`, rational `sample`, derivative sign, and the exact
one-sided view endpoint limits. Infinite endpoints are the strings
`"-infinity"` and `"+infinity"`. Reconstruction means the unique root of
`N_h(t)-u*D_h(t)=0` in that named interval, for view values in its declared
image. Finite critical endpoints are glued by equality of parameter value,
not by giving branch labels the discrete topology.

If `D` is the parameter line with its poles removed, the enriched ambient
space is `E=D x R^2`, the target is `G={(t,phi(t))}`, and the repair is
`R_E(t,w)=(t,phi(t))`. Its view is `(t,projection(w))`; the repaired view is
`(t,projection(phi(t)))`. This is an actual continuous rational retraction
with exact commutation. It does not claim a continuous way to recover the
retained parameter from the original nodal plane curve or an unenriched fold
projection.

## 5. Topological specifications

Set `kind="topology"`. There are two structural formats.

### Finite simplicial inclusion

`simplices` and `subcomplex` are nonempty lists of nonempty lists of distinct
vertices. Vertices are integers or nonempty strings. All nonempty faces are
adjoined, so maximal simplices suffice. Integer vertices precede strings in
the canonical order; each group is ordered by its own value. The second
closure must be a subcomplex of the first. Optional `budget` is a positive
integer bounding the expanded simplex count.

The `simplicial_homology` certificate gives simplex counts, boundary ranks,
rational Betti numbers, induced inclusion ranks, and obstructed degrees.
Any inclusion rank below the target Betti number proves
`NO_CONTINUOUS_RETRACTION`.

A `unique_lift_cup_obstruction` certificate gives two positive `degrees`,
two exact ambient cocycle vectors, their cup cochain and its restriction.
The checker verifies unique cohomology lifts in both factor degrees, a
nonzero ambient product, and zero restricted product. It then certifies the
same nonretraction conclusion. Failure to detect either obstruction returns
`INCONCLUSIVE`, with the computed rational chain data still independently
checked. Rational cohomology is not claimed to decide all retractions.

### Product of block norms

`blocks` is a nonempty list of integer dimensions `d_i>=2`. Optional
`variables` assigns distinct names to all `N=sum(d_i)` coordinates. This is
an exact shorthand for consecutive blocks with
`q_i=sum(x_j^2)`, ambient set `q_i<=1` for every block, and target `q_i=1`
for every block. It is not an arbitrary topological label. Optional `budget`
bounds expansion of the `3^m` block state patterns.

The `block_norm_product_retraction` certificate gives the Betti coefficients
of `product(1+t^(d_i-1))`, generator degrees and graded square-zero ring rule,
the exact map `x_i/sqrt(q_i)`, the cut `union(q_i=0)`, each zero-block locus
dimension, and every cut stratum. A stratum uses `zero`, `interior` or
`boundary` for each block, meaning respectively `q_i=0`, `0<q_i<1`, or
`q_i=1`, with at least one zero block.

The conclusion is `RETRACTION_AFTER_MINIMUM_DIMENSION_CUT`. Its
`minimum_cut_dimension` is `N-min(d_i)`, and its
`maximum_cut_codimension` is `min(d_i)`. The optimization class is exactly
`relatively_closed_semialgebraic_cuts_disjoint_from_target`; the lower bound
permits every continuous retraction. No minimum number of connected
components or strata is asserted.

## 6. Rational affine grid preconditioning

Set `kind="chart"`.

| Field | Meaning |
|---|---|
| `variables` | Optional two distinct coordinate labels. |
| `matrix` | Rational symmetric positive-definite `2 x 2` matrix `B`. |
| `center` | Rational two-vector, default `[0,0]`. The chart center is fixed. |
| `half_widths` | Positive rational two-vector `h`. |
| `steps` | Positive rational grid steps. Each `2*h_i/step_i` is an integer. |
| `points` | Nonempty list of rational two-vectors. |
| `labels` | Matching list of integer or string labels. Types matter: integer `1` and string `"1"` are different labels. |
| `budget` | Optional positive integer, default 4096, limiting candidate base matrices. |

The legal body is `(x-center)^T B (x-center)<=1`. Every legal point and every
listed task point must fit in the fixed viewport `[-h_1,h_1] x [-h_2,h_2]`
under `z=A(x-center)`. A cell coordinate is
`floor((z_i+h_i)/step_i)`; the positive viewport endpoint is assigned to the
last cell. Distinct labels must get distinct cell pairs. No assertion concerns
unlisted task points.

The result gives `point_quadratic_values`, `diagonal_status`, zero or more
exact diagonal certificates, a finite list of feasible `candidates`,
`frontier_indices`, and search diagnostics.

Each candidate gives a rational invertible `matrix`, exact
`row_support_squared`, rational `row_radius_bounds`, transformed points and
their cells, `viewport_margin`, `grid_margin`, `conorm_inf`, and a three-entry
exact `cost`. The support square for a row `r` is `r B^-1 r^T`.
`viewport_margin` uses both the certified row radius and all task coordinates.
`grid_margin` is the minimum distance to either endpoint of each assigned
cell interval, including the outer viewport boundary. `conorm_inf` is
`1/||A^-1||_infinity`. These quantities are not interchangeable.

The minimized cost is `[changed_from_identity,-conorm_inf,-grid_margin]`.
`frontier_indices` gives every listed candidate not strictly dominated
componentwise by another. `pareto_scope` is exactly
`listed_finite_rational_affine_catalogue`.

When both axes have exactly two cells, a diagonal obstruction identifies two
distinct labels with identical coordinate sign cells. It quantifies over
every fitting positive **real** diagonal chart, not a finite sample. The
converse sign-cell criterion certifies diagonal feasibility. Other grids
receive no universal diagonal claim from this rule.

`STRICT_AFFINE_SEPARATION` requires an independently verified affine candidate
and this universal diagonal obstruction. `AFFINE_GRID_CHART_FOUND` reports a
verified candidate without that strict conclusion. An unsuccessful finite
affine search gives `INCONCLUSIVE`, even if positive diagonal charts have
been excluded.

## 7. General semialgebraic controls

`kind="semialgebraic"` records a general request using coordinate `variables`,
sparse-polynomial `constraints` and a `task`. This implementation does not
claim to solve that unrestricted synthesis schema. It returns
`reason_code="UNSUPPORTED_SEMIALGEBRAIC_CLASS"`, `status="INCONCLUSIVE"`, and
an explicit statement that no mathematical nonexistence, undecidability of
the individual instance, or instance-complexity conclusion is asserted.

## 8. Complete runnable examples

The following examples are actual specifications from the executable probes.
Their generated complete certificates are supplied under `evidence/` and can
be regenerated by `python run_probes.py`.

<!-- generated runnable examples -->

### Claim-only independent-parameter spatial incidence

```json
{
  "kind": "proof",
  "variables": [
    "u0",
    "v0",
    "w0"
  ],
  "points": {
    "o": [
      0,
      0
    ],
    "a": [
      1,
      0
    ],
    "b": [
      0,
      1
    ],
    "c": [
      1,
      1
    ],
    "u": [
      "u0",
      0
    ],
    "v": [
      0,
      "v0"
    ],
    "w": [
      "w0",
      "w0"
    ]
  },
  "premises": [
    {
      "relation": "collinear",
      "points": [
        "o",
        "a",
        "u"
      ]
    },
    {
      "relation": "collinear",
      "points": [
        "o",
        "b",
        "v"
      ]
    },
    {
      "relation": "collinear",
      "points": [
        "o",
        "c",
        "w"
      ]
    }
  ],
  "claim": {
    "relation": "collinear",
    "intersections": [
      [
        [
          "a",
          "b"
        ],
        [
          "u",
          "v"
        ]
      ],
      [
        [
          "a",
          "c"
        ],
        [
          "u",
          "w"
        ]
      ],
      [
        [
          "b",
          "c"
        ],
        [
          "v",
          "w"
        ]
      ]
    ]
  },
  "assumptions": [
    {
      "relation": "nonzero",
      "expression": "u0"
    },
    {
      "relation": "nonzero",
      "expression": "v0"
    },
    {
      "relation": "nonzero",
      "expression": "w0"
    },
    {
      "relation": "nonzero",
      "expression": {
        "sub": [
          "u0",
          1
        ]
      }
    },
    {
      "relation": "nonzero",
      "expression": {
        "sub": [
          "v0",
          1
        ]
      }
    },
    {
      "relation": "nonzero",
      "expression": {
        "sub": [
          "w0",
          "u0"
        ]
      }
    },
    {
      "relation": "nonzero",
      "expression": {
        "sub": [
          "w0",
          "v0"
        ]
      }
    }
  ]
}
```

### Claim-only cone section and tangent-sphere discovery

```json
{
  "kind": "proof",
  "variables": [
    "h"
  ],
  "assumptions": [
    {
      "relation": "nonzero",
      "expression": "h"
    }
  ],
  "points": {
    "v": [
      0,
      0,
      0
    ]
  },
  "planes": {
    "section": [
      0,
      "3/5",
      "4/5",
      {
        "neg": "h"
      }
    ]
  },
  "quadrics": {
    "surface": [
      [
        1,
        0,
        0,
        0
      ],
      [
        0,
        1,
        0,
        0
      ],
      [
        0,
        0,
        "-9/16",
        0
      ],
      [
        0,
        0,
        0,
        0
      ]
    ]
  },
  "claim": {
    "relation": "squared_distance_ratio",
    "quadric": "surface",
    "plane": "section",
    "vertex": "v"
  }
}
```

### Two quadratic constraints

```json
{
  "kind": "convex_repair",
  "coordinates": [
    "x",
    "y"
  ],
  "center": [
    0,
    0
  ],
  "constraints": [
    {
      "quadratic": [
        [
          1,
          0
        ],
        [
          0,
          1
        ]
      ],
      "linear": [
        1,
        0
      ],
      "constant": -2
    },
    {
      "quadratic": [
        [
          1,
          0
        ],
        [
          0,
          1
        ]
      ],
      "linear": [
        -1,
        0
      ],
      "constant": -2
    }
  ]
}
```

### Ordered algebraic coefficient field

```json
{
  "kind": "convex_repair",
  "coordinates": [
    "a",
    "b"
  ],
  "center": [
    0,
    0
  ],
  "field": {
    "polynomial": [
      -2,
      0,
      1
    ],
    "interval": [
      1,
      2
    ]
  },
  "constraints": [
    {
      "quadratic": [
        [
          {
            "numerator": [
              0,
              1
            ]
          },
          0
        ],
        [
          0,
          1
        ]
      ],
      "linear": [
        1,
        0
      ],
      "constant": -4
    },
    {
      "quadratic": [
        [
          1,
          0
        ],
        [
          0,
          {
            "numerator": [
              0,
              1
            ]
          }
        ]
      ],
      "linear": [
        -1,
        0
      ],
      "constant": -4
    }
  ]
}
```

### Nodal cubic and retained-parameter view repair

```json
{
  "kind": "curve",
  "coordinates": [
    "x",
    "y"
  ],
  "implicit": [
    {
      "powers": [
        0,
        2
      ],
      "coefficient": 1
    },
    {
      "powers": [
        3,
        0
      ],
      "coefficient": -1
    },
    {
      "powers": [
        2,
        0
      ],
      "coefficient": -1
    }
  ],
  "parameterization": {
    "numerators": [
      [
        -1,
        0,
        1
      ],
      [
        0,
        -1,
        0,
        1
      ]
    ],
    "denominators": [
      [
        1
      ],
      [
        1
      ]
    ]
  },
  "projection": {
    "linear": [
      1,
      0
    ],
    "constant": 0
  }
}
```

### Strict non-diagonal chart witness

```json
{
  "kind": "chart",
  "variables": [
    "x",
    "y"
  ],
  "matrix": [
    [
      1,
      -1
    ],
    [
      -1,
      2
    ]
  ],
  "center": [
    0,
    0
  ],
  "half_widths": [
    1,
    1
  ],
  "steps": [
    1,
    1
  ],
  "points": [
    [
      "1/2",
      "1/4"
    ],
    [
      "1/2",
      1
    ]
  ],
  "labels": [
    "inside",
    "outside"
  ]
}
```

### Product topology and minimum cut

```json
{
  "kind": "topology",
  "blocks": [
    2,
    2
  ],
  "variables": [
    "u",
    "v",
    "w",
    "z"
  ]
}
```
