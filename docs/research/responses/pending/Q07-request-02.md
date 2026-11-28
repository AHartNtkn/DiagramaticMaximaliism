# Q07-request-02 — Complete resolution

## Result

**No total decision procedure with the requested specification exists, even when a term-equality decider is supplied effectively for every input of the reduction.**

More precisely, from a finite Post correspondence instance \(P\), the construction below computes a finite one-sorted equational presentation \(T_P\) and a program deciding equality of all its terms, in every finite variable context, such that

\[
P\text{ has a nonempty solution}
\quad\Longleftrightarrow\quad
T_P\text{ has an equivalent finite linear-regular presentation}.
\tag{R}
\]

If \(P\) has no solution, \(T_P\) has no equivalent linear-regular presentation even with infinitely many primitive symbols or axioms. If \(P\) has a solution, the proof gives a finite presentation, both translating terms for every symbol, and the required axiom and round-trip proofs.

The input presentations use only nullary, unary, binary and ternary operations. The equality programs do not search for a Post correspondence solution.

### External undecidability theorem

Fix a finite list \(P=((u_i,v_i))_{0\le i<m}\) of pairs of nonempty binary words. Its question is whether there is a nonempty index sequence \(w=i_1\cdots i_k\) with

\[
u_w=u_{i_1}\cdots u_{i_k}
=
v_{i_1}\cdots v_{i_k}=v_w.
\]

This problem is undecidable. Post's original paper states the nonempty binary-word version and proves the reduction to it: E. L. Post, “A variant of a recursively unsolvable problem,” *Bulletin of the American Mathematical Society* 52 (1946), 264–268, [DOI](https://doi.org/10.1090/S0002-9904-1946-08555-9), [original paper](https://cburdine.github.io/files/Post_Correspondence_Paper_1946.pdf).

This is the only external undecidability result used below. All properties of the constructed algebraic theories, including uniform term equality, are proved explicitly.

### Structure of the reduction

First construct a finite linear-regular theory \(U_P\) with a unary symbol \(A\). Its term equality is uniformly decidable, and

\[
\exists r(x)\; U_P\vdash A(r(x))=x
\quad\Longleftrightarrow\quad
P\text{ has a solution}.
\tag{1}
\]

When a solution exists, the construction actually supplies a two-sided inverse of \(A\).

Then adjoin a unary \(F\), a binary \(H\), and the single equation

\[
H(x,x)=F(A(x)).
\tag{2}
\]

The resulting \(T_P\) retains uniformly decidable equality. An arbitrary equivalent linear-regular presentation of \(T_P\) would force a right inverse of \(A\) in the original base theory. Conversely, a two-sided inverse of \(A\) permits elimination of \(F\), giving the required finite linear-regular presentation.

The rest of this file proves these statements, including malformed data and empty-context equality. The original request is preserved at the end.

## 1. The finite verifier theory

Fix tiles (u_i,v_i), 0≤i<m, over the alphabet {0,1}.

The constants are ε, E, and yes, all distinct symbols. The index constructors I_i and the output-letter constructors L_0,L_1 are unary. For an output word w=a_1...a_m, let w(t) denote L_{a_1}(...L_{a_m}(t)...). Thus u_i(t) and v_i(t) below are explicit finite terms determined by the input tiles.

The remaining verifier symbols are:

- unary V, Dup, Check, Q, Map_i (0≤i<m), EraseI, EraseL;
- ternary Pair, Compare, Bad.

Take the following finite list of equations, oriented here only to describe evaluation:

    Dup(ε) → Pair(ε,E,E)
    Dup(I_i(x)) → Map_i(Dup(x))
    Map_i(Pair(x,y,z)) → Pair(I_i(x),u_i(y),v_i(z))

    V(ε) → Q(ε)
    V(I_i(x)) → Check(Dup(I_i(x)))
    Check(Pair(x,y,z)) → Compare(x,y,z)

    Compare(x,E,E) → EraseI(x)
    Compare(x,L_a(y),L_a(z)) → Compare(x,y,z)             (a∈{0,1})
    Compare(x,L_a(y),L_b(z)) → Bad(x,EraseL(y),EraseL(z)) (a≠b)
    Compare(x,E,L_b(z)) → Bad(x,yes,EraseL(z))
    Compare(x,L_a(y),E) → Bad(x,EraseL(y),yes)
    Bad(x,yes,yes) → Q(x)

    EraseI(ε) → yes
    EraseI(I_i(x)) → EraseI(x)
    EraseL(E) → yes
    EraseL(L_a(x)) → EraseL(x).

Every displayed variable occurs exactly once on either side. Rules with no variables are ground equations. These are one-sorted equations: their variables range over all terms, not merely index words or output words.

The system is orthogonal. Its nonvariable left-hand-side patterns do not overlap; alternatives for each defined symbol have distinct constructor patterns. It terminates. For example, a lexicographic recursive path ordering can use a precedence satisfying:

    V > Check > Compare > Bad > Q,
    V > Dup > Map_i > Pair,
    Map_i > I_j,L_a,
    Compare > EraseI,EraseL,
    EraseI > I_j,     EraseL > L_a,

with every remaining constructor below the defined symbols that construct it. The recursive calls of Dup, Compare, EraseI and EraseL remove an index or output-letter constructor. Equivalently, the evaluator can be defined directly by structural recursion on those constructor prefixes; this gives the same normal forms.

The index code of w=i_1...i_k is

    [w] = I_{i_1}(...I_{i_k}(ε)...).

An induction on k gives

    Dup([w]) →* Pair([w],u_w(E),v_w(E)).

Comparison removes a common output prefix. If the outputs agree, EraseI erases the now fully ground index code. If they disagree, EraseL erases the two fully ground residual output words and Bad returns Q([w]), retaining the entire original index code. Consequently:

    V([w]) →* yes       iff k≥1 and u_w=v_w;
    V([w]) →* Q([w])    otherwise.

The separate rule V(ε)→Q(ε) excludes the empty sequence.

### The normal forms of V on arbitrary arguments

The following statement is essential. It concerns every normal argument, including malformed ground terms, terms with variables, and terms using any later-added symbols.

Let c be normal. Exactly one of the following applies:

1. c is an index code [w]. The preceding computation yields yes for a nonempty PCP solution and Q(c) otherwise.
2. c has no outer I_i constructor and c≠ε. Then V(c) is already normal.
3. c=I_{i_1}(...I_{i_k}(t)...) with k≥1, where t is normal, t≠ε, and t has no outer I_i constructor. Then

       V(c) →*
       Check(Map_{i_1}(...Map_{i_k}(Dup(t))...)).

   This last term is normal: Dup(t) cannot match a Dup rule, so no Map_i sees a Pair, and Check cannot see a Pair.

In particular, a term with a variable in its index tail cannot accidentally reach yes.

### Decoding every non-yes value of V

There is a total syntactic procedure dec on verifier-normal terms s≠yes. It returns the unique normal c with normal form V(c)=s if such c exists, and otherwise returns “none.”

Its successful cases are exactly these:

- s=Q([w]), where w is empty or is a non-solution: return [w].
- s=V(t), where t≠ε and t has no outer I_i constructor: return t.
- s=Check(Map_{i_1}(...Map_{i_k}(Dup(t))...)), k≥1, where t≠ε and t has no outer I_i constructor: return I_{i_1}(...I_{i_k}(t)...).

Checking whether a fixed finite index word is a solution requires only concatenating its tile outputs and comparing two finite words. No search for a solution is used.

These three shapes are disjoint. The returned c is already normal and has strictly fewer nodes than s. The procedure does not attempt to decode yes; its preimages are precisely the PCP solutions, and there may be several.

The same description remains valid when c and t are canonical terms of a disjoint extension, since the verifier rules inspect only the displayed constructor heads. In particular, an action prefix or a fresh operation head is treated as a malformed index tail.

## 2. The action equations

Adjoin a unary symbol A and binary symbols B,K,K'. Add the four equations

    A(B(c,x)) = K(V(c),x),
    B(c,A(x)) = K'(V(c),x),
    K(yes,x) = x,
    K'(yes,x) = x.

These equations are linear-regular. U_P consists of these equations and all verifier equations above.

If w is a nonempty PCP solution, then V([w])=yes and the term B([w],x) is a two-sided inverse of A:

    A(B([w],x)) = K(yes,x) = x,
    B([w],A(x)) = K'(yes,x) = x.

The issue is to decide arbitrary equalities without deciding whether any such w exists. The following normalizer does this.

## 3. Canonical forms for all one-sorted terms

An action spine is a finite word acting on a final variable or data-rooted normal term. Its possible letters are:

- α and the formal symbol α⁻¹;
- β_c, for each canonical c for which normal V(c)≠yes;
- κ_s and κ'_s, for each canonical s≠yes with dec(s)=none.

Parameters c and s are themselves canonical terms. The formal symbol α⁻¹ is bookkeeping, not a newly adjoined operation. Words reduce only by deleting adjacent αα⁻¹ or α⁻¹α. These cancellations have unique reduced words.

A data-rooted term has one of the original verifier symbols at its root; its arguments are already canonical, and no verifier rule applies at that root or at a descendant data node.

Here is the complete normalizing prescription:

1. Normalize the immediate arguments recursively.
2. At a verifier symbol, use the terminating verifier evaluator on those canonical arguments. Constructor matching is literal matching of the root symbol. For example, an argument with a nonempty action spine does not have root I_i, L_a, Pair, ε, E, or yes. The evaluator never introduces action symbols, and all its recursive computations terminate as described in Section 1.
3. At A(x), prepend α to the action spine of normal x and reduce the resulting word.
4. At B(c,x), test whether canonical c is the code of a nonempty solution. If it is, prepend α⁻¹ to normal x. Otherwise prepend β_c. Reduce the action word.
5. At K(s,x):
   - if canonical s=yes, return normal x;
   - if dec(s)=c, prepend αβ_c to normal x;
   - otherwise prepend κ_s.
6. At K'(s,x), use the same three cases, replacing αβ_c by β_cα and κ_s by κ'_s.

The source returned by dec is already canonical and is not a solution, since dec is called only on s≠yes. Thus steps 5 and 6 do not restart an unbounded evaluation or search.

The data evaluator can equivalently be implemented by the following direct calls on canonical arguments:

- Dup strips one I_i from its argument, recursively evaluates the tail, and then calls Map_i.
- Map_i either inspects a Pair and builds the specified Pair, or remains stuck.
- Check either inspects a Pair and calls Compare, or remains stuck.
- Compare either strips matching L_a constructors; calls the two erasers and Bad on a mismatch; calls EraseI when both outputs are E; or remains stuck.
- Each eraser strips its own constructor prefix or remains stuck.
- Bad returns Q(x) precisely when its last two canonical arguments are both yes.
- V follows its two displayed rules or remains stuck.

All other constructor cases merely rebuild a node using canonical arguments. Therefore this is a total finite algorithm on arbitrary input terms, uniformly in P. It handles ground terms as well as terms in any finite variable context. Testing equality of the resulting finite canonical trees and action words is decidable.

### Why every axiom preserves the canonical result

Interpret each operation on the set of canonical forms by the just-described normalization function. Every verifier equation holds by the defining recursive evaluation rule.

For the first action equation, fix canonical c and x. If V(c) normalizes to yes, then B(c,x) contributes α⁻¹, so A(B(c,x)) contributes αα⁻¹ and returns x; K(V(c),x) also returns x.

If normal V(c)=s≠yes, the decoding lemma gives dec(s)=c. Thus both sides of the first action equation contribute exactly αβ_c before the spine of x. The second action equation similarly contributes β_cα. The last two action equations hold by the yes case in the definition of K and K'.

These statements hold for arbitrary canonical arguments, including malformed data, variables, nested action parameters, and any later opaque operation nodes. Therefore canonical forms constitute a model of every defining equation, in every variable context. Equationally equal terms must have identical canonical forms.

### Why identical canonical forms imply equational equality

For a finite normalization calculation, record each solution code c encountered in step 4. If none is encountered, no α⁻¹ token is ever created. Every normalized step can then be read directly as a finite equational derivation: use the verifier equations, the action equations in either direction, and congruence.

If at least one solution code is encountered, choose one of them, say c_0, solely for this proof. Its being a solution has already been checked by finite computation, and the verifier gives a finite derivation V(c_0)=yes. Reify every α⁻¹ token by B(c_0,-). The two equations

    A(B(c_0,x))=x,
    B(c_0,A(x))=x

justify every action-word cancellation.

Any other encountered solution code c gives the same inverse operation. Explicitly,

    B(c,x)
      = B(c,A(B(c_0,x)))
      = B(c_0,x).

The first equality uses A(B(c_0,x))=x; the second uses B(c,A(y))=y.

For a decoded non-yes parameter s with dec(s)=c, the verifier supplies V(c)=s. Consequently

    K(s,x)=A(B(c,x)),
    K'(s,x)=B(c,A(x)),

which justifies the corresponding normalization steps. Reify κ_s and κ'_s by K(s,-) and K'(s,-); reify β_c by B(c,-); reify data nodes by their original symbols. Induction through the finite normalization computation gives an equational derivation from every input term to its reified canonical form.

For two input terms, one may use a single recorded solution from either normalization if one is needed. If no solution is recorded, both canonical forms use no inverse token and no inverse reification is required. This proves completeness without selecting an unobserved solution or testing whether one exists.

Thus the prescribed normalizer is an effective equality decider for U_P, uniformly for every PCP input.

## 4. The unary inverse criterion

The positive implication was proved in Section 2.

Suppose P has no solution. Then step 4 can never create α⁻¹ on any original U_P-term, in any variable context. The other normalization rules never create an inverse token. Hence the normal form of A(t) begins with a surviving α for every term t: there is no inverse token with which it can cancel. In particular it cannot be the variable x. Thus A(t(x))=x is impossible for every unary term t(x), including terms using arbitrary constants, data constructors, or helper operations.

Therefore A has a right inverse term, or a two-sided inverse term, exactly when P has a nonempty solution.


## 5. The full input theory and its equality program

Let \(\Sigma_P,E_P\) be the finite signature and equations of \(U_P\) above. Define

\[
T_P=
\left(
\Sigma_P\sqcup\{F:1,H:2\},
\ E_P\cup\{H(x,x)=F(A(x))\}
\right).
\]

This is an effective finite presentation. Equation (2) is the only equation outside the linear-regular base.

Extend the canonical normalizer of Section 3 as follows.

- Normalize the argument of \(F\), and retain an \(F\)-application with that canonical argument.
- Normalize both arguments \(s,t\) of \(H\). If their canonical forms differ, retain the ordered application \(H(s,t)\). If they agree, return \(F(N(A(s)))\), where \(N\) is the normalizer.
- When the verifier evaluator encounters an \(F\)- or \(H\)-headed term as data, treat that head literally as a malformed index or output-word head. Action spines can terminate at these applications and can use them in action parameters.

These additions terminate. They normalize proper arguments first; the equal-argument case adds one application of the base action \(A\), whose normalization only prepends and reduces an action letter. It does not introduce another \(H\)-application.

For soundness, interpret the operations on the resulting canonical forms. The verification of all base axioms in Section 3 allowed arbitrary canonical arguments, so still applies. Both sides of (2), on any canonical argument \(s\), evaluate to \(F(N(A(s)))\).

For completeness, the new equal-argument case is justified by congruence and (2). The retained \(F\)- and off-diagonal \(H\)-applications are reified literally. The action-spine reification still uses only solution certificates actually encountered in the finite calculation. Thus every term is provably equal to a reification of its canonical form. The same reification may be used for two terms being compared.

Consequently, two \(T_P\)-terms are equal exactly when their canonical forms agree. This is a total equality algorithm uniformly computed from \(P\), including for terms with no variables. No unbounded solution search occurs in it.

## 6. Why changing every primitive operation cannot evade the obstruction

Assume that \(T_P\) has an equivalent linear-regular presentation \(S\), of any signature, with translations

\[
\sigma:T_P\longrightarrow S,\qquad
\tau:S\longrightarrow T_P
\]

as specified in the request. The signature of \(S\) need not be finite for this argument.

We will prove that \(A\) has a right inverse in \(U_P\).

### 6.1 Support and two syntactic invariants

The support of a term is the set of variable names appearing in it. All equations of \(T_P\), including (2), have the same support on their two sides. Support is therefore invariant under derivation. A term using \(x\) cannot equal a ground term, and \(x\) cannot equal a distinct variable \(y\).

Call an application of \(F\) or \(H\) a fresh-symbol application. The following two predicates on syntactic terms are invariant under every \(T_P\)-derivation:

1. At least one subterm has root \(F\) or \(H\).
2. At least one **ground** subterm has root \(F\) or \(H\).

For a base equation, each substituted term is used exactly once on each side, so its fresh-symbol applications are retained. A replacement below an existing fresh-symbol application preserves the support of that application, and hence whether it is ground. A ground base equation has no fresh symbols.

For (2), an application \(H(t,t)\) is replaced by \(F(A(t))\), or conversely. Either side has a fresh symbol at its root. That root application is ground exactly when \(t\) is ground, since \(A\) uses its one input. Fresh-symbol applications properly within \(t\) are copied twice on one side and once on the other; their existence, including the existence of a ground one, is unchanged.

In particular, a term with a fresh-symbol application cannot equal a pure base term. A derivation starting at a pure base term can never use (2). Hence equality between pure base terms is conservative:

\[
T_P\vdash s=t,\quad s,t\text{ on }\Sigma_P
\quad\Longrightarrow\quad U_P\vdash s=t.
\tag{3}
\]

### 6.2 Occurrence counts in the proposed presentation

In a theory presented by linear-regular equations, the number of leaves labelled by each variable is invariant under derivation. Indeed, each axiom uses its substituted terms once on either side, so any replacement preserves these counts.

For every old symbol \(c\) of arity \(k\), define

\[
w_j(c)=\#_{x_j}\sigma(c(x_1,\ldots,x_k)).
\]

Every \(w_j(c)\) is a positive integer. If it were zero, applying the back-translation could not reintroduce \(x_j\). This would contradict the round trip
\(\tau\sigma(c(x_1,\ldots,x_k))=c(x_1,\ldots,x_k)\)
and support preservation in \(T_P\).

The two action equations already force the unary weight of \(A\) to be one. From \(K(\mathsf{yes},x)=x\), count occurrences of \(x\) after translation:

\[
w_2(K)=1.
\]

In independent variables \(c,x\), the equation
\(A(B(c,x))=K(V(c),x)\) then gives

\[
w_1(A)\,w_2(B)=w_2(K)=1.
\]

Both factors are positive integers, so \(w_1(A)=1\). Translating (2) now gives

\[
w_1(F)=w_1(H)+w_2(H)\ge2.
\tag{4}
\]

For any primitive \(p\) of \(S\), the composite \(\sigma\tau(p)\) equals the primitive term \(p\) in the linear-regular theory \(S\). It therefore has exactly one leaf labelled by each of its formal inputs.

These counts can also be computed from the term \(\tau(p)\): multiply the old-symbol weights along each path to an input leaf and sum over its paths. Every weight is positive. By (4), if an \(F\)-application in \(\tau(p)\) had a variable in its argument, that variable would contribute at least two leaves to \(\sigma\tau(p)\). This is impossible. Thus **every argument of every \(F\)-application in every \(\tau(p)\) is ground**.

This property is preserved under substitution of such back-translating terms. Hence it holds in

\[
e(x)=\tau\sigma(F(x)).
\]

The round trip gives \(T_P\vdash e(x)=F(x)\). But \(F(x)\) has no ground fresh-symbol application. By the second invariant in Section 6.1, neither does \(e(x)\). Since every \(F\)-application in \(e(x)\) would be ground, **\(e(x)\) has no \(F\)-application at all**.

This argument permits nullary symbols and arbitrary finite arities in \(S\). A nullary translating term is simply ground.

### 6.3 An \(F\)-free expression for \(F(x)\) forces a right inverse

Work in the free \(T_P\)-algebra on one generator \(x\). Let

\[
I=\{[A(t(x))]:t(x)\text{ is a }T_P\text{-term}\}
\]

be the image of its unary operation \(A\). Consider the following predicate on a syntactic term:

> For every subterm \(F(u)\), its argument class \([u]\) belongs to \(I\).

This is an invariant of \(T_P\)-derivations.

- A base equation retains the \(F\)-applications in its substitution terms.
- A replacement anywhere within an existing \(F\)-argument preserves that argument's equivalence class.
- The forward replacement \(H(t,t)\mapsto F(A(t))\) introduces an \(F\)-argument whose class belongs to \(I\) by definition.
- The reverse replacement removes that outer \(F\)-application. The applications properly within \(t\) are retained or copied, so their property is unchanged.

The predicate holds vacuously for the \(F\)-free term \(e(x)\). Since \(e(x)=F(x)\), it holds for \(F(x)\). Therefore \([x]\in I\): there is a term \(r(x)\) with

\[
T_P\vdash A(r(x))=x.
\]

The first invariant of Section 6.1 forces \(r(x)\) to be a pure base term. Otherwise \(A(r(x))\) would have a fresh-symbol application while \(x\) does not. Conservativity (3) yields

\[
U_P\vdash A(r(x))=x.
\tag{5}
\]

The use of the set \(I\) is an existence argument, not a proposed algorithm for image membership. No image-membership decision is assumed.

Section 4 proved that (5) is impossible when \(P\) has no solution. We have therefore established

\[
T_P\text{ has any equivalent linear-regular presentation}
\quad\Longrightarrow\quad P\text{ has a solution}.
\tag{6}
\]

## 7. The finite positive presentation and both translations

Suppose \(w\) is a nonempty solution. Put

\[
r(x)=B([w],x).
\]

The base equations prove both

\[
A(r(x))=x,\qquad r(A(x))=x.
\tag{7}
\]

Let \(S_w\) have signature \(\Sigma_P\sqcup\{H:2\}\), with exactly the base equations \(E_P\). Thus \(H\) is a free additional binary operation. The signature and axiom list are finite, and every axiom is linear-regular.

Define \(\sigma_w:T_P\to S_w\) by fixing every base symbol and \(H\), and setting

\[
\sigma_w(F(x))=H(r(x),r(x)).
\]

Define \(\tau_w:S_w\to T_P\) by fixing every symbol of \(S_w\). These symbol assignments extend to terms by simultaneous substitution, so preserve the sort and all projections.

Both translations preserve the base axioms. The only other old axiom translates to

\[
H(x,x)=H(r(A(x)),r(A(x))),
\]

which follows from the second equation in (7).

The composite on \(S_w\) is literally the identity. The composite on old base symbols and \(H\) is also literal identity. For \(F\),

\[
\tau_w\sigma_w(F(x))
=H(r(x),r(x))
=F(A(r(x)))
=F(x),
\]

using (2) and the first equation in (7). Since the translations commute with substitution, these generator checks prove both composites equal the identity on **every operation**.

This supplies exactly the positive certificate required in the request whenever the reduced instance is positive.

## 8. Undecidability under the promised equality decider

The map \(P\mapsto T_P\) is effective: the finite tile words specify explicit finite constructor prefixes in Section 1, and all other signatures and equations are given by finite schemas over the tile and binary-letter indices.

The equality program in Sections 3 and 5 is also effective and total for every \(P\), independently of whether \(P\) has a solution. Consequently the reduction produces a valid promised input every time.

By (6) and Section 7,

\[
P\text{ has a solution}
\quad\Longleftrightarrow\quad
T_P\text{ has an equivalent finite linear-regular presentation}.
\]

A total procedure of the requested kind, applied to this presentation and its computed equality program, would decide Post correspondence. Post's theorem rules it out.

This resolves the decision/construction request negatively. It is stronger than failure of one candidate presentation or an unchecked semantic recognition condition: the negative direction excludes every replacement signature and every pair of permitted inverse translations.

The positive enumeration described in the request remains valid. The result proves that no additional terminating negative test can complete it on all promised inputs.

The reduction also distinguishes the original-signature question from the requested one. On the original signature, (2) has two \(x\)-leaves on the left and one on the right, so no original-signature linear-regular presentation is possible for any \(P\). When a solution exists, eliminating \(F\) by Section 7 produces a linear-regular presentation anyway. The two controls in the request are consistent with this result.

## 9. Executable construction and verification

The accompanying complete Python program, **q07_lr_reduction.py**, implements the finite presentation generator, the base normalizer and the full \(T_P\)-equality decider. It uses only the Python standard library.

| Mathematical notation | Program operation name |
| --- | --- |
| \(\varepsilon\) | nil |
| \(E\) | end |
| \(K'\) | J |
| \(I_i\) | I_i |
| \(L_a\) | L_a |
| \(\alpha^{-1}\), internal normalization token | Inv |

Inv is not a primitive of either generated presentation. The equality routines take finite terms over the signature returned by the respective theory's signature method; the normalizer also accepts its own internal canonical results.

The public API is:

- **Term(op,args)**: a finite term, with a tuple of arguments.
- **app(op,*args)** and **var(name)**: term and variable constructors.
- **Base(tiles)**: the linear-regular theory \(U_P\).
- **FullTheory(tiles)**: the full theory \(T_P\).
- **theory.signature()**: the finite arity dictionary.
- **theory.presentation()**: every defining equation as a pair of explicit finite terms.
- **theory.equal(left,right)**: the equality decider.
- **theory.norm(term)**: the canonical form.
- **theory.index_word(indices)**: a code for a supplied finite sequence; this does not search for a solution.

Run the included verification suite from the directory holding the program:

~~~bash
python3 q07_lr_reduction.py --self-test
~~~

Observed output:

~~~json
{"axiom_instances":12075,"deep_index_prefix":2500,"finite_certificates":82,"non_yes_image_checks":1332,"passed":true}
~~~

The checks cover all defining axiom schemas after substitutions by mixed one-sorted terms, finite certificate evaluation, image decoding, normalizer idempotence, both inverse identities, equality of inverses obtained from different accepted codes, the \(F,H\) extension, and a malformed index prefix of length 2,500. The supplied presentations include positive and negative instances. The counts refer to implementation checks; the proofs above establish correctness on all finite terms.

For a complete direct-use example, save the following next to the program and run it:

~~~python
from q07_lr_reduction import FullTheory, app, var

theory = FullTheory([("0", "0")])
x = var("x")
certificate = theory.index_word([0])
inverse_x = app("B", certificate, x)

assert theory.equal(
    app("H", x, x),
    app("F", app("A", x)),
)
assert theory.equal(app("A", inverse_x), x)
assert theory.equal(app("B", certificate, app("A", x)), x)
assert theory.equal(
    app("F", x),
    app("H", inverse_x, inverse_x),
)

negative = FullTheory([("0", "1")])
assert not negative.equal(
    app("A", app("B", negative.index_word([0]), x)),
    x,
)

print(theory.signature())
for left, right in theory.presentation():
    print(left, "=", right)
~~~

## References

1. E. L. Post, “A variant of a recursively unsolvable problem,” *Bulletin of the American Mathematical Society* 52 (1946), 264–268. [DOI](https://doi.org/10.1090/S0002-9904-1946-08555-9). [Original paper](https://cburdine.github.io/files/Post_Correspondence_Paper_1946.pdf).
2. F. Bonchi, P. Sobociński and F. Zanasi, *Deconstructing Lawvere with distributive laws*. [Paper supplied in the request](https://discovery.ucl.ac.uk/id/eprint/10046407/1/main.pdf). This resolution fixes the structural maps and term-isomorphism notion exactly as in the request; it does not infer decidability from a distributive-law characterization.
3. S. Szawiel and M. Zawadowski, *Theories of analytic monads*. [arXiv:1204.2703](https://arxiv.org/abs/1204.2703). The reduction above is direct and does not require an algorithm for checking the analytic-theory characterization.

---

# Original request

# Q07-request-02 · Can an algebra lesson separate copying and discarding by changing its primitive operations?

An algebra editor already decides equality in the theory it teaches. The author wants a wiring stage that supplies, repeats or discards input variables, followed by an operation diagram in which each incoming occurrence is used exactly once. The editor may replace its original operation boxes with new ones. It must be able to translate all of the old lessons to the new presentation and recover the original judgments. This fixes both the structural component and the equivalence required of a decomposition. [Bonchi, Sobociński and Zanasi, *Deconstructing Lawvere with distributive laws*](https://discovery.ucl.ac.uk/id/eprint/10046407/1/main.pdf)

**Input.** A finite one-sorted signature of finite arities (nullary operations allowed), finitely many unconditional term equations presenting a Lawvere theory T, and a program promised to decide equality of any two terms in the same finite variable context in T. The promise includes terms in empty context where they exist. The program need not produce equality derivations. A finite convergent presentation is one possible source of the program.

**Decide whether T admits a finite linear-regular presentation after a change of operations.** The output on a positive instance is a finite one-sorted signature and a finite list of equations in which each variable used occurs exactly once on each side, with the same variables on the two sides. Ground equations are allowed. Output also a term for each old symbol on the new signature and a term for each new symbol on the old signature, in its arity of input variables. Translation commutes with simultaneous substitution, preserving the sort and all projections. Prove that both translations respect the defining equations and that both composites are the identity modulo the respective theories, on every operation. The translating terms themselves may use an input any number of times. A terminating decision and construction for every promised input, or a proof that no such total procedure exists, settles the request. An impossibility reduction must provide the promised equality deciders effectively on every instance.

On the original signature there is already a test. In each defining equation, label all variable occurrences on the left distinctly. Enumerate the bijections with occurrences on the right that preserve the old variable names. Test equality in T after transporting the labels along each bijection. Some bijection must work for each equation. A derivation from linear-regular axioms carries variable occurrences bijectively across each replacement and therefore lifts to fresh labels. Conversely, the finitely many successful lifts present T, since identifying the fresh labels recovers the original equations. The new decision allows *every* old box to be replaced, including one whose arity hides a different primitive. [Comparison with recognition from supplied mixed rules](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/86a3c3f0192b136fe8cd2f9142cb3d86bc7bde91/docs/research/addressed/macro-boxes.md#recognizing-an-ordered-composite-from-the-pulling-equations)

**Two controls with decidable term equality.**

- Give a single binary box f with equation f(x,y)=f(x,z). It cannot be retained as a primitive in a linear-regular presentation on that signature. Removing it leaves only projections. Yet the theory admits a presentation with one unconstrained unary operation g. Send f(x,y) to g(x) and g(x) to f(x,x). The displayed equation verifies the round trip for f, and the round trip for g is literal. Equality can be decided by translating a term to an iterate of g on one variable.
- In the theory of nonempty finite joins (associativity, commutativity and idempotence, with no constant), a term is determined by its nonempty set of variables. There is one unary operation, and the binary join depends on both inputs. In any linear-regular presentation, the number of occurrences in a term on one variable is invariant under derivation. A primitive of arity k other than one, including a constant at k=0, would give a unary term with k occurrences by supplying the same variable to every port. It would differ from the identity term with one occurrence. A presentation with only unary symbols can express only operations depending on at most one variable. These facts rule out every equivalent linear-regular signature for joins.

Enumeration of finite linear-regular presentations, both lists of translating terms and finite equational derivations for the axioms and round trips already finds every positive instance. An additional negative test must therefore terminate on every impossible input. Compare the characterization of linear-regular theories by symmetric operads and analytic Lawvere theories. If using such a characterization, explain how to check its hypotheses on the given finite data, or use it to prove a reduction within the equality promise. Checking one candidate presentation, or supplying a semantic characterization whose recognition still requires an unbounded search, is partial. [Szawiel and Zawadowski, *Theories of analytic monads*](https://arxiv.org/abs/1204.2703)
