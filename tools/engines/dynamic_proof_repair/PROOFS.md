# Exact dynamic proof geometry and finite proof repair

## 1. Theorem boundaries

This chapter gives counterexamples to several proposed universal guarantees and proves soundness and completeness for a one-parameter repair grammar. The distinction between truth of a claim, validity of a constructed witness, and existence of a permitted program is essential.

| Proposed guarantee | Exact result |
|---|---|
| Three disjoint kinds of points: preserving, singular, false | Constructor failure and falsity can overlap; a defined constructor can also produce an invalid witness. Use independent flags and the disjoint four-set partition in Section 4. |
| Every preserving region is an open chamber | Use connected semialgebraic cells of every dimension. Ambient-open cells cannot cover lower-dimensional legal domains. |
| Hitting a singularity proves repairability | It proves failure of the given construction. Repairability requires a separate successful search or existence proof. |
| Every failure has a rational-endpoint refutation drag from a valid start | Disconnected domains and irrational-only failure sets refute this. Certify rational segments when available; otherwise report the exact obstruction to the implemented segment form. |
| There is an inclusion-weakest hypothesis | A finite vocabulary has a possibly non-singleton family of maximal successful retained domains. An infinite vocabulary need not have any maximal member. |
| The Pareto frontier is a lattice | A frontier with distinct profiles is an antichain; it need not have meets or joins. The three-way separation below is a theorem about a product order. |
| Leakage can be excluded by semantic implication alone | Every successful hypothesis implies the conclusion on its retained domain. Enforce an explicit catalog, syntax, dimension, proper-restriction, and equivalence policy instead. |
| Exhaustion proves that no mathematical proof exists | It proves absence only in the declared finite grammar. Semantic counterexamples separately exclude every sound full-domain proof. |
| The implementation decides unrestricted planar/spatial algebra | It decides one real parameter. Planar or spatial coordinates may be specified as functions of that parameter. More independent parameters yield INCONCLUSIVE. |

All elementary arguments needed for the implemented fragment are given below. The general multivariate decomposition result explicitly imports real quantifier elimination and sign-invariant cylindrical algebraic decomposition. Their existence is not proved here, and a univariate Sturm implementation is not presented as a multivariate CAD implementation.

## 2. Exact problem and execution semantics

### 2.1 Premises, claims, and witnesses

Let the single real parameter be \(t\). Let \(D_0(t)\) be the base-domain formula and let \(\mathcal A\) be the finite set of named premise formulas. The actual premise domain is

\[
D=\{t\in\mathbb R:D_0(t)\land\bigwedge_{a\in\mathcal A}a(t)\}.
\]

The target \(\phi(t)\) mentions only the parameter. The separate witness condition \(W(t,u)\) may also mention the final program value \(u\), named out in input syntax. This input field is optional and defaults to true; when a construction witness matters, the supplied formula states its required relation to the parameter. A certificate must establish both the claim and this formula. With a substantive witness formula, a true claim does not make an arbitrary constructor output valid.

A constructor declaration gives finitely many formal arguments, a rational expression for its value, and a formula for its precondition. Its declaration supplies semantics to evaluate; its identifier is not a theorem whose correctness is trusted. Constructor identifiers affect only syntax, policy membership, and enumeration order.

A program is an ordered list of scalar-valued nodes. Every argument reference denotes a declared polynomial terminal or a strictly earlier node. The final node supplies the scalar output. Every listed node is evaluated. Synthesized programs must be live: every node must be an ancestor of the final node. A supplied candidate may have a different length, and diagnosis still checks every listed constructor. The fixed candidate is used by R1; the size bound controls synthesized programs.

Geometric coordinates and their required relations can be expressed as parameterized formulas in \(t\) and the final output. The implementation checks these user-supplied algebraic witness contracts. It does not import an existing project's proof calculus, translate arbitrary geometric proof steps, or expose every intermediate node as an independently named witness coordinate.

Write \(C_P(t)\) for satisfaction of all division-definedness conditions and constructor preconditions of program \(P\), and \(o_P(t)\) for its output where defined. Its global validity set is

\[
V_P=\{t\in\mathbb R:C_P(t)\land\phi(t)\land W(t,o_P(t))\}.
\]

The certificate records this set over the whole real line, then intersects it with the domain appropriate to each verification. Keeping the global set matters when named premises are removed to calculate axiom supports.

### 2.2 Strict rational-expression semantics

Expressions use rational constants, variables, addition, subtraction, multiplication, division, negation, and nonnegative integer powers. A division is defined only where its denominator expression is defined and nonzero. All syntactic subexpressions must be defined, including a subexpression raised to the zeroth power.

Formula evaluation is also strict: every rational expression appearing anywhere in the formula must be defined, even in an arm of a disjunction whose other arm is true. The formula is compiled into the conjunction of those definedness conditions with its Boolean sign-test expression. Consequently “false” below means false under this stated total, compiled semantics. It includes failure of an original rational subexpression to be defined.

In particular, cancellation does not erase an execution obligation. The expression \(t/t\) has value 1 where \(t\ne0\), but remains undefined at zero. The expression 1 is total.

**Lemma 1: compilation preserves strict semantics.** Relative to the obligations of the input references, the expression compiler returns a rational function \(N/Q\) and polynomial nonzero obligations \(\Delta\) such that the original expression is defined exactly when \(\Delta\) holds, and then has value \(N/Q\) with \(Q\ne0\).

**Proof.** Constants and defined variable references satisfy the claim. Addition, subtraction, and multiplication combine the rational functions and retain both lists of obligations. For division by \(M/F\), the inductive hypotheses guarantee \(F\ne0\) when the denominator expression is defined; division adds \(M\ne0\). The rational value is obtained by cross multiplication. Algebraic cancellation changes the rational function only at parameter values already excluded by retained obligations. A denominator identically zero gives a false obligation, so any internal placeholder value is unreachable in valid evaluation. Negation and powers retain their argument obligations. This proves the claim by induction. For formulas collect all expression obligations before evaluating Boolean connectives, exactly implementing the stipulated strict semantics. ∎

An atom \(N/Q\mathrel{\bowtie}0\), when \(Q\ne0\), is equivalent to \(NQ\mathrel{\bowtie}0\), because

\[
\frac{N}{Q}=\frac{NQ}{Q^2},\qquad Q^2>0.
\]

Every compiled atom is therefore an exact polynomial sign test. Induction over the finite node list proves that \(C_P\), \(V_P\), all guards, and all hypothesis formulas are Boolean combinations of univariate rational-polynomial signs.

## 3. The exact univariate arithmetic foundation

### 3.1 Polynomial arithmetic and square-free reduction

Represent a polynomial by its rational coefficient tuple in increasing degree, deleting only leading zero coefficients. Addition and convolution multiplication implement their defining coefficient identities. Polynomial long division cancels the leading term at each iteration, strictly decreasing the remainder degree. It terminates with \(f=qg+r\), where \(r=0\) or \(\deg r<\deg g\).

The common divisors of \(f,g\) are exactly the common divisors of \(g,r\). Iterating division and making the final nonzero remainder monic therefore computes the monic greatest common divisor. For a nonzero polynomial \(f\), the quotient

\[
f/\gcd(f,f')
\]

has the same distinct roots and every root has multiplicity one. To see this, write locally \(f=(t-\alpha)^m h\) with \(h(\alpha)\ne0\). Differentiation gives multiplicity \(m-1\) for \(\alpha\) in \(f'\), so the gcd removes exactly \(m-1\) copies. Equivalently the argument can be performed with irreducible factors in \(\mathbb Q[t]\); characteristic zero prevents a nonconstant irreducible factor from dividing its derivative.

The zero polynomial is treated separately. Its sign is zero everywhere, and it supplies no *isolated* cut points. Returning no isolated roots for it does not assert that its zero set is empty.

### 3.2 Sturm's variation theorem

Let \(f\) be square-free and nonconstant. Form

\[
f_0=f,\qquad f_1=f',\qquad
f_{i+1}=-\operatorname{rem}(f_{i-1},f_i)
\]

until the final nonzero constant. The final term is constant because \(\gcd(f,f')=1\). Consecutive terms cannot vanish at the same real number: the remainder identities would propagate the common zero to the final constant.

For a real argument \(x\), let \(V(x)\) be the number of sign changes in \(f_0(x),f_1(x),\ldots\) after deleting zero entries.

At a zero of an intermediate term \(f_i\), the remainder identity gives \(f_{i-1}=-f_{i+1}\), and both neighbours are nonzero. Whether the middle sign is positive or negative, those three positions contribute one variation. Crossing that zero does not change \(V\). If several nonadjacent intermediate terms vanish together, apply the same observation to their adjacent sign comparisons; no adjacent pair vanishes together.

At a root \(\alpha\) of \(f_0\), square-freeness gives \(f_1(\alpha)\ne0\). Immediately to the left, \(f_0\) has the opposite sign to \(f_1\); immediately to the right, it has the same sign. Their contribution loses exactly one variation. The remaining comparisons have no net change.

Away from zeros every sign is locally constant. It follows that, for non-root endpoints \(a<b\),

\[
\#\{\alpha\in(a,b):f(\alpha)=0\}=V(a)-V(b).
\]

At infinity each polynomial's sign is given by its leading coefficient and the parity of its degree, so the same formula counts all real roots. Positive rescaling of any sequence term leaves its signs unchanged and is harmless. Negative rescaling is not generally harmless and is not used in Sturm normalization.

### 3.3 Bounds, isolation, and termination

For \(f(t)=a_dt^d+\cdots+a_0\), put \(M=\max_{i<d}|a_i/a_d|\) and choose an integer \(B\ge1+M\). If \(M=0\), the only root is zero. Otherwise, for \(r=|t|\ge B>1\),

\[
\sum_{i<d}|a_i/a_d|r^i
\le M\frac{r^d-1}{r-1}
\le r^d-1<r^d.
\]

The leading term cannot be cancelled by the remaining terms. Thus every real root is strictly between \(-B\) and \(B\), and those endpoints are nonroots.

Count roots on a rational interval using Sturm variations. Discard an interval with count zero and retain an interval with count one. Split an interval with larger count at a rational nonroot. If its midpoint is a root, repeatedly halve toward the lower endpoint until the split is a nonroot. A degree-\(d\) polynomial cannot vanish at more than \(d\) distinct candidate splits, so this search terminates.

All resulting subintervals have length at most \((1-2^{-(d+1)})\) times their parent's length. Repeated subdivision therefore makes intervals arbitrarily short. Finitely many distinct real roots have a positive minimum separation, so eventually no retained interval has two roots. This proves termination of isolation without a resource limit. Further refinement produces strictly separated open isolating intervals.

When an interval already isolates exactly one root, at most its midpoint can be a root before the next split succeeds: the quarter point cannot be a second root. Refinement therefore contracts such an interval by at least a factor \(3/4\). Its denoted root does not change.

### 3.4 Signs at algebraic points

An algebraic-point descriptor \((f,l,r)\) denotes the unique root \(\alpha\) of \(f\) in the open rational interval \((l,r)\). It need not denote an irrational number: rational roots also admit such descriptors.

To decide whether \(p(\alpha)=0\), compute \(g=\gcd(f,p)\) and count its roots in \((l,r)\). Because \(g\) divides \(f\) and this interval has exactly one \(f\)-root, the answer is yes exactly when this count is one. If not, refine the isolating interval until it avoids every root of \(p\). This terminates because \(\alpha\) is not a root of \(p\). The sign of \(p\) at a rational point in that interval then equals its sign at \(\alpha\).

The independent checker uses an additional simplification after establishing that every semantic-polynomial root is one of the decomposition's cuts. If \(p\) does not vanish at a section root, it has no root anywhere in that section's isolating interval; otherwise the interval would have two defining roots. Its sign can therefore be read at a rational interval endpoint.

### 3.5 Complete one-dimensional decomposition

Collect every nonconstant polynomial in the finite collection of compiled formulas. Let \(F\) be the monic square-free part of their product; when there are none, let \(F=1\). Let its ordered real roots be \(\alpha_1<\cdots<\alpha_m\). The cells are

\[
(-\infty,\alpha_1),\{\alpha_1\},(\alpha_1,\alpha_2),\ldots,
\{\alpha_m\},(\alpha_m,\infty).
\]

When \(m=0\), the sole cell is \(\mathbb R\). Each open sector has a rational sample because between two distinct real numbers there is a rational number. A section uses an isolating descriptor.

**Theorem 1: exact cell semantics.** Every compiled polynomial has constant sign on every cell. Every compiled formula has constant truth value on every cell. Its truth set is exactly the union of its successful cells.

**Proof.** Every root of every nonconstant input polynomial is among the roots of \(F\). On an open interval with no root, a polynomial cannot change sign, by the intermediate value theorem. Section cells have one point. Constant polynomials have a fixed sign everywhere. The formula claim follows by induction over Boolean syntax. ∎

Thus emptiness, equality, inclusion, difference, and union of all such truth sets reduce to the corresponding finite operations on cell-ID sets. The dimension of an empty set is assigned \(-1\) for this implementation; a nonempty union of sections has dimension zero; any union including a sector has dimension one. All of these tests are exact.

The underlying arithmetic decides every finite univariate rational-polynomial family, without a mathematical degree cap. The concrete implementation may exhaust a declared arithmetic or search budget and must then return INCONCLUSIVE.

## 4. Dynamic geometry and the corrected drag theorem

### 4.1 Independent flags and a disjoint partition

For a fixed candidate, define

\[
\Sigma=\{t\in D:\neg C_P(t)\},\qquad
B=\{t\in D:\neg\phi(t)\}.
\]

These are the reported singularity and semantic-refutation sets. The reported overlap is \(\Sigma\cap B\). Define additionally

\[
\begin{aligned}
V&=\{t\in D:C_P(t)\land\phi(t)\land W(t,o_P(t))\},\\
E&=\{t\in D:C_P(t)\land\phi(t)\land\neg W(t,o_P(t))\},\\
S&=\{t\in D:\neg C_P(t)\land\phi(t)\}.
\end{aligned}
\]

Then \(V,E,S,B\) are disjoint and their union is \(D\), by successively splitting on \(\phi\), \(C_P\), and the witness condition. The output's proof-failure set is \(E\); its singularity set is the larger set \(\Sigma\), preserving overlap information.

Take \(D=\mathbb R\), constructor \(1/t\), and claim \(t\ne0\). At zero both singularity and semantic falsity hold. This refutes disjointness of the original three sets. The rational drag \(1-s\) reaches both at \(s=1\).

Take instead target \(t^2\ge0\) and a proposed inference using the product-of-nonnegative-numbers rule with both factors \(t\). Multiplication remains total and the target true at \(t=-1\), but that inference's required premises fail there. This refutes identifying “total constructors plus true target” with preservation of a specific proof. In the executable grammar, all declared preconditions and the supplied output witness relation are checked.

A target can be true at a singularity without admitting a permitted repair. If the only output constructor is \(1/t\), only hypothesis true is supplied, no guard is supplied, and no upgrade exists, the target \(1=1\) remains true at zero but no allowed output program executes there. Construction failure is not a proof of repairability.

### 4.2 General semialgebraic partition

**Theorem 2: general finite status decomposition, using CAD.** For any finite-dimensional semialgebraic premise domain and finitely many specified semialgebraic constructor, inference, witness, claim, and guard predicates, there is a finite partition into connected semialgebraic cells of possibly different dimensions on which all predicates are constant.

**Proof from the imported theorem.** Real quantifier elimination expresses every relevant predicate as a Boolean combination of polynomial signs. Apply a sign-invariant CAD to their finite polynomial family, also including the domain formula. By the imported CAD theorem every polynomial sign is constant on every cell and every cell is connected. Keep the cells satisfying the domain. Boolean induction gives the conclusion. The imported results are Collins's real-elimination theorem and the sign-invariant CAD theorem stated as Theorem 3.3 in Basu's author-hosted notes [1–2]. ∎

Rational constructors are continuous where defined, so all executed node values vary continuously on a valid cell. Induction over the DAG establishes this statement for derived values. With general algebraic root constructors, one must separately specify a single-valued root-selection rule and a continuity-compatible refinement.

These cells need not be ambient-open. For example, a domain defined by \(y=0\) has no nonempty cell open in \(\mathbb R^2\). A valid guard can also switch branches at a cell boundary. Inside a cell, guard truth values fix the active branch; across cells the whole decision-list certificate may remain valid while the active leaf changes. Proof preservation means validity of the certificate, not equality of moving coordinates.

Neither \(\Sigma\) nor \(B\) is required to be a hypersurface or an open basin. The false set of \(t^2\ne2\) is a finite set. A partial constructor with precondition \(t>0\) fails on an interval.

### 4.3 Finite events on a supplied rational drag

**Theorem 3: exact drag itinerary.** Suppose

\[
\gamma_i(s)=p_i(s)/q_i(s),\quad p_i,q_i\in\mathbb Q[s],
\quad q_i(s)\ne0\text{ for }0\le s\le1.
\]

For finitely many quantifier-free semialgebraic predicates in the premise coordinates, the parameter interval has a finite partition into open intervals and algebraic point cells on which every pulled-back predicate is constant. The itinerary, legal-domain membership for the entire path, and every failure event are exactly decidable by the arithmetic of Section 3.

**Proof.** Substitute the rational coordinate functions into every polynomial atom and clear denominators using positive square factors. Include denominator-definedness obligations. The resulting predicates are Boolean combinations of finitely many rational-polynomial signs in \(s\). Apply Theorem 1, restricted to \([0,1]\). Identically zero polynomials retain their zero sign but supply no cut points. ∎

The theorem holds for a path in any finite ambient dimension because substitution leaves one parameter. It does not require global multivariate elimination when the original predicates are already quantifier-free. Finite piecewise-rational paths are handled by checking each piece and continuity at the joins.

If \(E\) is empty, a disjoint *path classification* can be imposed by priority: the path stays in \(V\); or it visits \(B\); or it avoids \(B\) and visits \(S\). Without this priority, a path may visit both singular and false regions. With \(E\ne\varnothing\), proof-witness failure is an additional case.

There need not be a first failing parameter. For \(\gamma(s)=1-2s\) and target \(t\ge0\), failure holds on \((1/2,1]\), while the boundary parameter \(1/2\) is valid. A certified itinerary therefore distinguishes boundary labels from adjacent interval labels.

### 4.4 Exact limits on witness existence

For \(D=(-2,-1)\cup(1,2)\), initial point \(-3/2\), and claim \(t<0\), the point \(3/2\) is a counterexample. Every continuous path joining the two points assumes zero, by the intermediate value theorem. No such path lies in \(D\).

For \(D=[0,2]\), a program using \(1/(t^2-2)\) fails only at \(\sqrt2\). A rational-coefficient rational map defined at the rational parameter 1 has a rational endpoint. It cannot end at \(\sqrt2\). The same example with target \(t^2\ne2\) has an irrational-only semantic counterexample. The rational segment \(2s\) nevertheless meets the failure at \(s=\sqrt2/2\).

The implementation returns exact affine-segment events when possible. Its event descriptor denotes a value of the premise parameter \(t\), not directly a time \(s\). For \(\gamma(s)=a+bs\), the event time is \((e-a)/b\). An algebraic event may be interior even though both endpoints are rational; the endpoint flag records this distinction.

In one dimension, a continuous path from \(a\) to \(e\) in \(D\) exists exactly when the closed interval between them is a subset of \(D\). Necessity is the intermediate value theorem; sufficiency is the affine segment with those endpoints. The cell decomposition decides interval inclusion exactly. If a required intervening cell is absent from \(D\), the DISCONNECTED result excludes every continuous legal path to that target cell from the selected start.

For an irrational section, a rational endpoint in the next sector beyond it yields a rational affine segment with an interior event, provided all intervening cells belong to \(D\). If that next sector is absent, IRRATIONAL_BOUNDARY means this rational-endpoint affine-segment form cannot reach the event legally. It does **not** exclude all rational drags. For example,

\[
D=[0,\sqrt2],\qquad \gamma(s)=3s-2s^3,\quad 0\le s\le1
\]

is a rational polynomial path starting at zero, attaining \(\sqrt2\) at \(1/\sqrt2\), and ending at 1. Its derivative \(3-6s^2\) establishes the stated maximum, and \(s(3-2s^2)\ge0\) on the interval.

To distinguish a rational section root from an irrational one, clear denominators in its polynomial and divide its integer coefficient content. For a reduced rational root \(a/b\) of a primitive polynomial with nonzero constant term, multiplying the equation by \(b^d\) and reducing modulo \(a\) and \(b\) proves \(a\mid a_0\), \(b\mid a_d\). Enumerating these finite signed divisor ratios, testing the polynomial, and checking the isolating interval decides rationality. A zero root is handled separately.

The automatic start is chosen from a valid candidate sector. If none exists, NO_VALID_GENERIC_START asserts absence of such a sector, not absence of every valid point or every possible mathematical proof. A user-supplied rational start is checked for candidate validity. An absent candidate supplies no candidate-validity assertion.

## 5. Hypothesis admissibility and named axiom support

### 5.1 Exact declared barrier

For an allowed hypothesis formula \(H\), write \(S_H=\{t\in D:H(t)\}\). The hypothesis syntax permits Boolean operations over explicitly declared hypothesis-atom identifiers. Direct expressions, claim references, and undeclared atoms are rejected. The atom catalog is the declaration of premise provenance; checking membership does not infer the author's historical reasoning.

The executable profile requires \(\dim D=1\); empty or zero-dimensional original domains return INCONCLUSIVE. It rejects a hypothesis, in order, for unapproved syntax, empty retained domain, zero-dimensional retained domain, dimension loss, failure to restrict \(D\), or equivalence with the nonempty proper claim-truth set in \(D\). In one dimension a positive-dimensional retained subset already has full dimension, so the dimension-loss condition adds no case beyond the earlier tests; it states the intended general rule.

All tests are exact finite cell-set operations. The equivalence test is

\[
S_H=\{t\in D:\phi(t)\},
\]

applied only when the right side is nonempty and proper. No semantic intent detector is claimed. This policy can exclude a legitimate necessary hypothesis: target \(t>0\) and hypothesis \(t>0\) are equivalent on \(\mathbb R\). It also permits a very small full-dimensional interval, since no lower bound on interval length is part of the policy.

Rejecting *every* hypothesis implying the conclusion would reject every valid repair, since validity requires \(S_H\subseteq\{t:\phi(t)\}\). Semantic implication cannot by itself define forbidden leakage. The implemented conservative equivalence exclusion is a chosen, decidable policy.

### 5.2 Inclusion-weakest successful hypotheses

Hypothesis \(H_1\) is weaker than \(H_2\), relative to \(D\), when \(S_{H_2}\subseteq S_{H_1}\). R1 keeps the fixed candidate, requires its operators to belong to the base policy, and succeeds exactly when \(H\) is admissible and \(S_H\subseteq V_P\).

R1 retains every inclusion-maximal successful \(S_H\). Equal domains from different hypothesis identifiers remain as aliases. Finiteness ensures that every successful domain is included in a maximal successful domain: repeatedly choose a strict larger successful domain, and the finite family prevents infinite ascent.

A unique greatest member need not exist. With target \(t\ne0\) on \((-2,2)\) and vocabulary \(t>0,t<0\), the two successful domains are incomparable. Adding their disjunction changes the answer. With infinite vocabulary \(H_n:t>1/n\), \(n\ge2\), on \((-1,1)\), all domains are strictly enlarged by the next member; none is maximal.

In the default weakest-hypothesis policy R1 maximality is applied **before** Pareto comparison. Consequently the reported frontier is for the specified weakest-hypothesis operation. It is not the frontier over every stronger successful hypothesis, which could exchange additional domain loss for a smaller named-premise support. For this comparison the `all_successful` policy enumerates every admissible successful hypothesis, enumerates its inclusion-minimal supports, and only then applies the joint dominance test. Finiteness of both lists and exact cell inclusion give completeness within that enlarged finite universe. The separately reported weakest hypotheses are the same under either policy.

### 5.3 Minimal supports

For a named-premise subset \(A\subseteq\mathcal A\), define

\[
D_A=\{t:D_0(t)\land\bigwedge_{a\in A}a(t)\}.
\]

For R1, support \(A\) is sufficient exactly when \(\{t\in D_A:H(t)\}\subseteq V_P\). For R2, the selected branch must be valid at every point of \(D_A\). For R3, \(D_A\subseteq V_P\). The hypotheses and guards remain fixed during this calculation. Fixed ordered-field arithmetic is not one of the removable named premises.

Sufficiency is monotone under adding named premises, because the tested domain shrinks. Enumerate subsets in increasing cardinality, retain every sufficient subset having no previously retained subset, and omit its supersets. This returns exactly all inclusion-minimal sufficient supports. Every accepted repair has at least one support: all named premises suffice by its original validity check.

Minimum cardinality is not the same result. On base domain \(\mathbb R\), let the target be \(t\ge0\), and let named premises be

\[
a:t\ge0,\quad b:t\ge-1,\quad
c:(t\le-2)\lor(t\ge0).
\]

Both \(\{a\}\) and \(\{b,c\}\) are inclusion-minimal sufficient supports. The single premises \(b,c\) each permit a negative counterexample, while their conjunction does not. Discarding the cardinality-two support would omit a valid incomparable profile.

These supports describe this certificate and this named presentation over the fixed arithmetic theory. They do not establish intrinsic logical independence or the least axiom set among every possible proof.

## 6. Finite synthesis and Pareto completeness

### 6.1 The finite universe

Fix the finite constructor and terminal declarations, policy hierarchy, hypothesis list, guard list, maximum synthesized node count \(N\), and maximum decision-list test count \(K\).

At node index \(i\), argument references come from the finite terminal list and indices \(0,\ldots,i-1\). For each constructor, the Cartesian product of these references over its fixed arity lists all possible arguments. Enumerating operators and these products enumerates every ordered node list of length at most \(N\). Rejecting lists with a node that is not an ancestor of the output leaves exactly the declared live-program grammar. Distinct syntaxes remain distinct, even when their functions agree.

No arbitrary rational literal is a node reference. Rational coefficients in terminal and constructor definitions are fixed input data. A node-count bound alone would not make a grammar finite if arbitrary rational literals or arbitrary polynomial coefficients could be synthesized.

R2 enumerates every ordered guard list of length \(1,\ldots,K\) and every ordered choice of \(k+1\) base-policy programs. Its effective regions are

\[
g_1,\quad \neg g_1\land g_2,\quad\ldots,\quad
\bigwedge_{i<k}\neg g_i\land g_k,\quad
\bigwedge_{i\le k}\neg g_i.
\]

These are disjoint and cover the line: the first true guard determines an arm, and otherwise the default arm applies. Each region must meet the nominal domain \(D\), excluding unreachable arms. A branch count is the number \(k\) of tests, not the number \(k+1\) of arms.

R3 is every synthesized program valid on all of \(D\), assigned its least containing policy tier. A same-policy replacement is allowed; a strict upgrade is not required for membership in this family. R1 is the previously described maximal-hypothesis family for the supplied candidate.

### 6.2 Exact resource order

A supported repair profile is

\[
(L,k,C,A),
\]

where \(L\) is its exact lost subset of \(D\), \(k\) its test count, \(C\) its allowed-constructor set at the least applicable tier, and \(A\) one minimal named-premise support. Compare \(L,C,A\) by inclusion and \(k\) numerically. A profile dominates another when it is no worse in all four coordinates and strictly better in at least one.

Exact domain loss is essential: removing one point is a strict loss, even though its Lebesgue measure is zero. Cell masks decide exact set inclusion without assigning scalar weights. Equal profiles do not dominate each other, so all tied syntaxes and support choices are retained.

**Theorem 4: finite soundness and completeness.** If every required exact arithmetic and enumeration operation completes, the engine returns every nondominated profile in this declared repair universe, and each returned repair is valid, admissible where required, and labelled with an inclusion-minimal support.

**Proof.** The program argument above enumerates every permissible synthesized program. The finite products enumerate every allowed decision list. Theorem 1 decides every original-domain validity condition exactly, and Section 5 proves that the R1 maximal-domain filter and support filter are exact. Thus the feasible profile list is exactly the specified universe's feasible profiles. Pairwise product-order comparison removes exactly the dominated profiles. Nothing else is removed. Every retained profile was certified at the preceding stages. ∎

A Pareto frontier is not in general a lattice. Modulo equality of profiles it is an antichain: a comparison between distinct frontier members would make one dominated. An antichain with two distinct members has no lower or upper bound for that pair within the antichain. Thus it has neither a meet nor a join for that pair. An ambient lattice of sets or resource budgets is a different ordered set.

## 7. Explicit strict three-way Pareto separation

Let \(D=[0,1]\). Define geometric points \(A=(0,0)\), \(B=(2t,2)\). Interpret a scalar program output \(u\) as the proposed midpoint

\[
M(t,u)=(tu,u).
\]

If \(u=1\), then \(2M=(2t,2)=A+B\). Conversely the second coordinate of \(2M=A+B\) implies \(u=1\). The shipped probe uses the equivalent witness conjunction \(tu=t\) and \(u=1\). Its premise-only claim is `true`, the quantifier-eliminated truth of midpoint existence; the witness relation makes the construction output material. This is an algebraic construction certificate with a midpoint interpretation, not a claim that midpoint existence logically requires any special constructor.

Use no terminal references and only these nullary constructors in the base policy:

\[
u_0(t)=t/t,\qquad u_1(t)=(1-t)/(1-t).
\]

They are defined on \(t\ne0\) and \(t\ne1\), respectively. The upgraded policy adds \(u_T(t)=1\). Set \(N=1\), \(K=1\), candidate \(u_0\), hypothesis atom \(t\ne0\), and guard \(t=0\). No named premise axioms are needed, so every minimal support is empty.

There are exactly three synthesized one-node programs. A literal 1 is not an implicit output reference; it appears only as the value of the upgraded constructor. Thus the base grammar cannot bypass the intended restriction with a direct constant or an arbitrary new division argument.

| Repair | Certificate | Lost domain | Tests | Policy | Support |
|---|---|---|---:|---|---|
| R1 | \(u_0\) under \(t\ne0\) | \(\{0\}\) | 0 | base | \(\varnothing\) |
| R2 | if \(t=0\), use \(u_1\); otherwise use \(u_0\) | \(\varnothing\) | 1 | base | \(\varnothing\) |
| R3 | \(u_T\) | \(\varnothing\) | 0 | upgrade | \(\varnothing\) |

On every defined input each quotient equals 1. The R1 restriction is proper and has dimension one, and is the only supplied successful hypothesis. At zero the R2 first arm is defined because \(1-t=1\); on the default arm \(u_0\) is defined. Both arms meet \(D\). The total constructor proves R3.

R1 versus R2 exchanges lost domain for one fewer test. R1 versus R3 exchanges lost domain for the weaker policy. R2 versus R3 exchanges one additional test for the weaker policy. Thus all three pairs are incomparable.

They are also nondominated in the entire prescribed universe. No base-policy one-node program covers \(D\): \(u_0\) fails at zero and \(u_1\) at one. The only guard is \(t=0\); on its point arm only \(u_1\) is valid, and on its default arm only \(u_0\) is valid. The total program requires the upgraded policy. There are no further R1 hypotheses. These exhaust the relevant possibilities, proving strict three-way separation.

Changing the grammar changes the theorem. Allowing an arbitrary constant output or a general arithmetic formula for \((t,1)\) would provide a total base certificate and remove the separation. This is why both constructor policy and terminal/output grammar are explicit mathematical data.

## 8. Obstructions, independent checking, and completeness limits

### 8.1 Necessary and sufficient finite obstruction

**Theorem 5: exact finite obstruction.** No repair exists in the declared finite universe if and only if every candidate recipe is rejected by the admissibility rules or has a failed validity condition.

**Proof.** Validity and admissibility are total exact decisions on that finite universe. If no repair exists, each candidate fails one of them. Conversely, a checked failure for every candidate excludes every repair. Theorem 4 ensures that an empty frontier is equivalent to no feasible profile: every nonempty finite set has a nondominated member, by repeated strict descent. ∎

The certificate's formulas, complete program enumeration, cell masks, and independent reconstruction provide the obstruction evidence. A list of failed candidates without a completeness check would not suffice.

If \(B=\{t\in D:\neg\phi(t)\}\ne\varnothing\), then no sound full-domain guarded proof or constructor upgrade can establish \(\phi\) on \(D\), regardless of node or branch bounds. Evaluate the alleged conclusion at any \(b\in B\) to obtain a contradiction.

Moreover, there is no admissible semantic hypothesis repair exactly when

\[
\forall H\text{ admitted}:\quad S_H\cap B\ne\varnothing.
\]

This is the negation of the existence of an admitted \(H\) whose retained domain satisfies the claim. When \(B\ne\varnothing\) and this condition holds, SEMANTIC_VOCABULARY is justified. The full-domain obstruction is independent of constructor bounds; the hypothesis obstruction is relative to the specified vocabulary and barrier.

Otherwise an empty frontier is labelled FINITE_GRAMMAR. It may reflect insufficient constructors, guards, witnesses, or a too-small search grammar even when the target is true. Removing semantic counterexamples does not automatically make the fixed R1 program defined or its output valid.

A drag path is not necessary for either impossibility proof. The disconnected and irrational-endpoint examples show why attaching a universal rational-endpoint-drag requirement would make the requested obstruction theorem false.

### 8.2 Independent checker theorem

The checker has its own polynomial, rational-expression, formula, and program-enumeration code; it does not import the engine's search or arithmetic modules.

It checks that section intervals isolate exactly one root, their roots are ordered without duplication, and their number equals the defining polynomial's complete real-root count. It checks that each rational sector sample lies between its adjacent roots. For each reconstructed semantic polynomial it uses gcd root counts to establish that every real root is a section cut. Therefore there is no missing sign change in an alleged sector. The engine emits the common monic square-free product; the checker also accepts a complete sign-invariant refinement satisfying these root checks. Extra cuts do not affect the sign-invariance proof or exact set semantics.

It then independently compiles all declarations, reconstructs all bounded live programs, recomputes truth masks, checks hypotheses and supports, enumerates guarded recipes, and recomputes the exact frontier and obstruction. All required mathematical output fields are compared with this reconstruction. Equality of arbitrary root-isolation interval bytes is unnecessary: different isolating intervals may denote the same algebraic root.

For each drag it separately checks the start, exact affine coefficients, event membership in the claimed failing cell, event ordering on the segment, and the full intervening domain interval. A no-path result requires the corresponding missing-domain-cell proof; an irrational-boundary result requires irrationality and the missing beyond-sector condition; a no-generic-start result requires the absence of valid sectors. These assertions concern the defined output witness forms as specified in Section 4.

**Theorem 6: checker soundness and mathematical completeness.** If the independent checker accepts a CERTIFIED result after all these checks, the reported diagnosis, each repair and its minimal support, the frontier's nondominance and completeness, the obstruction if present, and each drag assertion hold in the declared semantics. Conversely, a certificate satisfying the schema and these exact conditions is accepted when verification finishes within resources.

**Proof.** The root checks and Section 3 establish exact truth masks. Lemma 1 establishes correspondence between those masks and program evaluation. The independent enumeration argument establishes completeness of the candidate universe. Theorems 4–5 establish the reconstructed frontier and obstruction. The interval and root arguments in Section 4 establish the drag assertions. Comparison of all required fields transfers exactly these established claims to the supplied certificate. The converse follows because each check tests one of the stipulated necessary conditions and all arithmetic decisions are exact. ∎

An accepted INCONCLUSIVE record is not an accepted mathematical proof. It asserts no frontier, impossibility, or diagnosis; the checker rejects such mathematical success fields on an incomplete result. A valid incomplete-result envelope has claims_verified false; verification of its envelope must not be interpreted as verification of mathematical claims.

### 8.3 Affine and renaming invariance

For a rational affine reparameterization \(t=az+b\), \(a\ne0\), substitute this expression in every domain, axiom, claim, hypothesis atom, guard, terminal, constructor, and witness condition. Leave argument references and node structure unchanged.

Evaluation commutes with substitution by induction over expressions and program nodes. The affine bijection preserves truth, definedness, set inclusion, and whether a set includes an interval. It therefore preserves admissibility, support sufficiency, dominance, and existence of each repair. Program and test counts are unchanged, and policy sets correspond by constructor identifier. Rational affine drags remain rational affine drags. A negative \(a\) reverses cell order, so literal cell IDs need not agree; the comparison is between the denoted sets. Variable renaming is the corresponding syntax bijection.

Transport must include the grammar. Reparameterizing a formula while leaving a guard threshold or terminal unchanged specifies a different problem. Expanding a transported constructor into additional nodes would likewise change the node-bounded universe.

### 8.4 What is decided

The implementation decides quantifier-free formulas in one real parameter, rational constructor DAGs with finite input-defined templates, a finite explicit hypothesis list, a finite explicit guard list, and the bounded program/decision-list grammar above. Finite polynomial degrees are unrestricted mathematically. Hypothesis atoms, guards, and terminals are polynomial syntax; constructor, base, axiom, target, and witness expressions may be rational under strict semantics.

The implemented anti-vacuity profile requires a positive-dimensional original domain. Multiple independent parameters and exhausted resources produce INCONCLUSIVE. Numerical decimals and floating-point values are outside the accepted exact input format. No failure to finish certifies an empty frontier.

Real closed field truth is decidable by real elimination [1]. This does not make an unbounded constructor-synthesis grammar a finite search. Exhausting the first \(N\) programs only excludes those programs. Additional completeness theorems would be required to infer an unbounded synthesis obstruction. No such inference is made here.

### 8.5 Explicit size bounds and complexity distinctions

Let \(T\) be the number of terminal references and let \(r_c\) be the arity of
constructor \(c\) in the largest permitted policy. Before discarding non-live
lists, the number of programs of length at most \(N\) is exactly

\[
\sum_{\ell=1}^{N}\prod_{i=0}^{\ell-1}
\left(\sum_c(T+i)^{r_c}\right),
\]

with \(0^0=1\) for a nullary constructor. This follows by multiplying the
independent number of operator/argument choices at each node. Live programs form
a subset, so the displayed quantity bounds the actual synthesized list.

With \(P_0\) base-policy programs and \(g\) declared guards, the number of
syntactic R2 recipes considered before reachability and validity rejection is
at most \(\sum_{k=1}^{K}g^kP_0^{k+1}\). A recipe has at most \(2^m\) named
supports to check when there are \(m\) optional premise axioms. Pairwise filtering
of \(R\) supported feasible profiles makes at most \(R^2\) dominance comparisons.
These finite counts explain why node, branch, and resource limits are distinct.

If the product of the collected nonconstant polynomials has degree \(s\), it has
at most \(s\) distinct real roots. The univariate decomposition therefore has at
most \(2s+1\) cells. This does not bound coefficient bit lengths, root separation,
or the work of intermediate rational-expression expansion; those quantities can
make even a modest cell count expensive. The implementation's counters bound
charged arithmetic/search iterations, not integer bit complexity or elapsed time.

General real quantifier elimination can require a quantifier-free output of
doubly exponential length in the number of quantifiers [3]. This is a worst-case
statement about general elimination, not a claim that every fixed-dimensional
instance has that cost. The supplied executable avoids claiming any multivariate
backend; its finite univariate search is fully decided only when its computation
finishes. Unbounded synthesis needs a separate theorem and is not ruled out by
any finite failed prefix.

## References

1. George E. Collins, “Quantifier elimination for real closed fields by cylindrical algebraic decomposition,” in *Automata Theory and Formal Languages*, Lecture Notes in Computer Science 33 (1975), pp. 134–183. Primary publisher record: <https://link.springer.com/chapter/10.1007/3-540-07407-4_17>.
2. Saugata Basu, *Algorithmic Semi-algebraic Geometry and Topology: Lecture 2*, author-hosted notes, Section 3.1, Definition 3.1 and Theorem 3.3. The latter states existence of a sign-invariant CAD for every finite polynomial family; the preceding definition supplies its connected cells. <https://www.math.purdue.edu/~sbasu/OWF09/lecture2.pdf>.
3. James H. Davenport and Joos Heintz, “Real quantifier elimination is doubly exponential,” *Journal of Symbolic Computation* 5 (1988), pp. 29–35. <https://doi.org/10.1016/S0747-7171(88)80004-X>.

References 1–2 supply the imported multivariate theorem; reference 3 supplies
the general elimination complexity statement. The implemented univariate
arithmetic, finite search and its counting bounds, counterexamples, support order,
three-way separation, and verification reductions are proved in this document.
