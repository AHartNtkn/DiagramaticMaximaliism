# Q182 round 05 — Mathematical comparison and scope audit

## 1. Decision and scope of this review

The construction establishes a complete selection procedure for its declared finite relational input language. Its advance is an explicit, terminating search that chooses a locally checkable proof plan and its prescribed table geometry, together with a proof that every recognized input has such a plan. It does not establish a new proof calculus, a shorter mathematical proof, a minimum over all possible diagrams, or a measured comprehension advantage.

The two applications exhibit a material but limited distinction. A must reconcile two native obligations using the same values of `x` and `y`; its selected first operation is an exact common-coordinate JOIN. B has one native obligation and establishes its complete domain coverage by CASE. Both selected certificates subsequently use the same exhaustive partition of the two universal inputs and a selected witness in each part. Thus the evidence is **compatibility plus partition versus partition alone**, not two unrelated ways of covering the universal domain. The compatibility difference is substantive: separate satisfiability of A's two obligations does not imply their conjunction, as the changed equation demonstrates below. It should not be described as discovery of a limiting argument, an invariant, or symbolic linear algebra.

This review used the frozen procedure, discovery theorem, native briefs, and the A/B main reader and compiled artifacts. It did not inspect `withheld/audit` or `withheld/reader`. It is a technical review after release of the examples, not the separate test of a reader who receives only the selected figure. No frozen code was changed.

## 2. Direct proof of A and its nearby failures

Write all arithmetic in this section modulo 3. The native claim is

\[
\forall a\,\forall b\,\exists x\,\exists y:\quad
x+y=a\quad\land\quad x-y=b.
\]

Because \(2\cdot2=1\pmod3\), choose

\[
x=2(a+b),\qquad y=2(a-b).
\]

Then \(x+y=4a=a\) and \(x-y=4b=b\). Both choices use only the already observed inputs \(a,b\), so this proves the native sentence with its stated dependencies. Conversely, adding and subtracting the two equations forces \(2x=a+b\) and \(2y=a-b\). Multiplication by 2 therefore forces exactly these values. The witness pair is unique for each input pair.

The complete native witness table is:

| \(a\) | \(b=0\): \((x,y)\) | \(b=1\): \((x,y)\) | \(b=2\): \((x,y)\) |
|---:|---:|---:|---:|
| 0 | (0,0) | (2,1) | (1,2) |
| 1 | (2,2) | (1,0) | (0,1) |
| 2 | (1,1) | (0,2) | (2,0) |

### What the selected figure adds to the two atomic tables

The first native table has columns \((a,x,y)\), the second \((b,x,y)\). A joined row exists precisely when one row from each table has identical values in **both** columns `x` and `y`. The displayed JOIN lists the exact common key, both source-row references, and the resulting \((a,b,x,y)\) row. It produces the nine rows in the table above. Checking all nine common keys establishes the joint relation; checking the full \(a,b\) partition establishes the universal coverage.

This is a substantive verification operation for the reader. The reader must check that the referenced source rows agree on the named common coordinates, that their other entries produce the stated joined row, and that every required input pair reaches a supported witness. A final true marker without those relationships would not supply this argument. The displayed source tables and row-reference lists do supply it.

The geometry is tabular alignment and exact row reference, rather than a newly invented spatial metaphor. A computed answer relation is displayed, but its derivation from the two atomic leaves is also displayed. The evidence for a row is therefore available independently of the search history.

### Changed equation: compatibility can fail

In A-v1 the equations are \(x+y=a\) and \(x+y=b\). Each equation separately has a solution for every value of its input: choose \(x=0\), \(y=a\) for the first and \(x=0\), \(y=b\) for the second. Their conjunction requires \(a=b\). The legal inputs \(a=0,b=1\) refute the universal conjunction.

This demonstrates the invalid inference that the main JOIN must prevent:

\[
(\exists x,y\;S(a,x,y))\land(\exists x,y\;D(b,x,y))
\quad\not\Rightarrow\quad
\exists x,y\;(S(a,x,y)\land D(b,x,y)).
\]

No release of additional observations can make A-v1 true on all input pairs, because the contradictory pair \((0,1)\) has no joint witness even after both inputs are known.

### Changed prefix: the unique witness may require a later input

A-v2 asks for \(\forall a\,\exists x\,\forall b\,\exists y\). Fix any first input \(a\) and any permitted early choice \(x\). The first equation forces \(y=a-x\); substituting into the second forces \(b=2x-a\). The universal player can choose another one of the three values of \(b\). That choice defeats every later \(y\). Thus no early function \(x(a)\) succeeds.

Moving the observation of \(b\) before the choice of \(x\) restores the main prefix and the successful formulas above. It reverses one existential/universal pair. Zero reversals retain the false original sentence, so this is minimal in the declared observation-release class. The repair changes the information contract; it is not a proof of the original prefix.

## 3. Direct proof of B and its nearby failures

Here arithmetic is ordinary integer arithmetic. Put \(s=a+b\). Since \(a,b\in\{-1,0,1\}\), the only possible sums are \(-2,-1,0,1,2\). The following five cases provide legal digits satisfying \(s=3c+d\):

| \(s\) | \(c\) | \(d\) | Check |
|---:|---:|---:|---|
| -2 | -1 | 1 | \(-2=3(-1)+1\) |
| -1 | 0 | -1 | \(-1=3(0)-1\) |
| 0 | 0 | 0 | \(0=3(0)+0\) |
| 1 | 0 | 1 | \(1=3(0)+1\) |
| 2 | 1 | -1 | \(2=3(1)-1\) |

Every legal \((a,b)\) yields one of these sums, and both inputs precede the two choices. This proves the native sentence. If two digit pairs satisfy the same sum, then

\[
3(c-c')=d'-d.
\]

The right side is an integer from \(-2\) through 2. Its only multiple of 3 is zero; hence \(c=c'\) and \(d=d'\). The witness is unique for each input pair.

The five-sum argument uses the arithmetic meaning of the native brief. The frozen planner does not invent the auxiliary variable \(s\) or this compression. Its selected certificate instead partitions all three values of \(a\), then all three values of \(b\), and selects the supported \((c,d)\) for each of the nine input pairs. That is a complete alternative proof because the declared domains are exact and finite.

### What the selected figure requires the reader to check

The single atomic relation lists all legal quadruples. At the first CASE, the three branch labels are exactly the declared domain of \(a\); restriction keeps the rows with the branch value. At the next universal CASE the three labels likewise exhaust \(b\). The existential CASE cards retain a supporting value of \(c\) and then \(d\). Those chosen values may vary between input branches because the prefix permits that dependence.

The reader checks the partitions and tuple restrictions, then follows a branch to recover its witness. This is a proof from complete atomic data. It is not evidence that a finite sample of an infinite domain is complete, and it is not a demonstration that arithmetic table construction is free.

### Changed carry domain and changed requirement

For B-v1, \(c\in\{0,1\}\) implies \(3c+d\ge-1\). The legal inputs \(a=b=-1\) have sum \(-2\), so no allowed output works. For B-v3, the added requirement \(c=0\) forces \(a+b=d\in\{-1,0,1\}\); either input pair \((-1,-1)\) or \((1,1)\) refutes the claim. Observing more input values cannot produce an output excluded by the domain or extra equation.

### Changed prefix and the false global-carry reading

B-v2 asks for \(\forall a\,\exists c\,\forall b\,\exists d\). Choose \(a=-1\). If the early choice is \(c=-1\), choose \(b=0\): the input sum is \(-1\), whereas \(3c+d\le-2\). If \(c=0\), choose \(b=-1\): the input sum is \(-2\), whereas \(3c+d\ge-1\). If \(c=1\), choose \(b=-1\): the input sum is \(-2\), whereas \(3c+d\ge2\). Every possible early carry is defeated. Moving \(b\) before \(c\) restores the main claim at one reversed pair, again minimally.

Even in the main claim, one carry cannot serve every input pair: \((-1,-1)\) forces \(c=-1\) and \((1,1)\) forces \(c=1\). Requiring a common carry across these different universal branches would strengthen the claim and make it false. This is the counterpart of A's compatibility issue: common values are required across simultaneous obligations with the same binding, while choices after different observed inputs are permitted to differ.

## 4. The actual selection and its costs

The following numbers are recorded in the main compiled artifacts and can be reproduced by the executable check in Section 7. All diagram costs use the frozen inspection-record tariff; they are not time measurements.

| Quantity | A | B |
|---|---:|---:|
| Arithmetic checks for the supplied atomic-table translation | 54 | 81 |
| Source leaf charge | 72 | 45 |
| Selected operation-card charge | 316 | 178 |
| Selected total charge | **388** | **223** |
| First-move alternative with its optimal continuation | CASE: 547 | EXISTS: 317 |
| Full-join then inner-elimination fallback | 530 | 365 |
| Selected operation nodes | 23 | 22 |
| Selected local operations | 1 JOIN, 22 CASE | 22 CASE |
| Terminal successful input branches | 9 | 9 |
| Evaluated search states | 300 | 179 |
| Cached canonical relation tables | 421 | 179 |
| Exported proof nodes, including terminals | 32 | 31 |
| SVG panels, including the source/legend panel | 33 | 32 |

For A, eliminating the innermost \(y\) at the initial state is inadmissible because both unmerged atoms constrain it. The two applicable initial choices are a JOIN and an outer CASE. The optimizer selects the JOIN first because 388 is less than the minimum 547 among plans beginning with the outer CASE. For B, the applicable initial choices are the outer CASE and elimination of the inner \(d\). The optimizer selects CASE because 223 is less than 317. These are real decisions made by the same recurrence. They do not rely on a flag identifying modular algebra or ternary arithmetic.

The 22 CASE operations in each main certificate are one root universal split, three second-input universal splits, nine first-output selections, and nine second-output selections. This exact common structure is why the mechanism distinction must be stated narrowly.

The arithmetic translation charge is separate from the diagram tariff. A checks the 27 triples for each equation; B checks the 81 quadruples. These finite checks establish which atomic tuples are true. They do not by themselves establish whether every input pair has a compatible output or whether a changed prefix permits its selection. Nevertheless, especially for B's single equation, the supplied table already performs substantial solution enumeration. The package cannot claim to discover that table from unformalized prose, nor exclude its production from the cost of starting with the equations.

Teaching must establish named-coordinate identity, typed values, complete positive-tuple semantics, the quantifier/dependency convention, and the used inference rules. Main A requires JOIN and CASE; main B requires CASE. General use of the procedure additionally requires PRODUCT, EXISTS, FORALL and VACUOUS. The frozen charge counts rule headings and declared values but does not measure the work of learning these conventions.

Readback has its own task: for one supplied input pair, inspect the relevant branch and recover two legal output values; for universal verification, inspect every required branch and its supporting native memberships. Each main compiled strategy audits all nine universal input pairs. A human reader need not inspect the optimizer's 300 or 179 explored states. Conversely, those producer computations are not free merely because they are withheld from the reader. The retained table copies and branches are charged; actual pixel area, literal label length, scrolling and human verification time are not modeled by this tariff.

## 5. Strong prepared-calculus comparison

There is no defined maximum over every possible graphical calculus and every possible cost model. A fair strong comparison here is a prepared exact relational/decision calculus with named-coordinate tables, natural join, Boolean quantifier folds, case restriction, complete source provenance, and the same admissible dependencies. Give it the identical atomic tables **and** the identical native arithmetic briefs. Permit it to choose its order by the same finite optimizer, rather than forcing a fixed elimination order or asking a human to guess a join order.

This comparator can reproduce every selected Q182 certificate exactly. The proof is structural: translate each native leaf to the identical table; each JOIN or PRODUCT to the identical relation operation; each EXISTS or FORALL to the identical Boolean fold; each CASE to the identical decision node; and each VACUOUS or terminal step to the identical rule. Induction on the certificate preserves every relation and native binding. With the same tariff it preserves every local charge, so it preserves the total charge. If this prepared calculus searches the same admissible plans, the candidate sets and their minima coincide: 388 for A and 223 for B. A calculus admitting additional sound compressions may have a smaller minimum.

Thus the 530 and 365 fallback costs are useful internal baselines, but they are **not** the strongest prepared comparison. The proposed method has no demonstrated advantage over an equally optimized prepared calculus. In fact, its inference grammar is precisely such a prepared finite calculus. What has been supplied is the missing complete, bounded, native-input-to-selected-proof procedure; the designer is no longer required to select a native theorem solver or manually choose a proof device. Calling that algorithm “prepared” does not invalidate its construction, and calling it “discovery” does not make its primitive rules novel.

Under the richer arithmetic source access, the direct proofs above are more concise than the generated panel sequences. A modular linear-equation calculation gives two formulas and two substitutions for A. B reduces to five sum cases and a coverage argument. A prepared diagram using a complete 3-by-3 input grid with one witness pair in each cell could also eliminate the repeated variable-by-variable CASE panels, provided its native row evidence and completeness convention are retained. This layout is outside the frozen grammar, so the optimizer's minimum does not rule it out. No claim about the best human figure follows from the reported tariff minima.

The teaching comparison is equal as well. A reader of the direct A proof must know modular arithmetic and why multiplication by 2 reverses doubling modulo 3. A reader of the relational proof must know named-coordinate equality and exact quantifier rules, and must recover the arithmetic warrant by trusting or checking the source-table translation. A reader of direct B needs integer equality and the five-sum coverage argument; a reader of the generated B proof needs exhaustive-domain CASE and the atomic-table interpretation. There is no measured conversion between these different learning and checking tasks, so no numerical superiority is asserted.

## 6. Generality, remaining limits, and the materially different-reason test

The proof of coverage beyond A/B is the state invariant and complete fallback, not the existence of two successful examples. For every recognized sentence, the rank increases along each recursive edge, at most 9,308 abstract states exist, and joining all atoms then eliminating the prefix always terminates. Every allowed local operation preserves the exact quantified semantics. The dynamic-programming induction then proves minimum cost in the grammar, while the local reconstruction proves a witness strategy or counterstrategy respecting the original prefix. These arguments apply before the successful or failing answer and its selected form are known.

This is a substantive advance over a list of native theorem solvers followed by an unimplemented instruction to choose one. The native author supplies complete relations and a dependency prefix; the algorithm determines the compatible bindings, branch organization, elimination sequence and retained certificate. It also distinguishes false native claims from failed information contracts by a checked counterstrategy, and the fixed repair enumeration decides its specific observation-release class.

The A/B evidence meets the compatibility-versus-decomposition criterion in this precise sense: A requires one simultaneous assignment to two distinct native relations, and B requires a complete partition of the input tuples of one relation. The common-coordinate JOIN in A is a mathematical warrant absent from B, not a relabeling of B's CASE. A-v1 proves that deleting this warrant yields a false inference. However, A still needs the same complete input partition as B. The evidence does not support a stronger claim that their whole proof architectures or their final universal-coverage principles are unrelated. That stronger claim should be removed rather than inferred from different root-operation names.

No remaining correctness gap was found for the declared finite range. The substantive limits are stated rather than hidden: arbitrary native prose is not translated automatically; arithmetic structure is not exploited by the planner; arbitrary partial-observation architectures are not accepted as prefixes; arbitrary infinite claims are not inferred from finite samples; the figure grammar excludes many sound compressions; and the tariff is not a model of human comprehension. The separate reader review is still required to establish what an actual reviewer recovered from the supplied artifact. This mathematical audit does not substitute for that review.

In particular, the compactness discriminator in the request lies outside the executable promise. A finite sample list is not a complete relation for all real points, and the syntactic recognition test does not admit it as one. The method therefore makes no inference from those indistinguishable samples. It closes the prospectively declared finite synthesis problem, not the unrestricted problem of discovering visual arguments for every mathematical subject.

## 7. Runnable evidence for the reported main results

Run the following from the directory containing `q182_synthesis.py`. It checks the frozen engine hash, independently reconstructs the atomic tables from the native equations, recomputes both selected plans, compares their root alternatives and costs with the saved artifacts, and verifies the direct witnesses and their uniqueness. It does not open either withheld review directory or alter frozen files.

```sh
python3 - <<'PY'
import hashlib
import itertools
import json
from pathlib import Path
from q182_synthesis import Native, Planner, audit_reader_cost

expected_hash = '2fd3a16e167056c0dba984de9a69100a107f035ece4481f7c72d428497ad6643'
assert hashlib.sha256(Path('q182_synthesis.py').read_bytes()).hexdigest() == expected_hash

expected_totals = {'a-main': 388, 'b-main': 223}
expected_fallbacks = {'a-main': 530, 'b-main': 365}
for name in ('a-main', 'b-main'):
    saved = json.loads(Path(f'demonstrations/{name}-compiled.json').read_text())
    source = saved['native']
    atoms = {a['id']: {tuple(r) for r in a['rows']} for a in source['atoms']}
    if name == 'a-main':
        values = range(3)
        assert atoms['sum'] == {
            (a, x, y) for a, x, y in itertools.product(values, repeat=3)
            if (x + y - a) % 3 == 0
        }
        assert atoms['difference'] == {
            (b, x, y) for b, x, y in itertools.product(values, repeat=3)
            if (x - y - b) % 3 == 0
        }
        for a, b in itertools.product(values, repeat=2):
            solutions = {
                (x, y) for x, y in itertools.product(values, repeat=2)
                if (x + y - a) % 3 == 0 and (x - y - b) % 3 == 0
            }
            assert solutions == {((2 * (a + b)) % 3, (2 * (a - b)) % 3)}
    else:
        values = (-1, 0, 1)
        assert atoms['sum_equation'] == {
            (a, b, c, d) for a, b, c, d in itertools.product(values, repeat=4)
            if a + b == 3 * c + d
        }
        witness = {-2: (-1, 1), -1: (0, -1), 0: (0, 0), 1: (0, 1), 2: (1, -1)}
        for a, b in itertools.product(values, repeat=2):
            solutions = {
                (c, d) for c, d in itertools.product(values, repeat=2)
                if a + b == 3 * c + d
            }
            assert solutions == {witness[a + b]}
    fresh = Planner(Native(source)).compile()
    assert fresh['truth'] is True
    assert fresh['selected'] == saved['selected']
    assert fresh['first_moves'] == saved['first_moves']
    assert fresh['selected']['total_cost'] == expected_totals[name]
    assert fresh['fallback']['total_cost'] == expected_fallbacks[name]
    audit = audit_reader_cost(fresh['reader'])
    assert audit['total_cost'] == expected_totals[name]
    assert fresh['strategy']['respects_original_prefix'] is True
    assert fresh['strategy']['checked_opponent_plays'] == 9
    print(name, json.dumps({
        'total': fresh['selected']['total_cost'],
        'fallback': fresh['fallback']['total_cost'],
        'first_moves': [(m['op'], m['total_cost']) for m in fresh['first_moves']],
        'operations': audit['operation_counts'],
        'search': fresh['search'],
        'native_equations_and_unique_witnesses': 'checked',
    }, sort_keys=True))
PY
```

### Evidence files

- `Q182-05-procedure.md`: prospective recognition conditions, grammar, tariff and repair class.
- `Q182-05-discovery-theorem.md`: semantic invariant, termination, completeness, minimum selection, readback and limits.
- `Q182-05-code-freeze.json`: procedure and implementation hashes recorded before the independent inputs were opened.
- `withheld/native/native-briefs.md`: equations, dependency changes and atomic translation charges.
- `demonstrations/a-main-compiled.json` and `demonstrations/b-main-compiled.json`: selected plans, all applicable first moves, fallback, readback and search counts.
- `demonstrations/a-main-reader.json` and `demonstrations/b-main-reader.json`: selected local certificates with search history omitted.
- `demonstrations/a-main-render-checks.json` and `demonstrations/b-main-render-checks.json`: local certificate checks and complete panel inventories.

