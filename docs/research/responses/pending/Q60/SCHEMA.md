# Q60 input, certificate, verdict, and view schema

## 1. Serialization and arithmetic

Files are UTF-8 JSON. Duplicate keys and nonfinite JSON constants are invalid. Mathematical scalars are integer literals or arithmetic strings; decimal floating-point literals are not accepted as proof inputs. Parameter interval endpoints and probability audit coordinates are exact rationals. Presentation metadata consists of optional `id`, `title`, and `description`, never dispatch keys.

Every input has `kind` and `symbols`. A symbol name matches `[A-Za-z][A-Za-z0-9_]*` and cannot shadow an analytic function or constant. The name denotes one exact mathematical variable; it is not an occurrence index or a mutable record identifier. All declared variables are real. Supported additional assumptions are `positive`, `nonnegative`, `negative`, `nonzero`, and `integer`; exact audit assignments must obey every explicit assumption. Real-plane, parameter-circle, primal, and dual coordinates additionally have the domain restrictions documented by their mathematical rule.

The expression AST permits:

- declared names and integer constants;
- unary `+` and `-`;
- `+`, `-`, `*`, `/`, `**`;
- `log`, `exp`, `sin`, `cos`, `sqrt`, `Abs`, `Max`, `Min`;
- constants `pi`, `E`, `oo` where the particular rule permits them.

There are no attribute lookups, indexing, lambdas, comprehensions, arbitrary calls, executable strings, or implicit undeclared symbols. Maximums are 64 declared variables, 100,000 expression characters, and 30,000 AST nodes. Function-specific rules further restrict this syntactic vocabulary. `log` means the natural logarithm; entropy formulas explicitly divide by `log(2)`.

Raw expressions denote real partial functions on their declared domain. Cancellation does not fill removable singularities. Both public entrypoints check raw domain obligations before normalization; see `VOCABULARY.md` §2. The special convention `0 log 0 = 0` belongs to the entropy theorem and is applied to zero-mass terms without evaluating `log(0)`.

## 2. Raw mathematical input types

The twelve complete, runnable examples are the files in `specs/`. They supply equations, domains, query names, and audit/display choices. None supplies a first integral, dual, evolute, marginal-nullspace vector, equilibrium-completeness witness, or expected answer.

### `kind: "flow"`

Required mathematical fields are `state`, `equations`, `domain`, `parameter_bounds`, and `queries`. `state` has exactly two distinct declared names; `equations` gives their corresponding derivatives in that order. `domain=[]` means the full real plane. A positive quadrant uses the two ordered dictionaries `{"expression": NAME, "relation": ">0"}` and positive state declarations.

`parameter_bounds` maps parameter names to rational closed intervals. The unrestricted real growth parameter of the radial bifurcation rule must not be restricted by this field. Other sign obligations may follow from interval bounds or declared assumptions.

Supported queries are `equilibria`, `linear_symmetries`, `lyapunov_or_integral`, `bifurcation`, and `periodic_enclosure`. The `view` dictionary supplies a complete rational parameter specialization, a positive rational `level` for logarithmic contour bounds, and optional `initial_points` for diagnostic numerical traces. Those points are display choices, not dynamical witnesses.

Files: `flow_radial.json`, `flow_anisotropic.json`, `flow_conservative.json`, `flow_logistic.json`.

### `kind: "convex"`

Fields: `variable`, `dual_variable`, `expression`, `domain`, `positive`, `query`, `audit`. The two variable names are distinct. A domain is `[lower,upper]` with a `null` unbounded endpoint. The function is extended by `+infinity` outside its primal domain.

`positive` lists strict parameter inequalities, independent of quantified primal/dual coordinates. `audit.substitutions` specifies exact values at which a Fenchel gap is enclosed. Supported queries are `conjugate`, `support_envelope`, `equality`, and `law_absorption`.

The monomial rule accepts the nonnegative half-line; the finite max-affine rule accepts the complete real line. The complete contact relation includes boundary and subgradient cases. `dual_branches` use explicit JSON branch records, not an unparsed `Piecewise` string.

Files: `convex_power.json`, `convex_abs.json`, `convex_flat.json`.

### `kind: "curve"`

Fields: `parameter`, `coordinates`, `curve`, `parameter_domain`, `periodic`, `positive`, `query`, `audit`; `circle_symbols` is additionally required for the trigonometric lift. `coordinates` names two distinct ambient coordinates, disjoint from the parameter. `curve` is the ordered pair of coordinate functions and cannot depend on the ambient query coordinates.

`periodic=true`, domain `["0","2*pi"]`, and two fresh real `circle_symbols` specify the identified parameter circle. The stored endpoints describe one complete turn; zero and `2*pi` denote the same parameter. Neither lifted coordinate may have a quadrant restriction. The ordinary alternative uses `periodic=false` and an explicit parameter interval, with `null` for unbounded ends.

Supported queries are `curvature`, `normal_envelope`, `singularities`, and `curvature_extrema`. Positivity premises cannot constrain quantified or lifted coordinates. The audit assignment must satisfy all parameter premises and the stated parameter domain.

Files: `curve_ellipse.json`, `curve_circle.json`.

### `kind: "distribution"`

Fields: `p`, `parameter_bounds`, `queries`. `p` has eight expressions in lexicographic `(x,y,z)` order: `000,001,010,011,100,101,110,111`. All declared symbols are parameters. Each has one positive-width rational interval in the main parameter box. One through six parameters are supported.

`queries.entropy_points` is a list of complete rational assignments. `queries.entropy_boxes` is a list of complete rational subboxes; zero-width intervals are allowed in a subbox. Both lists may be empty. Budgets are 128 points and 32 subboxes. Every query must lie in the main parameter domain.

The atom expressions must be rational polynomials separately affine in each parameter. The checker proves simplex membership from all vertices, relative-interior positivity, the rank-seven marginal projection, the unique discovered invariant coordinate, all conditional-independence ideals and root feasibility, and every reported entropy bound.

Files: `distribution_uniform.json`, `distribution_biased.json`, `distribution_asymmetric.json`.

## 3. Certificate

An accepted candidate has exactly these top-level keys:

| Key | Meaning |
|---|---|
| `schema` | Exactly `q60-certificate-v1` |
| `input_sha256` | SHA-256 of canonical raw input JSON |
| `status` | Generator proposal `certified`; not an acceptance verdict |
| `witness` | Mathematical rule tag and all checked witness fields |
| `trace` | Ordered primitive records, independently checked |

The canonical JSON format sorts keys, uses separators `,` and `:`, and ASCII-escapes non-ASCII characters. Mathematical meaning does not depend on JSON whitespace. The complete source text of every arithmetic expression remains part of the input digest; an algebraically equivalent expression with a different raw domain does not inherit a certificate.

Primitive record schemas are:

| `op` | Remaining exact fields |
|---|---|
| `identity` | `lhs`, `rhs` |
| `differentiate` | `expression`, `variable`, `result` |
| `eliminate` | `polynomials`, `variables`, `basis` |
| `nullspace` | `matrix`, `basis`, `field_generators`, `specialization` |
| `interval` | `expression`, `bounds`, `result` |

The nullspace specialization is `constant_matrix` when the field-generator list is empty and `generic_only` otherwise. Elimination variables list every free symbol, including parameters. Fresh saturation variables may be introduced by an elimination record and do not acquire additional positivity assumptions merely by being named.

All type-specific witness fields are enumerated by `keys(...)` checks in the standalone checker and explained in `proofs/flow.md`, `proofs/geometry.md`, and `proofs/distribution.md`. Missing and extra fields are rejected. Exact output formulas must match the raw equations and every theorem premise; a free-form textual claim is not accepted as proof.

An exhausted inference rule instead emits `q60-diagnostic-v1`, with `input_sha256`, `status: "uncertified"`, `reason`, and `completed_primitive_trace`. It is not a valid mathematical certificate. The checker rejects it and the renderer assigns an uncertified diagnostic badge.

## 4. Isolated checker and verdict

Run:

```sh
python3 -I checker.py specs/flow_radial.json artifacts/flow_radial.certificate.json --out artifacts/flow_radial.verdict.json
```

Exit zero means acceptance. Exit one means rejection and produces a diagnostic verdict with the failed obligation. The checker imports only Python's standard library and installed SymPy, never a sibling module. It can be copied by itself to a new directory with the two JSON files and replayed under `-I`.

A successful `q60-verdict-v1` binds the input hash, certificate hash, mathematical kind, checked claims, checked data, and verified operation counts. It says `status: "Certified"`. The renderer may show that badge only when the two hashes match its exact files. Assertions about positive growth, zero damping, isotropy, parameter ranges, and domains remain conditional; the badge never deletes a theorem premise.

The checker is a finite trusted mathematical program, not a proof assistant kernel. Trusted analytic schemas are listed and proved in `SCOPE-PROOFS.md`; exact instances are verified by code. Trust additionally includes Python arithmetic, SymPy's exact algebra, and the stated analytic theorems. The finer interval auditor and cross-review reduce implementation risk without claiming to eliminate this trust.

## 5. Gallery, integrity, and freeze

`Q60-views.html` embeds every scene as an exact JSON string and its SHA-256. The entire embedded payload has another SHA-256. Runtime digest failure prevents all certificate badges from being created. `view-digests.json` additionally records the complete HTML byte digest and the scene inventory. `check_gallery.py` verifies all digests, binds scenes to the original JSON files, and replays the isolated checker for every badge. It compares the complete newly generated verdict, including claims and data, with the saved verdict; matching acceptance status alone is insufficient.

The single HTML file uses inline CSS, JavaScript, and SVG; it has no external URLs or network dependencies. All plotted arithmetic is explicitly diagnostic. Exact formulas, conditions, and checker output remain inspectable offline. Planar dynamics and curve views use equal coordinate scales so Euclidean circles and normal perpendicularity retain their meaning.

`freeze-manifest.json` records every source/rule/test/specification/proof-contract digest and their aggregate. Generated artifacts, execution reports, and the prospective `holdout/` input are excluded because they are outputs produced after freezing. The verifier also checks the source inventory, detecting added or removed source files. The manifest may not be overwritten.

When `holdout/spec.json` exists, `holdout/selection.json` is required. Its schema is `q60-holdout-selection-v1`; `manifest_sha256` binds the exact manifest bytes, `input_sha256` binds canonical input JSON, and the timezone-aware `selected_utc` must be strictly later than the manifest's `created_utc`. Nonempty `excluded_family`, `selection_method`, and `rationale` disclose the choice. Additional selection evidence may be recorded. Both freeze verification and reproduction reject a missing record, changed selected input, different manifest, or nonprospective timestamp. The separately issued manifest hash and selection chronology are experimental evidence; the timestamps alone are not a cryptographic proof of chronology.

Gallery verification requires exactly the scene inventory defined by `specs/*.json` plus the holdout when present. Every plotted expression and control record must equal the frozen renderer's deterministic derivation from the exact input and certificate; self-consistent hashes on substituted plot data are insufficient.
