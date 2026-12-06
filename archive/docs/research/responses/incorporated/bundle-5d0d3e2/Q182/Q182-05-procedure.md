# Q182 round 05 — Prospective proof-and-figure synthesis procedure

This procedure fixes the native range, inference grammar, visual operations, search and cost before the two independent native claims are supplied. No theorem-specific recognizer or solver-selection flag is permitted.

## 1. Native promise and recognizable bounds

The executable range consists of closed prenex finite relational sentences

    Q1 x1 ... Qn xn . (A1 and ... and Ak),

where each Q is forall or exists, each variable has an explicitly enumerated nonempty domain of one to three distinct values, n is at most four, and k is at most five. Zero variables and zero atoms are allowed. Every variable is bound exactly once. Every atom is an explicit finite relation on a listed subset of the variables. It lists all its true tuples; absent tuples are false. Nullary relations are allowed. Atom scopes and tuples are native data, not a proposed decomposition into independent proofs.

Values may be integers or strings, with typed equality and no duplicate values. The same variable name always denotes the same binding wherever used. A native arithmetic or combinatorial description may be supplied as motivation, but the complete atomic tables are the checked evidence; any translation to those tables must be independently checked and charged.

Quantifier order is the information contract. An existential choice may depend on all preceding universal values, and not on later ones. Earlier existential choices are retained. This range does not silently accept arbitrary incomparable observation restrictions. Such restrictions require an explicit finite strategy-entry compilation whose resulting sentence must meet these bounds, or are outside this executable input contract.

Input recognition checks only finite syntax, domain completeness, binding and tuple typing, and the stated size bounds. It does not ask which proof technique will work or whether the sentence is true. The mathematical construction below generalizes to arbitrary finite n,k and finite nonempty domains, at potentially much greater cost. No termination test for arbitrary source programs is assumed.

For every recognized input, the procedure terminates with a checked positive proof and witness strategy, or a checked negative proof and counterstrategy. It also returns the least-cost diagram plan in the fixed grammar and cost below. It does not promise a short diagram, an unbounded mathematical theorem from samples, or a uniquely best physical picture.

## 2. General physical and reader resources

The reader can inspect finite tables, compare named values, align equal coordinate values, select a marked alternative, check every member of an explicitly finite domain, and follow labelled references between finitely many panels. Arbitrarily many finite panels are permitted within the output bound. Scrolling or indexed pages do not discharge omitted cases.

Original atom tables are the only native leaves. A computed global witness relation or verdict cannot become an unexplained leaf. Every derived table retains its generating operation and references to its inputs. The producer may compute all denotations during search; the selected reader artifact must expose the local operations that establish them.

Each operation has a fixed visible realization:

* JOIN aligns equal values on every common live coordinate. Rows with inconsistent common values cannot be combined. The diagram shows child rows, their common-coordinate groups and every compatible joined row.
* PRODUCT is a join with no common live coordinate. A chosen row from each side combines by tuple concatenation, with the two coordinate sets explicitly disjoint.
* EXISTS groups rows by surviving coordinates and exposes the eliminated-coordinate alternatives. One supporting value suffices, and the support is retained for witness recovery.
* FORALL places every declared value of the eliminated coordinate against the same surviving tuple. The tuple survives only if all columns are supported. This preserves one common outer choice.
* CASE makes a branch for each required value of the next outer variable. Universal positive and existential negative proofs retain every branch; existential positive and universal negative proofs retain a justified selected branch. The full declared domain and the quantifier remain visible.
* VACUOUS removes a variable absent from every live factor, explicitly using nonemptiness of its domain. An irrelevant existential choice is recovered by a declared default value.

These are general table, equality, grouping and branching operations, not a menu of matching, compactness, permutation, linear-algebra or other native theorem solvers. The search determines which composition, common interfaces and case organization to use.

## 3. Search state and invariant

A state (alpha,e,P) records:

* alpha: an assignment to an outer prefix of the original quantified variables;
* e: the number of variables already eliminated from the inner suffix;
* P: a partition of source-atom identifiers into current factor bags.

The fixed outer prefix and eliminated inner suffix do not overlap. Every eliminated variable's complete atom support must lie in one bag, unless that support was empty. A bag retains its source provenance, its live scope and its exact relation after the indicated restrictions and inner eliminations.

The conjunction of the current factors, under the remaining quantifier prefix, is equivalent to the original sentence restricted by alpha. Combining factors never gives a repeated native variable different values. Elimination never drops a variable while a second factor still constrains it.

## 4. One exact recurrence chooses the plan

At every valid state enumerate all of these applicable moves:

1. Merge any two bags by natural join. Mark the operation PRODUCT exactly when their live scopes are disjoint, otherwise JOIN. All shared coordinate names are aligned.
2. Eliminate the next innermost remaining variable only when all factors mentioning it have already been merged into one bag. Apply EXISTS or FORALL according to the original prefix. If no factor mentions it, apply VACUOUS.
3. Split on the next outermost remaining variable. Restrict all current factors to each domain value and recursively synthesize each branch. For a universal, truth is conjunction of branch truths; for an existential, truth is disjunction. A positive forall or negative exists certificate keeps every branch; a positive exists or negative forall certificate may select the least-cost decisive branch. Retain its native choice.

If no variables remain, merge remaining bags to one nullary conjunction. Its single empty tuple means true; an empty relation means false. With no atoms, the conjunction is true, with all quantifiers handled by nonempty-domain vacuity.

For each move recursively obtain a checked continuation. Choose the minimum charged certificate cost, then the fewest operation nodes, then lexicographic canonical serialization as a deterministic tie-break. The recurrence computes truth as well as the proof; it does not call an external truth or theorem-proving oracle. Memoization is permitted but does not remove the cost of duplicated branch panels from the output.

The rank |alpha|+e+(k-numberOfBags) increases on every merge, elimination or branch. For n<=4, d<=3, k<=5 there are at most

    Bell(5) * sum(i=0..4) (5-i)*3^i = 52*179 = 9,308

abstract states, before excluding invalid states. Each has at most ten merge choices, one inner elimination choice and one outer case choice. Full native truth-table and strategy enumeration may be used as an independent checker, not as a substitute for this recurrence or as a diagram leaf.

## 5. Fixed charged cost

For a relation F on live scope S, define

    T(F) = (|S|+1) * max(1, number of true tuples in F).

This charges one truth/empty marker and the coordinate-value positions per displayed row. Native leaves are charged once initially. Operation cards charge their displayed inputs again when copied. Each card additionally costs one rule heading. Let V(S) be the product of the declared domain sizes over S, with V(empty)=1.

* Merge F,G to J: cost 1 + T(F)+T(G)+T(J) + 2*|J| + |scope(F) intersection scope(G)|. The last terms charge compatible-pair connectors and common-coordinate keys. PRODUCT uses the same formula with an empty key.
* Eliminate x from F to G: cost 1 + T(F)+T(G) + V(scope(F) without x)*|D_x| + |D_x|. The full domain-value grid and its column labels are charged even for an existential witness.
* VACUOUS x: cost 1+|D_x|.
* CASE x: cost 1+|D_x| plus, for every retained branch, the sum of T(F restricted to x=value) over the current factors, and the complete recursive cost of that branch. No cost saving is credited merely because different branch panels have equal data. Decisive branches omitted under the quantifier rule need not be printed; the retained choice and full domain still are.

This is an explicit inspection-record objective, not an empirical model of human effort or pixel area. Rule teaching and the original native interpretation must also be disclosed. The minimum claim is relative to this declared grammar and objective only.

## 6. Completeness, readback and limits

A complete plan always exists: merge all source atoms, then eliminate the entire prefix from the inside outward. Nonempty domains justify moving a quantifier past factors in which its variable is absent. Alternatively, full outer case expansion is complete. Consequently the success range is specified before the selected plan's mechanism is known.

For a true root, recover a witness strategy by reversing the selected operations: restrict a joined tuple to each child with identical common coordinates; at an existential projection choose a retained supporting value; at a universal intersection use the same surviving tuple in every value column; at cases follow the actual universal input or the displayed existential choice. Irrelevant choices use their declared default. The original prefix determines which values may be used at each choice.

A false root has dual readback: select a failing conjunct or universal value, and retain all required existential alternatives. The counterstrategy and the resulting failed native atom must be checked on all opponent choices in the finite domain.

The method can fail to produce a short picture while still providing its complete finite certificate. It rejects inputs outside the stated syntax or resource bounds without a mathematical verdict. It does not infer continuity, compactness, induction, or coverage of an infinite family from finite samples.

## 7. Fixed nearby-change and repair tests

For each independent application, require a fresh native universal input or consequence, a changed hypothesis or relation, and a tempting false reading. Run the unchanged recurrence on each changed native sentence.

For a failure caused by choosing before observing, the permitted repair class is explicit: keep domains and atoms fixed and move a universal observation earlier than an existential choice. Preserve relative order among universals and among existentials. Enumerate these observation-release prefix orders, charge the number of reversed existential/universal pairs, and choose the least such charge yielding a true sentence. Run the same diagram planner on the repaired sentence. If even all universal observations before all existential choices is false, this repair class cannot supply a witness. The repaired sentence is a different information contract and must be labelled as such.

Other changes must be declared as native premise changes rather than silently treated as improvements to the same claim. A checked counterstrategy or incompatible observation fibre is an information or mathematical obstruction. Unsupported input, a resource limit, or inability to find a prettier plan is not that obstruction.

## 8. Independent applications and second-designer test

After this procedure is frozen, an independent author supplies at least two native claims in the declared range, with proof devices and geometry withheld. The author may know the procedure and is not claimed to be historically blinded. Separate expected results are withheld from the constructor.

The generic implementation and generic renderer must be frozen before their authors inspect those native examples. A second operator receives the native input and fixed run command, with no device hint or per-example patch, and generates the selected plan and figure. Record hashes, every candidate first move and its certified cost, the selected operations and the complete-fallback cost. The two successful applications must exhibit materially different coverage relationships selected by this same recurrence. If they do not, report that failure of the test rather than reclassifying identical mechanisms.

The reader-review artifact gives only native tables, conventions and the selected local proof operations. It withholds the producer's search alternatives and derivation. A separate reviewer uses it to obtain fresh native evidence and to identify a changed-case failure. Native enumeration checks that evidence independently.

Compare direct symbolic reasoning, the strongest prepared graphical calculus for each inference, and the generic full-table fallback under the same source access. Charge native-to-table translation, plan search, figure construction, teaching and witness readback. No novelty of the primitive calculus, empirical comprehension advantage or unique best layout is claimed.
