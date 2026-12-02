# Dynamic proof repair input and certificate schema

The executable profile is **one real parameter, rational scalar constructor DAGs,
finite supplied hypothesis and guard vocabularies, and bounded DAG and decision-list
grammars**. This file specifies that profile; `PROOFS.md` proves its guarantees and
gives the hypotheses and counterexamples that delimit these guarantees.

## 1. Running the implementation

Python 3.10 or later, standard library only. From the extracted directory:

```bash
python3 engine.py probes/02_three_way_pareto.json -o certificate.json
python3 checker.py probes/02_three_way_pareto.json certificate.json
python3 -m unittest discover -v
python3 run_probes.py
```

`engine.py` imports the supplied `arith.py`. `checker.py` implements its own
arithmetic, expression compiler, exhaustive search, and verification; it imports
neither of those files. Engine exit code 0 means `CERTIFIED`; exit code 2 means
`INCONCLUSIVE` or `INVALID_INPUT`. Checker exit code 0 means the submitted result
was accepted; inspect its `status` and `claims_verified` before interpreting an
accepted incomplete-result envelope as a mathematical result.

Python APIs:

```python
import engine
import checker

certificate = engine.solve(specification)
verification = checker.check(specification, certificate)
```

## 2. Exact numbers and expression syntax

All numerical JSON values are integers or strings such as `"-7/3"`. Decimal and
exponent notation are rejected; JSON floating-point values are rejected, including
in metadata. Output rational strings are canonical `Fraction` strings. Booleans
are formulas, never numeric constants. Polynomial coefficients in output root
descriptors are listed in ascending degree order.

Expressions have the following algebraic grammar. `q` is a rational literal,
`name` is a declared variable identifier, and `n` is a nonnegative JSON integer.

```haskell
Expr = Rational q
     | Var name
     | Add Expr Expr | Sub Expr Expr | Mul Expr Expr | Div Expr Expr
     | Neg Expr | Pow Expr n
```

The concrete JSON forms are:

| Expression | JSON |
|---|---|
| Rational number | `2`, `"2"`, `"-3/5"` |
| Variable | `["var", "t"]` |
| Addition | `["add", e1, e2]` |
| Subtraction | `["sub", e1, e2]` |
| Multiplication | `["mul", e1, e2]` |
| Division | `["div", e1, e2]` |
| Negation | `["neg", e]` |
| Power | `["pow", e, n]` |

Every syntactic division contributes a definedness obligation before cancellation.
Consequently `t/t`, `0*(1/t)`, and `(1/t)^0` all remain undefined at `t=0`.
`0^0` is assigned the polynomial value 1 when its base expression is defined.
An identically zero divisor gives an everywhere-undefined expression, not a valid
shortcut through algebraic cancellation.

Formulas are booleans, comparisons `[relation, e1, e2]`, or Boolean combinations.
Relations are `eq`, `ne`, `lt`, `le`, `gt`, and `ge`. Boolean forms are
`["and", f1, ...]`, `["or", f1, ...]`, and `["not", f]`. Empty conjunction is true;
empty disjunction is false.

Formula semantics is **strict**: every expression in the formula must be defined,
including an expression in an unselected disjunct. Thus
`["or", true, ["eq", ["div", 1, "0"], 1]]` is false under this semantics.
The `not` operator negates the Boolean value only after all expression-definedness
obligations are established; negating an undefined comparison does not make it true.

## 3. Specification fields

The top-level JSON value is a dictionary with the following fields. Unknown
top-level fields are inert metadata. All dictionary identifiers are nonempty
strings. Constructor, policy, hypothesis, candidate, and node records permit only
their documented keys.

| Field | Required? | Meaning |
|---|---|---|
| `schema` | Yes | Exactly `"q115-v1"`. |
| `parameters` | Yes | A list with one nonempty identifier other than `out`; two or more parameters produce `INCONCLUSIVE`. |
| `base_domain` | Yes | Formula defining the fixed base set \(D_0\). |
| `axioms` | No; `{}` | Dictionary of named optional premise formulas. Nominal \(D=D_0\cap\bigcap_a a\). |
| `claim` | Yes | Premise-only quantifier-free formula \(\phi(t)\). |
| `witness_condition` | No; `true` | Formula in the parameter and the reserved variable `out`. |
| `terminals` | No; `{}` | Finite dictionary of polynomial expressions in the parameter. Division syntax is forbidden here. |
| `constructors` | Yes | Dictionary of constructor templates. An empty dictionary is permitted. |
| `policies` | Yes | Nonempty list of strictly increasing constructor sets; a single policy is allowed. |
| `candidate` | No; `null` | Submitted finite DAG to diagnose; its last node is its output. |
| `hypothesis_atoms` | No; `{}` | Dictionary of approved premise-only polynomial formulas. |
| `r1_candidates` | No; `"weakest"` | Use `"all_successful"` to compare all successful listed hypotheses, including stricter ones that require fewer named premises. |
| `hypotheses` | No; `[]` | Finite list of hypothesis formulas over approved atom identifiers. |
| `guards` | No; `{}` | Finite dictionary of premise-only polynomial formulas used as decision-list tests. |
| `limits` | No | Grammar bounds and operational limits below. |
| `start` | No | Exact rational starting parameter. If supplied, it must satisfy \(D\) and candidate validity. |

The nominal domain must have dimension one. Empty and zero-dimensional domains
produce `INCONCLUSIVE` for this profile, not a successful vacuous repair. A supplied
start requires a candidate and may lie at a valid isolated section; automatic
start selection requires a valid interval cell. Omitting the candidate permits
R2/R3 synthesis, but gives no candidate-valid drag start and no R1 repair.

### Constructor templates

```json
{
  "args": ["a", "b"],
  "value": ["div", ["var", "a"], ["var", "b"]],
  "requires": ["ne", ["var", "b"], 0]
}
```

`args` and `value` are required. `requires` is optional and defaults to `true`.
Formal argument names are distinct and differ from the parameter and `out`.
Constructor expressions can use the parameter and their formal arguments.
They cannot directly reference arbitrary previously constructed nodes.
The template defines a partial rational function: all argument computations,
division obligations, and the instantiated `requires` formula must hold.

No constructor is trusted because of its name. Its value and precondition are
interpreted as the supplied algebraic definition. The checker verifies the
resulting construction and claim; it does not infer that a named constructor has
some additional geometric theorem attached to it.

The only removable axioms are the named formulas in `axioms`. Ordered-field
arithmetic remains the fixed underlying theory. Constructor preconditions are
mandatory execution conditions, not removable named axioms.

### Policies

```json
[
  {"id": "base", "constructors": ["chart0", "chart1"]},
  {"id": "upgrade", "constructors": ["chart0", "chart1", "total"]}
]
```

Policy identifiers are distinct. Constructor lists have no duplicates, refer only
to declared templates, and form a strict inclusion chain. The first is the base
policy. A program receives the least listed policy admitting all of its operations.
Power comparisons use the actual constructor sets, not identifier spelling.

### DAGs and references

```json
{
  "nodes": [
    {"op": "multiply", "args": [{"terminal": "parameter"}, {"terminal": "parameter"}]},
    {"op": "multiply", "args": [{"node": 0}, {"node": 0}]}
  ]
}
```

Node indices start at zero. A reference is exactly `{"terminal": id}` or
`{"node": index}`; a node reference must point strictly backwards. Argument
counts match the template arity. The last node is the sole output. In this example
the two references in node 1 refer to the **same stored result** of node 0.

Synthesized DAGs have 1 through `max_nodes` nodes, and every node must be an
ancestor of the last node. A submitted candidate may exceed that bound and may
have nodes that are not ancestors of its output: every submitted node is still
executed and must be defined. Candidate holes, missing referenced nodes, or an
empty node list are invalid input. To synthesize from no candidate, omit it or
use `null`.

The finite grammar supplies no implicit terminal constants and no arbitrary
rational literals in argument lists. Numeric constants in constructor templates
and terminal definitions are fixed input syntax. Constructor templates remain
one node regardless of the number of arithmetic operators in their definitions.

### Hypothesis syntax

```json
{
  "hypothesis_atoms": {
    "nonzero": ["ne", ["var", "t"], 0],
    "positive": ["gt", ["var", "t"], 0]
  },
  "hypotheses": [
    {"id": "regular", "formula": ["atom", "nonzero"]},
    {"id": "positive_only", "formula": ["atom", "positive"]}
  ]
}
```

Hypotheses use only booleans, `["atom", id]`, and the Boolean constructors above.
Direct expression comparisons and claim references are rejected as
`UNAPPROVED_SYNTAX`. Atom definitions themselves are approved input data and
must be premise-only polynomial formulas. The engine enumerates the supplied
hypothesis list; it does not silently close that list under Boolean operations.
An unlisted disjunction is not an available repair.

## 4. Completeness universe and limits

| Limit | Default | Meaning |
|---|---:|---|
| `max_nodes` | 1 | Maximum synthesized DAG length; positive. |
| `max_branches` | 1 | Maximum decision-list tests; zero permitted. Tests = arms minus one. |
| `max_programs` | 10000 | Abort if exhaustive live-DAG enumeration would exceed this count. |
| `max_repairs` | 100000 | Abort if feasible recipe/support pairs exceed this count. |
| `max_cells` | 1000 | Abort if the common real-line decomposition exceeds this count. |
| `max_steps` | 200000 | Budget for charged search iterations and separately for the CAD kernel. |

Only the first two values define the repair language. The remaining values are
resource limits, never grounds for a negative existence conclusion. Standalone
arithmetic operations also have a 200000 charged-iteration cap. These are finite
operation counters, not bounds on integer bit lengths or elapsed time.

There is no fixed polynomial-degree cutoff. Every finite rational polynomial
degree is handled by the same arithmetic, subject to resources. General
multivariate CAD, quantified formulas, algebraic-function constructors such as
root selectors, arbitrary external proof calculi, unbounded rational-constant
search, and unbounded DAG synthesis are not implemented. The mathematical theory
in `PROOFS.md` distinguishes these limits from the decidability of real closed
field truth.

Enumeration order is deterministic: length increasing; constructor identifiers
sorted; terminal references sorted before preceding-node references; argument
tuples in Cartesian-product order. After discarding DAGs with non-ancestor nodes,
the remaining programs receive identifiers `p0`, `p1`, and so on. Syntactically
distinct programs remain distinct even when their values are semantically equal.

## 5. Repair semantics

For a program \(P\), let \(C_P\) be execution-definedness and let \(W_P\) be the
instantiated `witness_condition`. Its validity set is
\(V_P=C_P\cap W_P\cap\phi\), computed over the whole real line.

**R1:** Keep the submitted candidate and the base policy. Examine each supplied
hypothesis. Let \(S_H=D\cap H\). Reject in the following order:

1. `UNAPPROVED_SYNTAX`: formula is outside the declared hypothesis language.
2. `EMPTY`: \(S_H=\varnothing\).
3. `ZERO_DIMENSION`: \(\dim S_H=0\).
4. `DIMENSION_LOSS`: \(\dim S_H<\dim D\), reserved for the general policy.
5. `NO_RESTRICTION`: \(S_H=D\).
6. `CONCLUSION_EQUIVALENT`: the target truth set \(T=D\cap\phi\) is nonempty and
   proper, and \(S_H=T\).

Among admissible successful hypotheses \(S_H\subseteq V_P\), keep all
inclusion-maximal retained domains. Equal-domain aliases are retained. This is
the exact family of weakest hypotheses within the supplied list, reported as `r1_maximal`. The default Pareto computation uses these hypotheses. With `r1_candidates: "all_successful"`, it instead compares every admissible successful hypothesis against the other repair families on the full resource order.

The leakage condition is a declared exclusion rule, not a test of the author's
intent. It rejects a restatement with exactly the same truth set; it can also
reject a legitimate equivalent missing hypothesis. It does not reject every
stronger hypothesis implying the target, because every valid repair must imply
the target. Syntactic approval of atoms is part of the supplied specification.

**R2:** Keep all of \(D\), use base-policy DAGs, and enumerate every decision list
with 1 through `max_branches` tests from the declared guards. For tests
\(g_1,\ldots,g_k\), effective arms are
\(g_1,\neg g_1\wedge g_2,\ldots,\bigwedge_{i\leq k}\neg g_i\).
Every effective arm must meet \(D\); singleton arms are legal. Each selected
program must be valid on its effective arm. `branches` is \(k\), not \(k+1\).

**R3:** Keep all of \(D\), enumerate each globally valid synthesized DAG, and
assign its least allowed policy. A valid replacement within the base policy is
permitted; a policy upgrade is used only when required. An already valid program
is an allowed idempotent replacement. Mixed operations, such as simultaneously
strengthening a hypothesis and upgrading the constructor policy, are outside this
three-family grammar.

For every recipe, enumerate all inclusion-minimal subsets of named axioms that
still establish its obligations on `base_domain`. R1 retains its selected H in
this test; R2 retains its guards. This quantifies over the larger domain obtained
by **removing** omitted axioms, not merely over the nominal \(D\).

Compute the product order on

\[
 (D\setminus S_R,\;\text{branches},\;\mathcal C_R,\;\text{axiom support}).
\]

Sets are ordered by inclusion; branch counts by integer order. Dominance requires
at least one strict improvement and no worsening coordinate. No weighted score,
loss measure, loss-cell count, or support cardinality replaces these orders.
R1 is restricted to weakest hypotheses before this comparison: a stronger H with
different premise support is deliberately outside the canonical R1 candidate set.

## 6. Certificate fields

A completed result has `schema:"q115-certificate-v1"` and `status:"CERTIFIED"`.

| Field | Meaning |
|---|---|
| `cells` | Ordered exact decomposition of the whole real line. |
| `domain_cells` | Cells satisfying nominal \(D\). |
| `claim_cells` | Cells satisfying \(\phi\) on the whole real line. |
| `candidate` | `null` or its nodes and full-line `defined_cells`/`valid_cells`. |
| `programs` | Complete synthesized DAG list, IDs, least policies, and full-line masks. |
| `r1_candidates` | No; `"weakest"` | Use `"all_successful"` to compare all successful listed hypotheses, including stricter ones that require fewer named premises. |
| `hypotheses` | Every supplied H, retained-domain cells, admission reason, success, and failure cells. |
| `diagnosis` | Exact failure and validity masks below. |
| `r1_maximal` | Sorted IDs of every successful weakest H, including equal-domain aliases. |
| `frontier` | Every nondominated recipe/minimal-support pair. |
| `obstruction` | `null` if a repair exists; otherwise its exact scope and kind. |
| `drags` | One exact witness or stated affine-witness limitation for each failure-type/cell pair. |
| `search` | Counts of enumerated programs and feasible recipe/support pairs before Pareto filtering. |

All cell-ID lists are sorted. Hypothesis records follow input order. Frontier
records are sorted by canonical JSON key order. Unknown certificate metadata is
ignored; all specified mathematical fields are checked.

### Exact cells and points

Cell IDs are contiguous and alternate sector/section/sector, beginning and ending
with sectors. A sector is the open interval between adjacent roots, with the first
and last sectors unbounded. A section is one real algebraic root.

```json
{"id": 0, "kind": "sector", "sample": {"kind": "rational", "value": "-1"}}
```

An algebraic sample is specified as:

```json
{"kind": "algebraic", "poly": ["-2", "0", "1"], "lo": "1", "hi": "3/2"}
```

It denotes the unique root of \(x^2-2\) in the open interval \((1,3/2)\).
Section samples use a common monic squarefree polynomial. Their isolating intervals
are ordered, have nonroot endpoints, and do not overlap; every real root of that
polynomial must be listed. The engine uses the squarefree product of the relevant
semantic polynomials. The checker also accepts refinements with additional cuts,
after proving that every polynomial needed by every obligation has constant sign
on every cell. Numerical equality of isolation intervals is not required.

### Diagnoses

Let `def` and `val` be the candidate's full-line masks. Then:

| Diagnosis field | Set |
|---|---|
| `refutation_cells` | \(D\setminus\phi\) |
| `singularity_cells` | \(D\setminus\mathrm{def}\) |
| `proof_failure_cells` | \(D\cap\phi\cap\mathrm{def}\setminus\mathrm{val}\) |
| `valid_cells` | \(D\cap\mathrm{val}\) |
| `overlap_cells` | Refutation intersect singularity |

These are overlapping diagnostic flags, not an asserted three-set partition.
With no candidate, all candidate-specific masks are empty. Arbitrary semialgebraic
constructor preconditions can fail on intervals; `singularity_cells` need not
describe codimension-one walls.

### Repair record

```json
{
  "family": "R2", "hypothesis": null,
  "programs": ["p1", "p0"], "guards": ["zero"],
  "coverage_cells": [1, 2, 3], "loss_cells": [],
  "branches": 1, "policy": "base", "axiom_support": []
}
```

R1 uses `programs:["candidate"]`, an H identifier, no guards, and zero branches.
R2 lists each arm's program and each test's guard. R3 lists one synthesized program,
no H, no guards, and zero branches. Each support is an inclusion-minimal subset,
not merely a set of minimum cardinality. Multiple minimal supports produce
distinct records.

### Obstruction

`SEMANTIC_VOCABULARY` means \(D\cap\neg\phi\ne\varnothing\) and every admissible
listed H still meets that false set. It excludes every sound full-domain proof,
regardless of added constructors or branch bounds, and every allowed semantic
hypothesis repair. The exact cells provide the counterexamples.

`FINITE_GRAMMAR` means the complete declared three-family search has no repair.
It does not assert that a larger DAG bound, new guard, new H, mixed repair, or
different constructor policy could not work. The obstruction's `scope` records
`max_nodes` and `max_branches`; all other language data remain the input file.
The checker reconstructs the candidate universe and its failures from scratch;
it does not trust an unverified assertion that search was exhaustive.

### Drag records and exact meaning of failure to supply a segment

Every record has `failure` (`SEMANTIC_REFUTATION`, `CONSTRUCTION_FAILURE`, or
`PROOF_FAILURE`), `target_cell`, and `kind`. A cell with simultaneous semantic
and construction failure gets one record for each diagnosis.

* `SEGMENT`: `start`, `end`, and `coefficients:[a,b-a]` describe
  \(\gamma(s)=a+(b-a)s\), \(0\leq s\leq1\). Both endpoints are rational.
  `event` is an exact point in the target cell on that segment.
  `event_at_endpoint` states whether this point equals `end`. If the event is
  irrational it may lie strictly before the endpoint. Its exact parameter is
  \((\text{event}-a)/(b-a)\), which is determined algebraically by these fields.
  The checker verifies the whole closed segment lies in \(D\), not just its endpoints.
* `DISCONNECTED`: `start` is valid, but at least one intervening real-line cell
  is excluded from \(D\). The intermediate value theorem excludes every continuous
  legal path from that start to the target.
* `IRRATIONAL_BOUNDARY`: `start` and exact `event` are supplied; the target is
  an irrational section, the intervening interval lies in \(D\), and \(D\) does
  not continue past the target in the direction from the start. No affine segment
  with rational endpoints can reach it while staying in \(D\). This statement
  **does not exclude a nonlinear rational path** touching the boundary and returning.
* `NO_VALID_GENERIC_START`: no start was supplied and no candidate-valid interval
  cell exists. Isolated valid points are not ruled out. For an everywhere-false
  claim there is no valid point at all, so the original valid-start drag requirement
  is impossible.

The generated witness family is affine. The more general given-rational-path
verification theorem in `PROOFS.md` is mathematical; this input format does not
accept an arbitrary rational path or search for nonlinear paths.

## 7. Incomplete results and checker verdicts

An incomplete or invalid result has only schema, status, and a nonempty reason:

```json
{
  "schema": "q115-certificate-v1",
  "status": "INCONCLUSIVE",
  "reason": "only one real parameter is implemented"
}
```

It must not assert a frontier, obstruction, sign cells, diagnoses, or other
mathematical conclusions. `INVALID_INPUT` describes malformed global data; an
individual unapproved hypothesis is instead recorded as a rejected H.

Checker responses retain `valid` and `errors`, and additionally report:

| Situation | `valid` | `status` | `claims_verified` |
|---|---|---|---|
| Complete mathematical certificate verified | `true` | `VERIFIED` | `true` |
| Incomplete-result envelope accepted | `true` | `INCONCLUSIVE` | `false` |
| Invalid-input diagnosis independently established | `true` | `VERIFIED` | `false` |
| Mathematical or schema check fails | `false` | `REJECTED` | `false` |
| Independent verification is unsupported or exhausted | `false` | `INCONCLUSIVE` | `false` |

`valid:true` for an incomplete envelope is not a proof of the unperformed work.
The checker uses its own exhaustive enumeration and may itself refuse to certify
a result. No failure or limit is converted into a mathematical impossibility.
