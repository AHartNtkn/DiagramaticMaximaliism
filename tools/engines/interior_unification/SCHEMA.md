# Q98 finite interior kernel: exact schema

Version: `q98-finite-1`. This document specifies a **finite executable slice**.
Exhaustive search proves a statement about the finite domains declared in an
input. An infinite algebra, cone, group, or ambient theory requires a separate
mathematical bridge. A finite table is not evidence of ambient completeness.

## Encoding and command line

Inputs and receipts are UTF-8 JSON. Duplicate dictionary keys, JSON floating
point numbers, JSON booleans, non-finite constants, and unknown fields are
rejected. Integers have at most 1024 bits. Rational literals are
`{"q":[numerator,denominator]}` with positive denominator; arithmetic uses
`fractions.Fraction`. A rational is output in reduced form with positive
denominator. Flags are the integers `0` and `1`, never JSON booleans. Identifiers
are nonempty strings. Array order is significant. Sets of indices are strictly
increasing arrays without repetitions. All finite enumeration is deterministic.
Computed observation values must also satisfy the 1024-bit integer-component
bound when encoded in a receipt; generation rejects an oversized result before
writing a receipt. Intermediate exact arithmetic has no rounding.

```
python3 -I engine.py --input development/algebra.json --output /tmp/receipt.json
python3 -I checker.py --input development/algebra.json --receipt /tmp/receipt.json
python3 -I checker.py
python3 -I test_suite.py
python3 -I forgery_suite.py
```

The last checker command discovers `development/*.json` and `holdout/*.json`
except files ending `.receipt.json`, and verifies each adjacent receipt. When
`FREEZE.json` exists it verifies every file listed in its `files` dictionary
before checking any receipt. A freeze manifest has `version:"q98-freeze-1"`,
`files:{relative_path:sha256_hex,...}`, and optional `created_utc` and `note`.
Paths must be relative and must resolve below this directory. The checker
requires the manifest to include `engine.py`, `checker.py`, `PROOFS.md`, and
`SCHEMA.md`. Without a manifest, it reports an unfrozen development run.

Every receipt records `version:"q98-receipt-1"` and `input_sha256`, the SHA-256
of canonical parsed input (`json.dumps(sort_keys=True,separators=(",",":"),
ensure_ascii=False)` encoded as UTF-8). Hashing binds the receipt to mathematical
input, not to whitespace. This supplies integrity relative to the supplied
input and manifest; it is not an authenticated signature or proof of chronology.
The isolated checker imports only Python standard-library modules and independently
checks semantics rather than importing the generator.

## Input root

Required field: `version:"q98-finite-1"`. Optional `title` is descriptive text.
All other fields below are optional arrays, defaulting to `[]`:

`structures`, `arrows`, `compositions`, `identities`, `axioms`, `normalizers`, `profiles`,
`tasks`, `polarities`, `transports`, `transport_compositions`, `quotients`.

Identifiers are unique within their relevant array. Cross-references must name
previously defined mathematical data, except structures and arrows which are
indexed before use. A task may not inspect another task's feasibility. Only
quotient observation expressions may use the `feasible` expression.

## Structures and expressions

A structure is

```
{"id":"B","sorts":{"s":3},
 "ops":[{"id":"m","in":["s","s"],"out":"s",
         "table":[[0,0,0],[0,1,0],[0,2,0],[1,0,0],[1,1,1],
                  [1,2,1],[2,0,0],[2,1,1],[2,2,2]]}],
 "rels":[]}
```

Each sort size is a positive integer; its elements are precisely
`0,...,size-1`. Operation rows consist of typed arguments followed by the typed
value. Every argument tuple has exactly one row. Nullary operations use one
row `[value]`. A relation declaration is
`{"id":"r","sorts":["s","s"],"tuples":[[0,0],...]}`;
relation tuples must be typed and distinct. The same spelling may not designate
two operations, or two relations, in one structure.

A variable is `{"name":"x","domain":[0,1]}` or
`{"name":"x","structure":"B","sort":"s"}`. Explicit domains are
nonempty lists of distinct exact rational scalars. An assignment chooses one
value from each variable's domain. The maximum Cartesian candidate count for
one task or axiom is 200000. A polarity has at most 200000 rows and 256 columns.

An expression is an integer, a rational literal, or one of these arrays:

| Form | Meaning |
|---|---|
| `["var",name]` | assigned scalar |
| `["add",e,...]`, `["mul",e,...]` | exact sum/product; empty identities 0/1 |
| `["neg",e]`, `["sub",e,f]`, `["div",e,f]` | rational arithmetic; zero divisor rejected |
| `["mod",e,f]` | integer remainder; integer divisor must be positive |
| `["eq",e,f]`, `["lt",e,f]`, `["le",e,f]` | comparison of scalars |
| `["and",p,...]`, `["or",p,...]`, `["not",p]` | Boolean connectives |
| `["implies",p,q]` | implication |
| `["op",structure,operation,[e,...]]` | typed finite operation lookup |
| `["rel",structure,relation,[e,...]]` | typed relation membership |
| `["map",arrow,sort,e]` | typed arrow evaluation |
| `["feasible",task]` | 0 or 1; available only in quotient observations |

Scalar and Boolean expression results are disjoint. Boolean results cannot be
used as numbers. All arguments are evaluated, including Boolean operands; an
invalid term cannot hide behind a short-circuited branch. Operations and relations
require integer elements in the declared sorts.
Expression and sorted native-term depth is bounded by 128. Every operation's
typed argument domain has at most 200000 tuples. Every declared variable family,
including a profile law with no offered candidates, obeys the candidate bound.
Tuple families enumerated for relation reflection, normalization, and native
image closure obey the same bound.

An axiom is `{"id":...,"vars":[variables...],"predicate":expression}`.
Its predicate must be Boolean and true on **every** assignment. Empty `vars`
provides a closed arithmetic certificate. Axioms are checked before solving.
Only explicitly declared axioms are claimed: the kernel does not infer that an
arbitrary operation is associative or an arbitrary relation is a partial order.

## Arrows, functorial equations, and sections

An arrow is
`{"id":...,"source":A,"target":B,"map":{"s":[...]},
  "injective":0,"reflect":0}`; the two flags are optional.
Structures must have exactly the same sorts and operation/relation signatures.
The sorted maps must preserve every operation and relation. `injective:1`
requires injection on every sort; `reflect:1` requires relation reflection.

`identities` is a list of arrow IDs, each required to be the identity.
A composition declaration is
`{"id":...,"first":f,"second":g,"composite":h}` and requires matching
endpoints and the pointwise equality `h=g∘f`.

A task has an `id`, optional `vars` and `constraints`, and optionally the pair
`source`, `target`. Each constraint is `{"id":...,"predicate":expression}`.
For an ordinary constraint task, `vars` declares every candidate coordinate.
For a homomorphism task, `vars` must be absent or empty. The kernel introduces
coordinates named `sort:index`, in sorted-sort order, one per source element,
whose domains are the corresponding target sorts. It constructs all operation
and relation preservation tests directly from the supplied structures.
The optional flags `injective` and `reflect` add those tests. Optional `over`
names an arrow `d:target→source` and adds `d∘rho=id_source`. Thus solutions are
sections in the chosen category. Optional user constraints add further tests.

Each task defines one polarity: rows are all assignments, columns are its
generated and supplied tests, and incidence means that the assignment passes
the test. A receipt gives the candidate count, constraint count, solution count,
first solution (or null), an incidence digest, and a finite dual cover when
there is no solution. A dual cover lists test indices such that every candidate
fails at least one listed test. The checker re-enumerates all candidates.
It does not assume the generator's classification.

For the first successful homomorphism, the receipt also gives its sorted image
and checks closure under every raw native operation. For a section the reading
is a left inverse on the whole source, giving exact coverage of source states
by the listed image. The task proves existence in the finite category declared
by the input; it does not assert a global section outside those finite sorts.

## Active normalization

A normalizer is
`{"id":...,"structure":B,"map":{"s":[...]},
  "observation":{"s":[...]},"steps":{"s":[[a,b],...]},
  "rank":{"s":[...]}}`.
`observation` is optional and records one integer observation per element.
`steps` and `rank` are optional but must appear together and cover every sort.
The checker requires `e(e(x))=e(x)` and, for every native operation and tuple,
`e(f(e(x1),...,e(xn)))=e(f(x1,...,xn))`. It checks observation preservation.
Every native relation must also satisfy `R(x1,...,xn) iff R(e(x1),...,e(xn))`
on every typed tuple, so the relation descends to normal forms.
Every local step must strictly lower its nonnegative integer rank, and `e(x)`
must be reachable from `x` by zero or more declared steps. It additionally
checks `e(a)=e(b)` for every local step `a→b`.

The receipt lists fixed points and distinguishes closure under the **raw**
operations from the always defined normalized operations `f_e=e∘f` on fixed
points. These are distinct claims. With local steps, it reports the largest
shortest path length to a normal form. No complexity tier follows from this
finite measurement without a stated size model and uniform algorithm.

## Finite absorption profiles

A profile is `{"id":...,"structure":B,"laws":[...],"candidates":[...]}`.
Each law has fields `id`, `vars`, `sort`, `left`, and `right`. Variables must
use the typed declaration for B. The two sides are sorted native terms: a
declared variable, an integer naming an element of the required sort, or
`["op",B,operation,[terms...]]`. Arithmetic and other structures are excluded.
Both sides must have the stated result sort. At least one law is required.
Integer element literals are parameters; their normalized interpretation is
their image under e. They do not assert that every element has a distinguished
constant symbol in the original signature.

Each candidate is `{"normalizer":normalizer_id,"level":0|1|2}`; normalizer
IDs may not repeat and must refer to already checked normalizers of B.
Level 0 requires the identity map. Level 1 requires the checked finite step
relation and decreasing rank. Level 2 allows any checked coherent normalizer.
For each candidate e, every equation `t=u` is tested as
`e(t_B(a))=e(u_B(a))` for every typed assignment a. Operation congruence makes
this equivalent to the law in the normalized structure. **One candidate must
satisfy the whole law bundle**; separate successes on different equations are
not combined.

The receipt lists each candidate's `law_truths` and `absorbs` flag, the minimum
successful declared `level` (or null), and `tier` A, L, E, or U respectively.
These are exact minima **relative to the supplied candidate catalogue and
declared resource provenance**. The finite step graph alone does not prove
geometric locality, uniform running time, or the impossibility of an omitted
cheaper algorithm. In particular an E result is not a lower bound against all
local algorithms, and a U result is not an ambient impossibility theorem.

## Polarities and Chu transport

A polarity declares an `id` and either `task:task_id`, or `rows` and `columns`
as lists of equal-width rational vectors. In the second form it supplies
exactly one of `matrix` (a rectangular 0/1 matrix) and `predicate` (a Boolean
expression with row coordinates `x0,x1,...` and column coordinates
`y0,y1,...`). An explicit matrix declares a primitive incidence relation, not
an oracle for external mathematical feasibility.
Row and column indices designate distinct stored records: equal rational
vectors may occur at different indices. The variable-domain uniqueness rule
does not apply to polarity index families.

Optional `required`, `seed_rows`, `seed_columns` are index sets; `required`
defaults to all columns, the seeds to empty sets. For row set A and column
set B, `A'` is the set of columns incident to every row of A, and `B'` is
the set of rows incident to every column of B. The receipt records both
derivatives, both double-prime closures, and the extent of `required`.
Optional `concepts:[{"rows":A,"columns":B},...]` are mandatory axiom checks
`A'=B` and `B'=A`. They reject a purported polarity closure with false equations.

A transport is
`{"id":...,"source":P,"target":Q,"rows":[...],"columns":[...]}`.
Its row map is `u:P.rows→Q.rows`; its column map is
`v:Q.columns→P.columns`. The Chu equation
`I_P(x,v(y))=I_Q(u(x),y)` is checked for every pair `(x,y)`.
The receipt computes row/column surjectivity, missing target rows, the pullback
of Q's required tests, its source extent, its transported image, Q's extent,
and whether that image is exactly Q's extent. A target solution outside the
transported image is an explicit non-retraction/coverage defect. It also
records whether P's original requirements equal the pulled-back requirements;
no preservation claim silently substitutes one task for another.

`transport_compositions` has the same syntax as `compositions` and checks the
covariant row composite and contravariant column composite pointwise.

## Observation quotients and non-collapse

A quotient is
`{"id":...,"states":[{"task":task_id,"observation":expression},...]}`.
Observation expressions are closed rational expressions and may inspect any
previously solved task through `feasible`. At least one state is required.
The receipt computes whether task feasibility is constant on each observation
fiber. If so it records the induced truth function on observations. Otherwise
it records two states with equal observations and different feasibility.
This is an exact finite impossibility witness for any classifier factoring
through that observation. A broader claim about rationalization, abelianization,
or an infinite theory needs an explicitly proved bridge identifying its
observer with this finite observation.

## Trust boundary

All supplied operation/relationship tables, axioms, expression incidence,
sections, normalizer laws, local repair ranks, Chu equations, and quotient
claims are checked by the same mathematical mechanisms. Descriptive text never
selects a solver. Bounds limit the admitted finite language; there are no domain
names or domain-specific solver branches in either executable.

## Receipt field contract

The root has exactly `version`, `input_sha256`, `axioms`, `normalizers`,
`profiles`, `tasks`, `polarities`, `transports`, `quotients`, and `validated`.
Each of the middle seven fields is a dictionary keyed by the corresponding
input IDs, with no missing or extra IDs. `axioms` maps an ID to its number of
universally checked assignments. `validated` has exactly `structures`,
`arrows`, `identities`, `compositions`, and `transport_compositions`, each an
array of validated declaration IDs in input order.

| Record | Exact fields |
|---|---|
| Normalizer | `fixed` (sort to increasing element array), `raw_closed` (flag), `normalized_ops` (symbol to table on fixed points), `max_distance` (integer or null when no step graph was declared) |
| Profile | `candidates` (array of `{normalizer,level,law_truths,absorbs}`), `level` (minimum integer or null), `tier` (A/L/E/U); `law_truths` maps every law ID to a flag |
| Task | `candidate_count`, `constraint_count`, `tests` (ordered test IDs), `solution_count`, `witness` (first assignment or null), `dual` (test-index set or null), `incidence_sha256`, `image` (sorted image per sort or null), `raw_closed` (flag or null) |
| Polarity | `row_count`, `column_count`, `incidence_sha256`, `required`, `extent`, `intent_of_seed`, `row_closure`, `extent_of_seed`, `column_closure`, `dual` |
| Transport | `row_surjective`, `column_surjective`, `missing_rows`, `pullback_required`, `requirements_match`, `source_extent`, `transported_extent`, `target_extent`, `exact_image`, `defect` (least missing target solution or null) |
| Quotient | `observations` (rational scalars), `truths` (flags), `descends` (flag), `witness` (lexicographically first conflicting pair of state indices or null), `function` (increasing observation/truth pairs or null when descent fails) |

`image` and `raw_closed` are non-null for a successful hom task only. All
incidence digests hash the complete 0/1 matrix using the same canonical JSON
encoding. Every index array denoting a set is increasing. Witness assignment
coordinates follow declared variable order (sorted sorts then element order for
hom tasks); the first solution uses lexicographic enumeration in declared domain
order. Generated test IDs use `@op:`, `@rel:`, `@inj:`, and `@section:` prefixes,
followed by the relevant symbol/sort and tuple/index; user IDs must not collide.

The generator chooses a deterministic greedy dual cover, breaking ties toward
the smaller test index. The verifier accepts **any** increasing valid cover
using only required tests, rechecking every candidate. A nonempty satisfying
extent requires `dual:null`. All other receipt fields must equal the independently
computed values exactly; the receipt cannot select a verification branch.
