# From a native feasibility purpose to inspections and a figure

## 1. The entry boundary and advance commitments

This guidance starts with a native static mathematical specification and a purpose stated using its quantities. It does not start with a transition system, an observation table, a selected sufficient statistic, a candidate list of task-specific probes, a selected drawing medium, or a native-to-auxiliary dictionary.

The complete constructive scope is this independently recognizable class: finitely many native real quantities; finitely many jointly affine equations and non-strict inequalities with constant rational coefficients; and a purpose asking which values of some native quantities can be attained by choosing values of the others while respecting every law. There may be infinitely many, even uncountably many, native assignments. No table of assignments or experiments is required. A source in ordinary mathematical notation is acceptable. If the source is prose, every step of its formalization must be exposed and checked; the theorem begins once that formalization is justified.

The general mathematical library supplied in advance consists of exact rational arithmetic, substitution, order, positive multiplication and addition of inequalities, finite conjunction, existential quantification, and cancellation of coefficients. The general graphical library consists of labelled positions, incidence, order, affine scales, straight level sets, regions, and line styles. These are substantial advance choices. The method does not invent arithmetic, the permitted inequality inference rules, or every possible graphical vocabulary. The specific combinations to inspect, their coefficients, native interpretations, acceptable sides, supporting native constraints and diagram intersections are not supplied.

The general construction works in any finite number of purpose quantities. Its complete simple drawing guarantee covers zero, one or two such quantities, or a declared two-dimensional affine section when only that section is the purpose. It does not silently substitute a two-dimensional slice for a higher-dimensional native question.

Jointly affine excludes an unknown multiplied by a varying parameter. Real variables cannot be silently replaced by integers or vice versa. Strict inequalities, arbitrary nonlinear functions, and choices made before an unknown future input require separate proof rules; do not claim this construction covers them merely because an example happens to work.

## 2. Derive the question's quantifiers before choosing an inspection

Write what successful understanding must let the reader decide or construct in native terms. Determine which native quantities the question varies and which may be chosen separately for each requested instance. Call their tuples u and x only after making this decision. The goal has the form

    admissible u = exists x . all native laws hold at (x,u)

This formalization is not an observation vocabulary. It says which native conclusion needs a reason. Preserve every domain, unit, range, equality and direction of inequality. An English phrase such as “can accommodate all requests” does not determine whether one setting must handle all requests or a setting may be chosen after each request is known. If both readings are admissible, record both quantified purposes. Identify the policy fact that would distinguish them. Do not settle that ambiguity by choosing the easier quantifier order.

The designer must produce a clause audit before constructing probes: native clause; literal affine formula; variable meanings and units; reason for its quantifier role; and whether it is an assumption or a consequence. A source-to-matrix transcription is an output of this audit, not a source attachment provided to make a preferred constructor succeed. Do not insert a resource total, cut inequality, spectral quantity, eliminated relation or other useful observation into that transcription unless the native source itself states it. Any such derived quantity must instead have a recorded derivation.

## 3. Use the purpose to ask what should cancel

A proposed inspection should decide something about u without needing an unknown successful choice of x. Start with an individual native law. If it still depends on an unchosen x, a direct reading of it does not decide admissibility. Ask what other native laws can remove that dependency while preserving a necessary implication.

Normalize a native equality to two opposite non-strict inequalities. Normalize other directions so every row says

    native affine expression <= native constant.

For an unknown z, separate rows giving lower bounds z >= L and upper bounds z <= U. A common z is possible only if each lower bound is at most each upper bound. Propose the inspection U-L >= 0 for every such pair, retaining rows independent of z. This is the operative proposal rule: pair native requirements whose coefficients of the hidden choice have opposite signs, rescale positively, and add them so that the choice cancels.

The evidence prompting this move is a failed attempt to infer feasibility from the individual requirements: each may have a satisfying choice, yet their required choice intervals can be disjoint. The new test asks whether the two demands on the same choice are compatible. Its rejection criterion is exact: a proposed combination with a negative inequality weight, an uncancelled hidden variable, an incorrect coefficient or a reversed comparison has no claimed warrant.

Apply the same rule to the remaining unknowns. At each step preserve:

- The two parent rows, their positive multipliers and the eliminated quantity.
- The resulting affine inequality and a vector of nonnegative coefficients over the normalized native rows.
- The zero-coefficient rows retained from the previous stage.
- The full upper/lower pairing inventory, including cases with no lower or no upper bound.

Each resulting inspection is a native-derived affine function, not a class name guessed from a familiar theorem. A short subject-specific description may become apparent from its native coefficients or support. Treat that description as an additional hypothesis: state what suggests it and verify it on the actual native formulas.

## 4. Why the generated inspections are sufficient

For one eliminated z, fix the other quantities. The rows independent of z must hold. If every lower bound is at most every upper bound, choose z as follows: the maximum lower bound if any exists; otherwise the minimum upper bound if any exists; otherwise zero. The paired inequalities ensure that this choice satisfies both sorts of bound. If a fixed z satisfies the original rows, every paired inequality follows by addition. Thus eliminating z preserves existential feasibility in both directions.

Repeat for all quantities whose values the native purpose allows one to choose. There are finitely many such quantities. One step creates only finitely many rows: with P positive, N negative and Z zero coefficients, at most PN+Z rows before exact duplicate removal. Therefore the construction terminates, although intermediate row counts and rational coefficient lengths can grow substantially. Do not call it polynomial-time or cost-free.

Let the final inspections be g_j(u) >= 0. Then, for every real u,

    all g_j(u) >= 0  iff  a native choice x exists.

Every failed g_j yields a native obstruction: multiply the indicated native inequalities by their nonnegative weights and add them. Hidden-choice coefficients cancel, leaving the violated inequality. Every accepted rational u yields a rational native witness by reversing the stored elimination stages and the bound selections above. Substitute that witness into every original clause. A final yes/no region alone does not satisfy a purpose asking for a native construction unless this lifting is also supplied.

Zero rows are significant. A contradictory constant inequality means no assignment is feasible. A true constant inequality is vacuous. If no nonconstant inspections remain and no contradiction exists, every purpose tuple is admissible. A one-sided bound does not produce a fictitious opposite bound. An equality can leave a lower-dimensional feasible set. Preserve these cases.

The guarantee is a finite sufficient inspection family with native derivations, not every possible inequality, an irredundant facet family, or a uniquely named explanatory concept. Exact positive multiples may be identified with their provenance recorded. Any other omitted row needs a separate implication proof. The drawing may emphasize a useful subset only if the full conjunction is still recoverable and every simplification is justified.

## 5. Let the variation of the inspections determine the marks

Do not begin by choosing a medium and looking for quantities to fill it. First examine how the generated inspections depend on the native quantities the purpose varies.

With no purpose quantity, use a native witness or a contradiction diagram. With one, every nonconstant affine inspection changes sign at one derived value. An ordered scale with those exact boundary values and permitted sides expresses the conjunction. With two, the equation g_j(u)=0 is a line. On either side the sign is constant. The arrangement of these derived lines therefore divides the parameter plane into regions with fixed test outcomes. Intersect the permitted sides to obtain exactly the native feasible set. If the intersection is a line or a point, draw that lower-dimensional set explicitly. An empty intersection or the whole plane also has a direct reading.

These placements follow from affine variation: equal native parameter increments have proportional affine increments; the zero level set is straight; positive and negative values lie on its two sides; and conjunction is common membership. Coordinates on the two axes denote the two quantities already varied by the native purpose. Their order and scale are conventional choices. Euclidean angle, unlabelled distance, colour, enclosure or the presence of a decorative border has no extra native meaning.

For each decisive line or boundary, give its exact affine expression and native certificate. A compact cancellation diagram can align the coefficients of the same native quantity in one column: positively weighted native rows are added, the hidden-choice columns sum to zero, and the surviving purpose coefficients define the boundary. This is one general option, not a required instance-specific renderer. If a different native relationship makes a clearer reading, construct and prove that reading instead.

State an actual reader act: locate a native query; inspect a certified side or intersection; obtain a violated native inequality, an accepted region with a native lifting, a boundary value or a comparison. A plot without this act is not the completed design.

## 6. Resources, exactness and physical limits

Declare physical resources before looking at a particular successful output. For the independent application use at most four A4 landscape main pages and two dictionary/proof pages, text at least 10 points, and at least 4 mm between painted boundaries of distinct semantic ports when they are not intentionally incident. Labels, exact arithmetic, symbolic coefficient reading and finite table lookup are available reader operations. A computer may do the recorded symbolic preprocessing. Do not charge that computation to unaided visual recognition.

Finite-resolution ink cannot separate every pair of real values arbitrarily close to a boundary. The exact all-real claim belongs to the labelled affine formulas and their proof, not to pixel placement. Provide selected rational reader queries at declared separation or let the reader evaluate the printed affine expression exactly near a boundary. Count that arithmetic. A finite viewport must identify any omitted unbounded continuation, and may not turn a clipped region into a false native boundary.

Count symbolic parsing and formalization, generated pairs and coefficients, duplicate tests, native witness reconstruction, optional simplification, marks and labels, axis lookups, side comparisons, arithmetic and page changes. A shorter final figure does not make its derivation or source-to-mark dictionary free. If the chosen page budget does not fit the result, state what can be completed at that budget and supply a correct alternative or a justified resource change. Do not silently reduce text, omit constraints or change the task.

## 7. Challenge the easy explanation and repair a failed depiction

Before accepting a useful inspection, name a plausible account that fits easier native cases. Examples of forms to test include treating individually feasible requirements as jointly feasible, discarding a quantity merely because it is not directly requested, using only separate ranges of the varied quantities, or assuming a choice may be retuned when the purpose requires one common choice. These are general failure patterns, not a supplied witness in the independent case.

Find an admitted native comparison where the rival and the generated tests disagree. Preserve the exact comparison and the native reason. If no such comparison exists under the declared purpose, do not invent one: the rival can be sufficient on that domain. A different naming of an equally sufficient probe family is not an empirical distinction.

When a native law changes, derive the affected inspection coefficients again and check the old definitions against the new laws. When the purpose changes, redo the quantifier-role audit before reusing the old inspection family. Two distinct repairs can be required: a line may move because a native bound changes, whereas a new joint line may be required because two scenarios must use the same native choice. The lost native distinction, rather than the existing page layout, determines the repair.

## 8. Execute a genuine independent application

Freeze this guide before an independent source author selects a source. Give that author a native-source contract only. Retain the first source. Keep their anticipated explanation private. The applying designer receives the guide, public native brief and any declared general executable; no intended probe coefficients, matrix adapter, derived vocabulary or legend is supplied.

The applying designer records the purpose-role interpretation and clause audit before running the constructor, then logs the first rival, generated inspections, native certificates, discarded alternatives, added descriptions and graphical choices. Record failures as well as successes. Seal the resulting reader and proposal before opening the source author's notes. A fresh reader receives the native questions, figure and legend without the producer's selected answers and records its first readings before comparison.

Compare the ordinary native approach, a generator given the winning inspection vocabulary, and the strongest existing subject-specific depiction under the same access and preparation assumptions. An authored native construction may be simpler than the general cancellation search. Give it its full strength. If a source-specific re-description is supplied only after reveal, charge that information and do not present it as a fair independent invention trial. No historical novelty or human speed claim follows from successful software-agent applications.

## 9. What the conclusion may and may not say

A successful application supplies a native-purpose formalization; generated decisive inspections with sufficiency and obstruction proofs; a justified visible interpretation; an actual answer or witness recovered by a fresh reading; a changed-law or changed-purpose test; measured production and reading costs; and a record of the ideas the designer still supplied.

The construction settles this for the declared affine existential scope without a preselected action/observation encoding or full experimental table. It does not guarantee an insightful native name, a unique best picture, arbitrary quantifier alternation, nonlinear or integer feasibility, or exact real comparison by finite pixels alone. A genuinely ambiguous policy must remain represented by its two completed interpretations until the missing native timing or control fact is supplied.
