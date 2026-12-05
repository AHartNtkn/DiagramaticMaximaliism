# Completed authored controls

These four controls were selected by the method's author. They test changes of purpose, genuine policy ambiguity, the matching diagnostic supplied in the request, and unsafe reuse of a simplified inspection family. They are separate from the independently selected plant application. The drawings and selected answers are intentionally shown together here; the independent trial has its own answer-hidden reader.

Run `python3 build_controls.py` from the directory above to regenerate all native models, exact certificates, selected readings, checks, and SVG figures. Add `--pdf` to render the four A4 landscape pages with Inkscape and combine them with `pypdf`. The algebraic code uses the Python standard library. The complete comparison results are in `control-results.json`.

## 1. A changed choice policy creates a joint inspection

Native requests and settings are real numbers in [0,4]. A setting t serves a request d with tolerance ε if both t−d≤ε and d−t≤ε. The purpose asks whether both requests u and v can be served. The policy determines which existential setting variables are permitted.

Under separate retuning, the purpose is `exists t1,t2 . serves(t1,u) and serves(t2,v)`. Every pair (u,v) in [0,4]² is feasible: choose t1=u and t2=v. A square therefore exactly depicts the answer.

Under a common setting, the purpose is `exists t . serves(t,u) and serves(t,v)`. The inequalities constrain the same t. Adding t−u≤ε and v−t≤ε cancels t and gives v−u≤2ε. Reversing u and v gives u−v≤2ε. Together these are |u−v|≤2ε. The operation and coefficients follow from the common existential variable; the joint difference was not added to the native clauses.

These tests are sufficient as well as necessary. Set

\[
t=\max(0,u-\varepsilon,v-\varepsilon).
\]

Each candidate in this maximum is at most 4 because u,v≤4 and ε≥0. Each candidate is also at most u+ε and v+ε: this follows from nonnegative demands, ε≥0, and the two difference tests. Thus t lies in [0,4] and within ε of both requests. With ε=1 the diagonal band has width determined by |u−v|≤2; with ε=1/2 the new band is |u−v|≤1. The changed law moves the derived boundaries without changing the meaning of the axes or permitted-side convention.

The selected request P=(1/2,7/2) passes the independent setting purpose but fails the common setting purpose at tolerance 1: the first request requires t≤3/2, while the second requires t≥5/2. The selected request Q=(1,5/2) passes the common setting purpose at tolerance 1 (for example t=3/2), but fails at tolerance 1/2 because t≤3/2 and t≥2 would both be required.

The complete program derives all three sufficient families from native bounds and tolerance clauses, then compares them with the proved square/band criteria on 289 rational pairs per model, 867 decisions in total. Every accepted engine query also checks its native witness. Those samples check the implementation; the preceding bound argument proves the all-real statements.

![Separate settings and two common-setting tolerances](01-choice-policy.svg)

## 2. A genuine missing policy fact under the same verbal purpose

The exact native laws are 0≤d,t≤1 and t=d. The same verbal purpose is “handle every demand.” The mathematical relation alone does not specify the time at which the setting may depend on the demand. Both interpretations below respect the same native laws and verbal purpose.

| Policy | Quantified conclusion | Result and exact reason |
|---|---|---|
| Learn d before choosing t | For every d∈[0,1], there exists t∈[0,1] with t=d. | True, witnessed by the function t(d)=d. |
| Choose one t before any d is known | There exists t∈[0,1] such that for every d∈[0,1], t=d. | False: demand 0 forces t=0, while demand 1 forces t=1. |

The diagonal segment denotes exactly the native equality. The first policy reads each vertical demand line separately and selects its intersection. The second requires one horizontal setting to meet the diagonal at every demand value. The marks make the quantifier difference explicit. No finite sampling is used to prove the positive statement; its formula gives a setting for every d. Two endpoints suffice to refute the negative statement.

The attainable clarification is whether the setting may be chosen after the demand is known. The additional resource that makes the positive purpose achievable is permission to observe d and then set t. Both branches and both useful depictions are completed; an unanswered clarification request is not needed to finish the analysis. General alternating quantifier elimination is not claimed by this control.

![Two policies for the same native diagonal relation](02-policy-ambiguity.svg)

## 3. The supplied matching diagnostic

The request itself supplies the two permissions relations and the decisive union-of-neighbors inspection. This is a control, with no discovery credit.

The worker degree sequences are both (1,1,2,2), and the named-job degree sequences are both (2,2,1,1). The script enumerates all 24 permutations of the four jobs for each relation. A has no permitted bijection. B has the single permitted bijection (w1,w2,w3,w4)↦(a,b,c,d).

The obstruction in A has a direct two-line proof: w1 must receive a, and w2 must receive a, contradicting the requirement of different jobs. Its selected worker set {w1,w2} has a permitted-job union {a}; there are two workers and one eligible job. The same selected workers in B have union {a,b}. The drawn bold edges then supply a full native witness, not merely the absence of this one obstruction.

A chart retaining only individual counts identifies these two distinct incidence relations and loses the distinction needed by the purpose. Its repair is to retain the named worker-job edges and permit reading the union associated with a selected worker set. A conventional bipartite drawing of the full permission relation already does this. It is the stronger baseline and is not treated as defective. Crossings of permission edges do not denote additional worker-job incidences.

The continuous affine engine is not used to assert integer matching semantics. The dedicated finite permutation checker validates the required bijections directly.

![Two permission relations with the obstruction and assignment](03-supplied-matching-control.svg)

## 4. Why a bound update needs a sufficiency recheck

The native purpose varies real p and asks for a real x satisfying x≥p, x≤a, and x≤2. Cancellation generates p≤a and p≤2. The pair is sufficient: choose x=p. Hence the exact feasible set is p≤min(a,2).

Initially a=1. The inspection p≤1 implies p≤2, so omitting the latter is justified for that source. Change only the first native upper bound to a=3. Updating only the retained inspection gives p≤3, which is insufficient: p=5/2 passes it, but would require x≥5/2 and x≤2. Rerunning the full native construction restores p≤2 as the decisive boundary.

For fixed native coefficient vectors, raw cancellation weights can be reused across right-hand-side changes when their derivations were retained without bound-dependent pruning. The example does not refute that statement. It refutes reuse of a source-specific implication argument after the premise bound changes. The delivered engine reruns the complete construction for a changed source.

![A discarded bound becomes decisive after a native change](04-bound-change-pruning.svg)

## Physical and reading checks

All four SVG pages declare 297×210 mm and a smallest text size of 14 CSS pixels, equal to 10.5 points. The rendered PDF independently measures 841.8898×595.2756 points per page, minimum extracted font size approximately 10.5 points, and no text extent outside the page. All pages were rendered and visually inspected. An initially overlong matching title was shortened before final delivery; the unbounded rays in the last figure were given explicit continuation arrows and a statement that no lower bound is implied by the viewport.

The measured minimum painted gap between distinct point/node ports is 89.56 mm, 26.89 mm, 19.71 mm, and 53.31 mm on pages 1–4 respectively. Intended incidences are exempt. On page 1 the closest nonincident query-to-decisive-boundary distance is for Q in the tolerance-1/2 panel: the center-to-line distance is 64×(1/2)/√2 CSS pixels. Subtracting the 5.75-pixel painted marker radius and the 1-pixel half-stroke leaves approximately 4.20 mm. The other selected nonincident query-to-boundary distances are greater. Exact labels and arithmetic determine the mathematical decisions; these physical checks concern the selected readings.

The serialized PDF audit also records 33 axis-label pairs painted twice at identical positions on page 1. Both paint operations count toward literal text-operation totals; they express the same labels and do not change a reading. See [DELIVERY-AUDIT.md](../DELIVERY-AUDIT.md).

The drawing of a continuous diagonal is an exact labelled relation, not a claim that finite pixels distinguish arbitrary adjacent real numbers. No reader timing experiment was performed for these authored controls.
