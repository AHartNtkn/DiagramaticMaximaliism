# Q153 resolved: derive the boundary needed for substitution

## Result and scope

An interface must preserve the **relations between the declarations, values, and uses that a future native substitution can identify**. It may eliminate a local variable only after proving that every subsequent native rule accesses that variable through the retained boundary. Taking independent summaries of related quantities does not satisfy this condition.

This document gives an effective construction, proofs, worked compositions, and an executable implementation for two unbounded families:

1. finite acyclic Boolean calculations with reusable values and named tickets of capacity \(k\), for every finite \(k\);
2. finite simply typed lambda terms and typed lexical templates, with arbitrary type size, term size, binder depth, and number of openings.

“Unbounded” concerns the family: each individual input is finite. There is no fixed list of future surroundings and no bound on their size. The interface is finite for each fragment; its size is not uniformly bounded.

The first construction completely hides the original calculation: its joint table supports both further composition and native readback. The second hides the term for **licensing** insertion. If readback must preserve the term up to alpha equivalence, a term payload or construction recipe must also be retained. The proof identifies why its compatibility signature alone cannot reconstruct that payload. No stored native derivation is replayed when an opening is filled.

These are the explicit restricted classes permitted by the request. The result makes no claim to recognize all theories admitting a finite graphical calculus, to infer a uniquely best drawing style, or to compress every boundary into a fixed number of bits.

## 1. Supplied mathematics and derived interface

The native specification supplies syntax, declaration formation, evaluation or typing rules, substitution, and the judgments to preserve. In particular, whether a declaration is reusable, whether an operation executes again when copied, and whether an opening offers a local parameter are mathematical premises. A compiler cannot infer them from a fragment's final conclusion alone.

| Supplied as part of the task | Obtained by the construction |
|---|---|
| Native primitive operations and their interpretation | The rows or formulas relating each fragment's exposed values and effects |
| Native declaration, binding, and substitution rules | Which free declarations remain required; which local declarations are discharged; which parameters require explicit attachments |
| The ticket rule “every run uses each ticket at most \(k\) times” | The counter alphabet \(0,\ldots,k,\mathsf{overflow}\) and its addition law |
| Native returned values and the chosen observational equivalence | Which result attributes have to remain available to later constructors |
| A generic drawing convention for labelled terminals, references, and finite tables | The actual terminal labels, reference equalities, compatibility tests, and conflict witnesses |
| The requirement to preserve a lambda term up to alpha equivalence, when applicable | The need to retain a separate term payload in addition to its compatibility signature |

The generic drawing convention is a design choice. The source and separating contexts force the information it must convey. They do not force circles, colors, coordinates, or any particular glyph. Two references to one native declaration must be distinguishable from references to two declarations; how that distinction is drawn remains a design choice.

An accepted preparation establishes the advertised contract once. Subsequent readers can check insertion from contracts. An arbitrary table or purported type label with no established relationship to its claimed source is not a preparation certificate. The supplied executable constructs its contracts from source input; it does not authenticate arbitrary third-party claims about hidden code.

## 2. The common inference: eliminate only across an exact boundary

### 2.1 The separator condition

Expand the native rule instances of a fragment \(F\). Give each rule attribute a variable. A lookup of the same reusable declaration refers to the same declaration key. A native allocation introduces a fresh key. Keep the distinctions between value equality, declaration identity, and a newly allocated declaration.

Partition these variables into \(B_F\), the boundary variables, and \(I_F\), the local variables. The extraction rule is:

- retain the native conclusion attributes that surrounding constructors inspect;
- retain environment lookups not discharged by a declaration of \(F\);
- retain explicit opening parameters and their native types and provenance;
- retain attributes needed to judge later operations, such as cumulative ticket uses;
- retain an address for as long as an unfilled opening or a later permitted attachment can refer to it.

Every other variable may be considered for elimination. The **separator condition** is that a legal exterior can mention variables of \(F\) only through \(B_F\). A visually concealed declaration does not become local merely by being concealed.

This is a condition on the native rules and scope discipline, not a quantification that must be checked by enumerating contexts. In the two classes below it follows from, respectively, environment lookup plus explicit return values, and lexical declaration lookup plus the typed substitution rule.

### 2.2 Exact projection and gluing

Suppose the rule instances give an exact predicate

\[
\Phi_F(b,i).
\]

“Exact” means both that every native behavior satisfies the predicate and that every satisfying assignment has the indicated native interpretation. The prepared relation is

\[
R_F(b)\quad\Longleftrightarrow\quad\exists i\,\Phi_F(b,i).                 \tag{1}
\]

For finite value domains, (1) is an effective finite-table calculation. More generally, an exact symbolic elimination method can be used; a decision procedure for arbitrary symbolic theories is not assumed here. In the binding example, finite sets of typed declaration demands replace enumeration over an infinite set of names.

Let \(C\) be a legal native exterior with an opening. Freshen the local declarations of \(F\) before insertion. Let \(W\) state precisely the identifications and parameter instantiations licensed by native substitution. By the separator condition, the native predicate for insertion is

\[
\Phi_{C[F]}=\Phi_C\land W\land\Phi_F
\]

up to renaming local variables. Thus, for the outer boundary \(z\),

\[
\begin{aligned}
R_{C[F]}(z)
&\Longleftrightarrow
  \exists b,i_C,i_F\;\Phi_C(z,b,i_C)\land W\land\Phi_F(b,i_F)\\
&\Longleftrightarrow
  \exists b,i_C\;\Phi_C(z,b,i_C)\land W\land R_F(b).                 \tag{2}
\end{aligned}
\]

The second equivalence is valid because \(i_F\) is absent from \(\Phi_C\land W\). Equation (2) is the exact hiding theorem. Its implementation is a joint relation followed by projection; independent marginal relations are generally insufficient.

Check structural connection validity before this calculation: every required input must be supplied, types and scopes must agree, and references to returned values must obey the native acyclicity rule. An ill-formed connection is not an empty relation that can pass a universal test vacuously. A native copy or second execution receives a separately instantiated predicate. Merely referring again to an already evaluated result does not create a second execution predicate.

For a native admissibility predicate \(G\) and an explicitly stated ambient premise \(E\), the license is

\[
\forall z\;\bigl(E(z)\land R_{C[F]}(z)\bigr)\Rightarrow G(z).       \tag{3}
\]

If the native task also requires totality, check it separately or prove it for the whole source class. Universal safety does not imply existence of a run. The Boolean source below is total and deterministic by construction. An inconsistent \(E\) admits zero runs and makes its universal safety judgment vacuous; the executable reports the number of admitted valuations.

### 2.3 Soundness, completeness, and further assembly

**Exact-boundary theorem.** Assume exact native rule interpretations, the separator condition, freshening of local declarations, effective exact projection, and connections restricted to native substitutions. Then the prepared interface:

1. computes the exact native boundary relation after insertion;
2. accepts exactly the native compositions satisfying (3);
3. produces a native counterexample whenever (3) fails in a finite instance;
4. can be used again in every finite exterior generated by the same native constructors.

**Proof.** The first conclusion is (2). The second follows by substituting equality of relations into (3). Failure of the finite universal test gives a row and hence, by exactness, a native counterexample. For the fourth conclusion, the relation obtained by (2) is again a relation on the newly exposed boundary. Its local variables are fresh and inaccessible to later native rules. Apply (2) inductively. Larger contexts may add declarations: evaluate an old contract on the restriction of the larger environment to its input declarations, and extend absent ticket effects by zero. No enumeration of all contexts is used. \(\square\)

The finite relational calculation applies literally to the resource instance. The binding instance performs the same elimination of locally discharged premises using finite typed declaration sets and equality/freshness rules. Its summary is exact for typing and scope compatibility. Its alpha-sensitive term is separate data transformed by the substitution theorem in Section 10; it is not reconstructed from the compatibility relation.

Different assembly orders for the same native substitution yield the same conjunction of exact predicates, up to fresh renaming. Reordering conjunction and existential elimination therefore gives the same boundary relation. This permits regrouping an assembly. It does not permit changing the native dependence of an input on an output, or eliminating a declaration that a later attachment still names.

**Conditional interfaces are necessary.** Preserve bad rows. A fragment that can spend twice may become safe when its input is fixed to false or when a surrounding guard prevents its execution. Preparation and raw semantic assembly therefore remain available even when unconditional licensing fails. Publication as an unconditionally safe calculation requires the final test. Alternatively, expose its exact safety precondition. Rejecting every unsafe intermediate table permanently would destroy completeness and could make success depend on the assembly order.

## 3. A native resource language with no supplied graphical ports

### 3.1 Native calculations

Fix a natural number \(k\), the capacity of every ticket in this source model. Boolean expressions are generated by

\[
e ::= \mathsf{False}\mid\mathsf{True}\mid x\mid\neg e
       \mid e\land e\mid e\lor e\mid e\mathbin{\mathsf{xor}}e.
\]

A fragment consists of a finite ordered list of guarded spends and a finite tuple of named returned Boolean expressions:

\[
M=\bigl[(g_1,t_1),\ldots,(g_s,t_s)\bigr]
     \ ;\ \mathsf{return}\,(o_1=e_1,\ldots,o_m=e_m).
\]

The list entry \((g,t)\) means “if \(g\), spend ticket \(t\) once.” An input declaration has one Boolean value throughout a run. Reading it does not change it. Ticket spending does not alter Boolean values, and guards cannot test the ticket balance. There is no replenishment, looping, recursion, or abort-on-overflow operation in this class. These restrictions justify the finite counter quotient below.

Let \(X_M\) be the set of free Boolean declarations in all guards and returned expressions, inferred by syntax traversal. Let \(T_M\) be the set of ticket declarations named by its spend instructions, also inferred. For \(\nu:X_M\to\{0,1\}\), the native interpretation is

\[
\operatorname{eval}(M,\nu)
=\left((\llbracket e_j\rrbracket_\nu)_{j=1}^m,
       (n_t(\nu))_{t\in T_M}\right),
\qquad
n_t(\nu)=\sum_{i:t_i=t}[\llbracket g_i\rrbracket_\nu=1].          \tag{4}
\]

The counts in (4) are natural numbers, including counts exceeding the budget. The native judgment is

\[
E\vdash M\ \mathsf{safe}_k
\quad\Longleftrightarrow\quad
\forall\nu\models E\;\forall t\; n_t(\nu)\le k.                 \tag{5}
\]

The environment for \(E\) may extend \(X_M\). All its declarations are quantified jointly, and evaluation of \(M\) uses the restriction to \(X_M\).

A legal surrounding calculation is any finite acyclic sequence of such executions. Each input may receive a constant, an external source, or a previously returned Boolean value. A later execution may reuse a returned value any number of times. Each execution adds its own ticket uses. Ticket declaration substitution is explicit and may identify two ticket parameters. Ordinary conditionals are also available: a guarded execution has zero effects and specified default outputs on its inactive branch. The implementation uses false as each inactive Boolean output.

All these operations elaborate into the native syntax above by Boolean substitution and guard conjunction. A pure Boolean gate is a fragment with no spend instructions. Thus the class admits arbitrarily large acyclic Boolean calculations and branch-controlled ticket uses, not just the examples below.

The reading observes returned Booleans and capped counts as defined next. It does not distinguish two executions solely by the order of independent spending events, and it does not distinguish two raw counts once both exceed the budget. No trace-sensitive or proof-sensitive equality is claimed for this source.

### 3.2 Derive the counter marks

The raw counter lies in \(\mathbb N\). We must preserve every future additive continuation and its budget judgment. Define the residual test

\[
n\sim_k n'
\quad\Longleftrightarrow\quad
\forall r\in\mathbb N\;
       (n+r\le k\iff n'+r\le k).                              \tag{6}
\]

This baseline definition has an explicit solution:

\[
\{0\},\{1\},\ldots,\{k\},\{k+1,k+2,\ldots\}.                \tag{7}
\]

All integers above \(k\) fail every test. If \(0\le n<n'\le k\), take \(r=k-n\): the first sum is \(k\), and the second exceeds \(k\). A count at most \(k\) is separated from an overflow count by \(r=0\). These arguments prove both directions of (7).

Consequently the construction derives

\[
Q_k=\{0,\ldots,k,k+1\},\qquad
q_k(n)=\min(k+1,n),\qquad
a\oplus_k b=\min(k+1,a+b).                                    \tag{8}
\]

The last mark means overflow, not the exact integer \(k+1\). Directly from the minimum operation,

\[
q_k(n+n')=q_k(n)\oplus_k q_k(n').                             \tag{9}
\]

This identity proves that the derived marks suffice for any number of future additive uses. Equation (6) and its explicit solution also prove that a coarser counter alphabet cannot be exact for the available sequential budget tests.

### 3.3 Derive the whole interface

Preparation computes the **joint function**

\[
S_M:\{0,1\}^{X_M}\longrightarrow
       \{0,1\}^{\{o_1,\ldots,o_m\}}\times Q_k^{T_M},
\qquad
S_M(\nu)=\bigl(o_M(\nu),q_k(n_M(\nu))\bigr).                  \tag{10}
\]

It is obtained by evaluating the native expressions at each Boolean valuation and applying (8). No possible future exterior is supplied to preparation. No effect table is supplied as input. A finite truth table is a terminating implementation of (10); exact symbolic Boolean formulas are another display of the same relation.

An exposed mark records one native declaration or returned value, its sort, and its identity. Repeated reads of the same input point to one declaration terminal. Each ticket has one counter coordinate; every instruction referring to that ticket contributes to that coordinate. The table gives the joint values of all returned results and all counters at each input valuation.

The core construction retains the syntactically required input set. Optional semantic minimization can remove a Boolean coordinate on which the entire joint function is constant, provided the result is treated as a semantically equivalent replacement and read back accordingly. That changes the original syntax's required environment. The implementation's `trim_inputs` is this optional lowering; it is not part of the claim that the original source's exact lexical requirements are preserved.

## 4. What a connection means

There are two different native actions, both determined by the source semantics.

### 4.1 Boolean connections pull back valuations

Suppose a fragment input \(x\) is attached to the surrounding Boolean expression \(\eta_x\). The fragment's row is selected at

\[
\nu_M(x)=\llbracket\eta_x\rrbracket_\nu.                       \tag{11}
\]

Two input terminals attached to one source select equal values. Two independent sources are separate valuation coordinates unless an explicit premise relates them. Attaching two terminals to the same source does not execute the source twice.

### 4.2 Ticket connections add uses

If \(\rho:T_M\to T\) attaches ticket parameters to actual tickets, the contribution to actual ticket \(t\) is

\[
(\rho_!c)_t=\mathop{\bigoplus_k}_{u:\rho(u)=t}c_u.             \tag{12}
\]

Identifying two ticket parameters therefore adds their uses. It does not impose equality of their counts. The difference between (11) and (12) is essential: reusable input lookup and consumable ticket use are different native operations.

### 4.3 A prepared composition

For every external valuation, visit the finite execution graph in a topological order. Select each execution's row using (11), make its returned values available, and add its ticket contributions using (12) and \(\oplus_k\). Retain the requested returned values and the final ticket counters. The result has the same form as (10), so it is prepared for later use.

The runnable implementation supplies all data definitions, evaluation, validation, composition, licensing, and readback. Equations (8), (11), and (12) specify all of its counter and connection operations.

**Resource composition theorem.** For every finite legal acyclic native composition \(N\), composing its prepared tables returns exactly \(q_k\circ\operatorname{eval}(N,-)\), jointly with all observed Boolean outputs. The test “every admitted row has all counters at most \(k\)” is sound and complete for (5).

**Proof.** Induct on the execution order. Boolean substitution evaluates each input at the same value as (11). The native count of a ticket after the next execution is the previous count plus all new uses attached to it. Equations (9) and (12) make the prepared counter equal its cap. Each returned Boolean is its native evaluation. This proves the inductive invariant for every row. A guarded execution contributes zero on the inactive branch and the just-proved result on the active branch, so the invariant also covers conditionals. Equation (5) is equivalent to every resulting capped count being at most \(k\). \(\square\)

The theorem permits a later context to introduce more input sources, more tickets, more executions, new equality assumptions between inputs, or additional conditionals. It does not authorize cycles, ticket replenishment, tests of the remaining budget, or trace-sensitive observations. Those changes need a different native summary theorem.

Two assembly orders for the same acyclic substitution give the same table, after consistent boundary renaming. One proof is (2). Another is the execution invariant plus uniqueness of the native values and the associative law for \(\oplus_k\). Re-executing a fragment instead of referring to its already computed value is a different native calculation, not a different assembly order of the same one.

## 5. The requested correlation distinction

Let \(k=1\). Prepare

\[
P(u)=\mathsf{when}\ u\ (\mathsf{spend}\ \tau),\qquad
N(v)=\mathsf{when}\ \neg v\ (\mathsf{spend}\ \tau).
\]

Each fragment's possible counter values are \(\{0,1\}\). Their exact prepared tables retain the dependence on their input:

| Input | \(P\)'s use | \(N\)'s use |
|---:|---:|---:|
| 0 | 0 | 1 |
| 1 | 1 | 0 |

### Figure 1. Two tests of one declaration

```mermaid
flowchart TB
    B["Boolean declaration b"]
    P["P: spend τ when input = 1"]
    N["N: spend τ when input = 0"]
    T["Ticket declaration τ"]
    S["Cumulative use: 1"]
    B -->|"u refers to b"| P
    B -->|"v refers to b"| N
    T -.->|"ticket identity"| P
    T -.->|"ticket identity"| N
    P -->|"add use"| S
    N -->|"add use"| S
```

Solid arrows to the fragments select Boolean values. Dashed arrows identify the ticket declaration. The final arrows add uses; they do not identify values. Both executions run once, in the stated native sequence.

With \(u=v=b\), the cumulative use is

\[
[b]+[\neg b]=1.
\]

The reader checks the two rows and licenses the insertion. With \(u=a\) and \(v=b\) independently varying, the reader instead obtains:

| \(a\) | \(b\) | \(P(a)\) | \(N(b)\) | Total | License at this row |
|---:|---:|---:|---:|---:|---|
| 0 | 0 | 0 | 1 | 1 | yes |
| 0 | 1 | 0 | 0 | 0 | yes |
| 1 | 0 | 1 | 1 | 2 | no |
| 1 | 1 | 1 | 0 | 1 | yes |

The conflict is the actual native run \(a=1,b=0\). The first conditional spends \(\tau\), the second conditional also spends \(\tau\), and (5) fails. There is no hidden inference about mutual exclusion: the exposed row displays its failure.

A “may spend \(\tau\)” interface merges \(P\) and \(N\). The legal native exterior

\[
C[-]=P(b);[-](b)
\]

separates them: \(C[N]\) is safe, while \(C[P]\) spends twice at \(b=1\). The same summary also loses the difference between the two requested attachment maps. Keeping a source identifier without keeping the dependence of use on that source is insufficient.

Returned values must remain correlated with uses too. A fragment that returns \(\neg a\) and spends iff \(a\) has exactly the joint pairs

\[
(\mathsf{output}=1,\mathsf{use}=0),\qquad
(\mathsf{output}=0,\mathsf{use}=1).
\]

A later fragment that spends iff that output is true is safe. Replacing the joint relation by independent output and use ranges invents the pair \((1,1)\), falsely reporting a double spend. Thus exactness requires relations among all attributes a later native rule can combine, not just input identities or individual counter ranges.

## 6. An exterior chosen after preparation

Prepare these three fragments independently:

\[
\begin{array}{lll}
F(p):&\mathsf{spend}\ \tau\ \mathsf{iff}\ p;&\mathsf{return}\ f=\neg p,\\
G(q,r):&\mathsf{spend}\ \tau\ \mathsf{iff}\ q\land r;&\mathsf{return}\ g=q\land\neg r,\\
H(s):&\mathsf{spend}\ \tau\ \mathsf{iff}\ s;&\mathsf{return}\ ().
\end{array}
\]

Only now choose the exterior

\[
p\leftarrow a,\quad q\leftarrow F.f,\quad r\leftarrow b,
\quad s\leftarrow G.g.
\]

### Figure 2. Successive returned values determine later guards

```mermaid
flowchart TB
    A["source a"] -->|"p"| F["F: f = not p; use τ iff p"]
    B["source b"] -->|"r"| G["G: g = q and not r; use τ iff q and r"]
    F -->|"q = f"| G
    G -->|"s = g"| H["H: use τ iff s"]
```

All three ticket references identify \(\tau\). The reader needs only the prepared rows and the four indicated attachments.

| \(a\) | \(b\) | \(F.f\) | \(G.g\) | Uses by \((F,G,H)\) | Total |
|---:|---:|---:|---:|---|---:|
| 0 | 0 | 1 | 1 | \((0,0,1)\) | 1 |
| 0 | 1 | 1 | 0 | \((0,1,0)\) | 1 |
| 1 | 0 | 0 | 0 | \((1,0,0)\) | 1 |
| 1 | 1 | 0 | 0 | \((1,0,0)\) | 1 |

Its native readback is

```haskell
when a                 (spend tau)
when (not a && b)      (spend tau)
when (not a && not b)  (spend tau)
return ()
```

The three guards partition the input valuations. The composed interface can be simplified to the constant counter \(1\), while retaining whatever boundary schema is declared for subsequent attachment. Under the selected resource equivalence it also reads back as `spend tau; return ()` after removal of unused input requirements by semantic lowering.

For a refused unfamiliar composition, keep \(F\) and \(G\), introduce a fresh source \(c\), and feed \(H\) with \(\neg a\land\neg c\). The new native guards are

\[
a,\qquad \neg a\land b,\qquad \neg a\land\neg c.
\]

At \(a=0,b=1,c=0\), the last two are both true. The exposed counter is overflow, and native readback gives two spends of \(\tau\). Fixing \(c=b\) restores the earlier partition. This checks dependence on a new exterior, not merely equality of two preselected local tables.

The regroupings \((F;G);H\) and \(F;(G;H)\) return the same contract when the intermediate interface retains the signal still needed by the last attachment. The executable checks both against the flat native substitution for capacities zero through three.

## 7. Native readback without the resource program

The prepared table itself suffices. For an input row \(v\), let

\[
\chi_v(X)=\bigwedge_{x\in X}
\begin{cases}x&v(x)=1,\\\neg x&v(x)=0.\end{cases}
\]

The empty conjunction is true. Define an output formula for each returned Boolean \(o\), and threshold guards for each ticket \(t\):

\[
e_o=\bigvee_{v:S_M(v).o=1}\chi_v,
\qquad
g_{t,j}=\bigvee_{v:S_M(v).c_t\ge j}\chi_v
\quad(1\le j\le k+1).                                      \tag{13}
\]

The empty disjunction is false. Emit one guarded spend of \(t\) for every nonempty \(g_{t,j}\), followed by the returned formulas \(e_o\). At any valuation, exactly one row predicate is true. Therefore the returned values match that row, and exactly \(c_t\) threshold guards are true for ticket \(t\). The native count is its recorded capped count. Capping again does not change it. This proves

\[
\operatorname{prepare}(\operatorname{readback}(S))\equiv S.    \tag{14}
\]

Equivalence in (14) permits unused environment declarations and zero ticket coordinates to be omitted. It is equality of the extended joint Boolean/count functions, not literal equality of their column lists.

The reader can inspect a warrant in native terms by expanding (13), or by reading the shorter original guards if retained. Neither requires the original derivation or a rerun of its checker. For a failed row, the displayed valuation and ticket count already witness failure of (5); the canonical readback supplies a native program realizing that failure.

## 8. Change a source premise; preserve a presentation

Three changes distinguish mathematics from notation.

**Change the admitted runs.** For the independent pair in Section 5, change \(E=\mathsf{True}\) to \(E=(a=b)\). The conflicting row \((1,0)\) is no longer admitted; the two remaining rows are safe. The interface keeps the whole table and records the new premise explicitly. It does not erase the old row from a generally reusable fragment.

**Change the ticket rule.** Change the native capacity from one to two. The independent pair has maximum native use two and becomes legal. The new monitor has marks \(0,1,2,\mathsf{overflow}_{\ge3}\). It must be recompiled from the native source. An old overflow mark means “at least two,” so it cannot be relabelled as the exact count two: a two-spend program and a three-spend program had the same old mark but different new licenses.

**Change only the presentation.** Replace the two expressions of \(G\) by

\[
q\land\neg r=\neg(\neg q\lor r),\qquad
q\land r=\neg(\neg q\lor\neg r).
\]

The native truth tables are equal, so (10) is unchanged. A fresh named intermediate with its defining Boolean equation gives the same result after elimination. Consistent renaming of input, output, or ticket declarations gives an isomorphic interface by coordinate renaming. These transformations preserve all licenses because (11)–(12) commute with those renamings.

## 9. A native binding discipline

### 9.1 Types, declarations, terms, and equality

Use the Church-style simply typed lambda calculus

\[
A ::= \mathsf{Bool}\mid A\to A,
\]

with variables, annotated lambdas, application, Boolean constants, and conditionals. A declaration has an identity, a type, and an optional printed label. A variable refers to a declaration identity. Printed labels are not identities. Before preparation, bound identities are made pairwise distinct and distinct from free identities by alpha renaming.

Typing is the ordinary syntax-directed judgment: a variable has its declaration's type; an application requires an arrow whose domain equals the argument type; an abstraction extends the environment by a fresh declaration and returns an arrow; a conditional has a Boolean condition and equally typed branches. Types are finite annotated expressions, so all these checks are effective.

Split an open term's declared free inputs into fixed external declarations \(E\) and explicitly substitutable formal declarations \(P\), with disjoint identities. Write

\[
E;P\vdash M:A.                                                \tag{15}
\]

Ordinary insertion preserves the identities in \(E\). An explicit typed substitution may replace declarations in \(P\). A term extracted from an existing lexical scope can be prepared in this discipline by abstracting each desired dependency on a local binder into a formal declaration. The construction does not silently reinterpret an inherited external declaration as a new surrounding binder.

The preserved native data are the typing judgment, the exact free declaration identities and their types, and the actual readback term up to **alpha equivalence**. Alpha equivalence renames bound identities bijectively and preserves free identities. No beta or eta quotient is imposed. Evaluation or beta reduction may explain an example, but it is not the equality used to identify the term payloads.

### 9.2 Native openings

A typed template may have finitely many distinct openings

\[
h[d_1,\ldots,d_r]:A.
\]

Each opening identity names one syntax position. Its listed declarations must be visible at that position. The list explicitly permits formal arguments to refer to those declarations. An ordinary opening has the empty list. The source task supplies this distinction between ordinary substitution and explicit parameter availability; the construction turns it into marks and attachment tests.

A hole's native judgment also specifies the fixed external environment available there. That environment is part of the displayed opening contract, even if some of its declarations are not used elsewhere in the current template. Omitting it would make a future insertion depend on hidden contextual metadata.

An offered declaration can be a fixed external declaration, a formal declaration of the surrounding template, or a declaration introduced by an enclosing lambda. Its provenance determines whether using it adds a free requirement to the final expression or is discharged by that enclosing lambda.

Fillers are completed terms, with no unresolved openings. A template may retain other unfilled openings after one insertion. Once completed, the result can be inserted into any later template. General simultaneous substitution of arbitrary completed terms for formal variables is also permitted. These operations cover all finite assemblies in the stated native discipline, with no bound on depth or number of successive steps.

### 9.3 Derive the contract by the native rules

For a completed term, compute its type and exact free support together:

\[
\begin{aligned}
\operatorname{FV}(d)&=\{d\},\\
\operatorname{FV}(MN)&=\operatorname{FV}(M)\cup\operatorname{FV}(N),\\
\operatorname{FV}(\lambda d:A.M)&=\operatorname{FV}(M)\setminus\{d\},\\
\operatorname{FV}(\mathsf{if}\ L\ \mathsf{then}\ M\ \mathsf{else}\ N)
 &=\operatorname{FV}(L)\cup\operatorname{FV}(M)\cup\operatorname{FV}(N).
\end{aligned}                                                \tag{16}
\]

Boolean constants have empty support. Unions and differences are by declaration identity, not printed spelling. Split the resulting support according to (15):

\[
K_M=(A,E_M,P_M),\qquad
E_M=\operatorname{FV}(M)\cap E,\quad
P_M=\operatorname{FV}(M)\cap P,                               \tag{17}
\]

retaining each declaration's type. Unused assumptions are dropped from the **required** support by strengthening, proved directly by the same syntax induction: removing a declaration that no variable refers to changes no typing premise. Weakening permits the result to be used again in a larger environment. A context contract additionally retains the support of its syntax outside unresolved holes, and for each hole its expected type, available external environment, and offered declarations with their provenance.

A listed offer is a possible future dependency, not a present use. It must remain in the opening contract until the opening is filled. This is the binding instance of the separator condition: declarations reachable by a future native attachment have not yet become eliminable local data.

The graphical boundary therefore distinguishes:

| Native fact | Required exposed information |
|---|---|
| An inherited free reference | Its fixed declaration identity and type |
| An explicitly abstracted parameter | Its formal identity, type, and need for a supplied argument |
| A binder available at an opening | That binder's declaration identity and type, marked as locally bound |
| A term result | Its inferred type |
| An unresolved opening | Expected type, available external environment, and offered declaration list |

Use multiplicities are absent because this source permits contraction and weakening. A formal may be used repeatedly, several formals may be routed to one declaration, and a declared but unused formal need not be supplied. The omission of multiplicities follows from these native rules; it would be unjustified for a different resource discipline.

## 10. Exact binder attachment and its proof

Let an opening have expected type \(A\), fixed external environment \(E_h\), and offered declaration list \(O_h\). Let the prepared filler have \(K_F=(B,E_F,P_F)\). A routing attachment \(\rho\) is licensed exactly when:

1. \(A=B\);
2. every declaration in \(E_F\) is the identical declaration, with the identical type, in \(E_h\);
3. \(\rho\) assigns every used formal in \(P_F\) to a declaration in \(O_h\) of the same type.

The map need not be injective. No entry of \(E_F\) may be redirected by this routing operation. A missing external declaration is an unsatisfied premise of the requested judgment; adding it changes that judgment. A target declaration that exists elsewhere but is not offered at this opening does not license the route.

For a general term argument, first use typed simultaneous substitution to instantiate formal parameters by prepared terms of the required types. Remaining formal variables are then routed at the opening. Any permitted term argument can be obtained this way: keep its fixed external references from \(E_h\) unchanged; replace its references obtained through offered declarations by fresh formals; prepare that term, substitute it as the argument, and finally route those formals to the corresponding offered declarations. An external declaration available through \(E_h\) need not also be listed in \(O_h\). Fixed external references preserve their identities throughout.

### 10.1 Typed substitution and exact support

Let \(S\subseteq P_M\), and let \(\sigma(p)\) be a completed prepared term of the declared type of \(p\), for every \(p\in S\). Assume the target external/formal environments agree on identities, roles, and types. Then

\[
M[\sigma]:A,
\qquad
\operatorname{FV}(M[\sigma])=
  (\operatorname{FV}(M)\setminus S)
  \cup\bigcup_{p\in S}\operatorname{FV}(\sigma(p)).              \tag{18}
\]

Substitution is simultaneous: it does not substitute again into a newly inserted argument. Bound declarations are freshened to avoid all free declarations of arguments before copying.

**Proof.** Induct on the finite term. In each recursive call restrict the substitution domain to the formal declarations actually free in that subterm; unused assignments contribute no argument support there.

- At a replaced variable, its argument has precisely the required type and support. At an unreplaced variable, its original type and declaration identity remain.
- Application uses the two inductive typing conclusions and unions their exact supports. A conditional uses the three conclusions; its branches still have equal type.
- At an abstraction, choose its bound declaration fresh for every argument's free declarations and all other allocated declarations. Apply induction to the body in the extended environment. Abstract the same type and remove that bound declaration from support. Freshness ensures that removing it removes no inserted free reference, which gives (18).
- Constants are unchanged and contribute no free support.

These are all constructors. \(\square\)

### 10.2 Filling a template

For a routing attachment, each argument \(\sigma(p)\) is the variable referring to \(\rho(p)\). Apply the previous theorem in the native environment at the opening. The outer template's already established typing derivation then gives the result type. Every routed declaration introduced by an enclosing lambda is discharged by that lambda. Routed external or surrounding formal declarations contribute to the new external or formal support. The filler's fixed external support remains free.

The new contract is computed from these sets, the result type of the template, and its remaining hole contracts. No inference over the inserted term's syntax is needed to compute that contract.

**Binding composition theorem.** The three attachment conditions are sound and complete for the specified typed contextual substitution rule. The updated support is exact, every accepted readback has the original type and intended declaration references, and the completed result supports further typed contextual substitution.

**Proof.** Soundness and the update follow from (18) and the preceding paragraph. For completeness, an instance of the native contextual substitution rule has a filler of the opening's type, all its fixed external premises available, and a type-correct argument for each used formal over the permitted declarations. These are exactly the three tests, or their prepared-term elaboration. No further condition is introduced by the display. The update has the form (17), so the same theorem applies again. \(\square\)

The completeness claim is relative to **the specified typing and substitution judgment**. It does not assert that every raw replacement whose final syntax happens to admit some different typing is allowed. For example, simultaneously changing both \(f:A\to\mathsf{Bool}\) and \(x:A\) in \(fx\) to declarations of types \(C\to\mathsf{Bool}\) and \(C\), for \(C\ne A\), is not substitution in the original typed judgment. Re-elaborating that changed problem is a different task.

### 10.3 Assembly order

For compatible substitutions, define the normalized composite by

\[
(\tau\star\sigma)(p)=
\begin{cases}
\sigma(p)[\tau],&p\in\operatorname{dom}(\sigma),\\
\tau(p),&p\notin\operatorname{dom}(\sigma),\ p\in\operatorname{dom}(\tau),\\
p,&\text{otherwise}.
\end{cases}                                                   \tag{19}
\]

Then

\[
(M[\sigma])[\tau]=_\alpha M[\tau\star\sigma].                  \tag{20}
\]

For a variable, (20) is (19). Application and conditionals preserve the inductive equalities. For a lambda, choose a common fresh declaration avoiding the finite union of the two substitutions' free declarations, use induction on its body, and abstract. This proves (20).

Independent fillings of distinct holes by completed fillers commute up to alpha equivalence. Their inserted terms have no unresolved openings that could make one fill act on the other, and freshening preserves the original scope of each opening. For dependent substitutions, one must use (19). Blindly reversing them is false:

\[
x[x:=y][y:=\mathsf{true}]=\mathsf{true},\qquad
x[y:=\mathsf{true}][x:=y]=y.
\]

Thus the promised invariance concerns different orders denoting the **same native substitution**, exactly as requested.

## 11. The free-variable and explicit-parameter cases

Give the external declaration printed `y` identity \(e\), and the lambda declaration also printed `y` identity \(d\), with \(e\ne d\).

The fragment consisting of free `y` has

\[
K_F=(\mathsf{Bool},\{e:\mathsf{Bool}\},\varnothing).
\]

Replacing the free \(x\) in \(\lambda d:\mathsf{Bool}.x\) by that fragment gives

\[
(\lambda y.x)[x:=y]=_\alpha\lambda z.y.                       \tag{21}
\]

The inserted reference targets \(e\). The surrounding binder has identity \(d\), so it cannot capture the reference merely because their printed labels agree. The result has free support \(\{e\}\).

Now prepare a formal variable \(p\), with

\[
K_P=(\mathsf{Bool},\varnothing,\{p:\mathsf{Bool}\}).
\]

At the explicit opening \(\lambda d:\mathsf{Bool}.h[d]\), route \(p\mapsto d\). The result is

\[
\lambda d:\mathsf{Bool}.d=_\alpha\lambda z.z,                 \tag{22}
\]

with empty free support.

### Figure 3. Same printed letter, different declaration references

```mermaid
flowchart TB
    subgraph Ordinary["Ordinary free-variable insertion"]
        L1["λ declaration d"] -->|"body"| V1["variable reference"]
        V1 -->|"refers to e"| E["external declaration e, printed y"]
    end
    subgraph Explicit["Explicit parameter attachment"]
        L2["λ declaration d"] -->|"body"| V2["variable reference"]
        V2 -->|"p routed to d"| L2
    end
```

The back-reference in the right-hand figure is a declaration reference, not an evaluation cycle. Both term trees remain finite and well scoped.

Changing the binder's printed label, or consistently alpha-renaming its identity and its offered references, leaves (21) and (22) unchanged up to alpha equivalence. Displaying the binder's present spelling alone cannot provide this invariance.

The coarser interface that retains only the result type and the letter `y` merges these cases. A native exterior requesting a **closed** function accepts (22) and refuses the missing external premise of (21). Alternatively, supply external \(y=\mathsf{false}\) and apply each function to \(\mathsf{true}\): (21) returns false, while (22) returns true. Both are explicit native separating tests.

Even after distinguishing external and formal roles, erasing declaration identity fails. A target environment with \(e_1:\mathsf{Bool}\) but without \(e_2:\mathsf{Bool}\) accepts the reference to \(e_1\) and refuses the reference to \(e_2\). Equal types do not make them the same premise.

Refusals have precise native explanations:

| Refused attachment | Failed native requirement |
|---|---|
| Route a fixed external `y` to the surrounding binder | Changes the intended free declaration; it is not the requested substitution |
| Route a formal to a binder not listed at the opening | The contextual substitution rule has not made that declaration available |
| Insert a term requiring an absent external declaration | A typing premise of the target judgment is missing |
| Route a function-typed formal to a Boolean binder | Parameter and argument types disagree |
| Insert a term of the wrong result type | The opening's expected type is not established |

Changing the native opening from \(h[]\) to \(h[d]\) changes which parameter attachment is legal. Changing only the printed name of \(d\) does not. These give, within the binding instance, a changed source premise and a presentation-preserving variation.

## 12. A second unfamiliar composition and native readback

First prepare

\[
F=\mathsf{if}\ p\ \mathsf{then}\ y\ \mathsf{else}\ q,
\]

where \(y\) is a fixed external Boolean and \(p,q\) are formal Booleans. Its derived signature is

\[
(\mathsf{Bool},\{y:\mathsf{Bool}\},\{p:\mathsf{Bool},q:\mathsf{Bool}\}).
\]

Only afterwards choose the typed native template

\[
C[-]=\lambda u:\mathsf{Bool}.\;
      (\lambda f:\mathsf{Bool}\to\mathsf{Bool}.f\,u)
      (\lambda v:\mathsf{Bool}.h[u,v]).
\]

The opening expects a Boolean, permits the global premise \(y\), and offers the two binder declarations \(u\) and \(v\). Attach \(p\mapsto u\), \(q\mapsto v\). All three tests in Section 10 succeed. The exact native readback is

\[
\lambda u:\mathsf{Bool}.\;
(\lambda f:\mathsf{Bool}\to\mathsf{Bool}.f\,u)
(\lambda v:\mathsf{Bool}.\mathsf{if}\ u\ \mathsf{then}\ y\ \mathsf{else}\ v). \tag{23}
\]

The new type is \(\mathsf{Bool}\to\mathsf{Bool}\), its free support is exactly \(\{y\}\), and it has no remaining formal parameters. The two routed references are discharged by their corresponding lambdas; the external reference is not.

Next choose a new exterior that applies its opening to true. Insert (23), obtaining a Boolean term with free support \(\{y\}\). Its native beta calculation is

\[
\begin{aligned}
&\bigl(\lambda u.(\lambda f.fu)(\lambda v.\mathsf{if}\ u\ \mathsf{then}\ y\ \mathsf{else}\ v)\bigr)\mathsf{true}\\
&\quad\longrightarrow
(\lambda f.f\,\mathsf{true})
 (\lambda v.\mathsf{if}\ \mathsf{true}\ \mathsf{then}\ y\ \mathsf{else}\ v)\\
&\quad\longrightarrow
(\lambda v.\mathsf{if}\ \mathsf{true}\ \mathsf{then}\ y\ \mathsf{else}\ v)\mathsf{true}
\longrightarrow y.
\end{aligned}
\]

The beta steps explain its value. They do not identify its retained term with `y` under the alpha-only reading. Neither insertion requires retyping \(F\). The reader checks the opening signatures and declaration routes, then can expand the term payload for the displayed native calculation.

## 13. What may remain hidden, and what must be reopened

The construction separates three operations that otherwise risk being conflated.

| Operation | Resource calculations | Typed lexical templates |
|---|---|---|
| Preparation | Infer declarations and evaluate the exact joint table from native syntax | Infer types, exact support, and hole availability from native syntax |
| Decide an insertion | Inspect connection maps, the joint table, the ambient premise, and the budget test | Inspect types, fixed external identities, offered declarations, and explicit parameter assignments |
| Produce a native warrant | Print the admitted rows or a conflicting valuation; optionally synthesize (13) | Instantiate the typed substitution theorem and the outer template's already established judgment |
| Produce full native readback | Synthesize a guarded program from the table alone | Expand the retained term or composition recipe and perform capture-avoiding substitution |
| Reuse the result | Compose its new joint table | Use its updated type, support, and remaining hole signatures |

For resource calculations the original AST and derivation can be discarded after preparation. The executable's prepared resource type has no AST field. For binding, the prepared type stores a native term payload, not a typing derivation. Its `fill` and `substitute_parameters` functions check the contracts and compute the next contract without invoking the compiler or native typechecker.

The binding executable materializes the inserted syntax eagerly, so it traverses and freshens that payload while performing insertion. Licensing itself uses the displayed contracts. A delayed composition recipe could postpone this traversal, but the delivered implementation makes no constant-time insertion claim. A reader who wants the complete printed lambda term or its alpha class must inspect or expand the payload. That cost is explicit.

**Why the compatibility signature cannot replace the term.** A free variable \(y\) and the term \((\lambda z:\mathsf{Bool}.z)y\) have the same type and exact free support, but they are not alpha equivalent: their syntax constructors differ. More generally, the terms \(f^n x\) for \(n=1,2,\ldots\), under fixed \(f:A\to A\) and \(x:A\), have the same type and free support and pairwise different alpha classes. If the reading preserves those classes, some unbounded term data or a reference to those data must remain accessible. A compatibility signature alone cannot do so.

This is a substantive improvement over storing a full derivation and rerunning its native checker after each insertion: the interface theorem discharges later compatibility from summaries. It is not a claim that the exact term can be recovered after all data determining it have been discarded.

## 14. Why uniformly bounded hidden interfaces fail

### 14.1 Resource lower bound

Fix \(n\) named Boolean declarations and one capacity-one ticket. For each Boolean function

\[
f:\{0,1\}^n\to\{0,1\},
\]

let \(M_f\) spend exactly when \(f\) is true. To give every term literally the same syntactic free declarations, conjoin its guard with \(\bigwedge_i(x_i\lor\neg x_i)\). Every \(M_f\) is individually safe.

If \(f\ne g\), choose a valuation \(v\) with different outputs, orienting them so \(f(v)=1,g(v)=0\). The native exterior fixes the fragment inputs to \(v\), then spends the same ticket once. It accepts \(M_g\) and rejects \(M_f\). Equivalently, an exterior with variable inputs can spend only when \(\chi_v\) holds: outside \(v\) the exterior spends zero, and at \(v\) it separates them.

Therefore any exact interface for all these contexts must distinguish all

\[
2^{2^n}
\]

fragments. A fixed-length binary encoding needs at least \(2^n\) bits; arbitrary finite binary strings with maximum length \(L\) require \(2^{L+1}-1\ge2^{2^n}\), hence \(L\ge2^n\). All labels, lookup references, edge endpoints, and consulted auxiliary tables count as information. A mark labelled by an arbitrary truth table is not a bounded-information mark.

This proves an obstruction for interfaces with a uniform bound on total exposed and consulted information. It is not an obstruction to finite per-fragment diagrams. The truth table of the guard achieves the required \(2^n\) guard bits once the boundary schema is fixed. Symbolic guards or decision diagrams can be shorter on particular families; this argument prevents a uniformly smaller worst-case information bound over all Boolean functions.

For \(m\) returned Booleans and \(t\) tickets, the full row payload of (10) uses

\[
2^n\bigl(m+t\lceil\log_2(k+2)\rceil\bigr)
\]

bits with fixed-width counter fields, in addition to declaration labels, types, and table metadata. A direct compiler evaluates the finite source at all \(2^n\) valuations. A composition similarly evaluates each prepared execution once for each outer valuation. The theorem gives exactness and termination, not a uniform efficiency claim.

### 14.2 Declaration-routing lower bound

At an opening beneath \(N\) Boolean binders, offer all their distinct declarations \(d_1,\ldots,d_N\). Routing one formal variable to \(d_i\) produces

\[
\lambda d_1:\mathsf{Bool}.\cdots\lambda d_N:\mathsf{Bool}.d_i.
\]

The \(N\) choices have the same type and are closed. They are contextually distinguishable: for \(i\ne j\), apply the function to a Boolean tuple whose \(i\)-th and \(j\)-th entries differ. Thus an exact attachment description must distinguish \(N\) choices. A fixed-width selector needs at least \(\lceil\log_2N\rceil\) bits. A fixed bound on total information cannot support arbitrarily many offered declarations.

The attainable repair is precisely an address, a pointer to a typed declaration record, or an explicit route to that declaration in the displayed scope graph. A fixed finite **alphabet** remains possible; the lengths of addresses or routes may grow. Arbitrary printed names do not remove the cost or the need to preserve identity.

### 14.3 Delimited claims

The exact joint table need not be the smallest possible interface for every source or every choice of observations. Some distinct table rows may be indistinguishable by a restricted native context language. This document proves the particular necessary distinctions above and an explicit sufficient construction. It does not assert that generic relation projection computes a universally minimal interface.

If the source observes event order, add an exact trace summary or another proved adequate quotient; capped counts alone no longer suffice. If tickets can be replenished, old overflow may cease to be absorbing and (6) must be solved for the changed continuation operations. If binding is affine or linear, support sets must be replaced or supplemented by the usage information required by those typing rules. Those altered sources are outside the two stated classes, rather than unproved extensions of the present result.

## 15. Precisely the same inference, and the subject-specific work

The common design inference is:

> Preserve the identities and joint attributes that native substitution can relate across the cut; eliminate only variables that later native rules cannot address except through the retained relation.

In the resource instance, input identities determine which guards see the same valuation coordinate, ticket identities determine which counts add, and returned values remain related to their uses. The additional mathematics is the solved counter congruence, Boolean evaluation, and the universal budget test.

In the binding instance, declaration identities determine the referents of variable references, and provenance determines whether an attachment is an inherited free reference or an explicitly instantiated parameter. The additional mathematics is lexical scope, type compatibility, freshening, and the typed substitution lemma.

The two instances do not identify Boolean value equality with declaration identity. Their native equality relations are different. The same inference instructs the compiler to retain **the appropriate native relation**, instead of replacing it by a type, a spelling, or an independent range. Equations (2), (9), and (18) prove why the retained data continue to suffice after arbitrary finite further assembly.

The construction therefore goes beyond defining equivalence by agreement in all contexts. It computes the resource monitor from the continuation arithmetic, extracts native free declarations and scoped parameter availability, computes exact joint tables or exact support updates, and supplies concrete connection, refusal, and readback procedures. No exhaustive list of all future contexts, and no rerun of the original native derivation at each insertion, is required.

## 16. Reproduce the construction and its checks

The accompanying files require Python 3.10 or later and only the standard library:

| File | Function |
|---|---|
| `q153_resource.py` | Native Boolean syntax, exact natural-count evaluator, interface compiler, AST-free composition, conditional activation, licensing with witnesses, canonical native readback, and resource checks |
| `q153_binding.py` | Typed declaration syntax, contract compiler, scoped filling, general formal-term substitution, alpha comparison, native printing, and independent locally nameless validation |
| `replay_q153.py` | Runs both constructions and records source hashes and complete results |
| `verification.json` | The recorded output, including all demonstrated readbacks and refusals |
| `Q153-request-01.md` | The issued request, for comparison with the requirement table below |

From the extracted bundle directory, run:

```bash
python3 replay_q153.py --output verification.json
```

Either source module can also be run directly. The checks raise explicit exceptions on failures; they do not depend on Python's optional assertion mechanism. The output includes SHA-256 hashes of the three executable files so a result can be associated with the actual source used.

The reusable construction functions are `prepare`, `compose`, `activate`, `license`, and `canonical_readback` for resource calculations; and `prepare`, `fill`, `substitute_parameters`, `normalized_composite`, `alpha_key`, and `native_text` for binding. Inputs to `prepare` are native syntax and native declaration data. Subsequent operations consume the prepared contracts. Resource `compose` cannot access source syntax because its input type does not retain any.

The binder records are products of the compiler or of the proved assembly operations. Constructing a forged `Prepared` record manually is outside the interface contract. For alpha transport, `transport_contract` transports a **valid native renaming**; it does not purport to certify freshness against all undisplayed binders. The materializer obtains freshness by examining the finite payloads and allocating fresh identities.

### Recorded verification

All listed checks passed in the delivered run.

| Resource check | Number |
|---|---:|
| Native fragment preparations | 512 |
| Composed networks | 5,120 |
| Row comparisons with native Boolean substitution and uncapped counting | 17,970 |
| Native canonical readbacks | 5,632 |
| Conditional activation comparisons | 512 |
| Three-stage regrouping comparisons | 4 |
| Counter-quotient identities | 2,560 |
| Focused boundary checks | 5 |

The preparation checks range over all 16 Boolean output functions and all 16 Boolean guard functions on two inputs, at capacities one and two. The composition checks use every one-input output/guard combination on both sides, later constants, old and new sources, prior outputs, and distinct or identified tickets. The native comparison substitutes Boolean syntax and sums natural counts independently of prepared-table composition. The focused checks include a larger ambient premise, aliasing within one fragment, value reuse versus a repeated execution, and capacity mismatch.

| Binding check | Number |
|---|---:|
| Generated typed source terms | 195 |
| Term substitutions compared with independent de Bruijn substitution | 7,020 |
| Contextual fillings compared with independent de Bruijn insertion | 160 |
| Normalized substitution-composition comparisons | 7,020 |
| Independent two-hole fill orders | 9 |
| Alpha-renaming comparisons | 197 |
| Explicit invalid-operation refusals | 10 |
| Independent native type, free-support, and freshness checks | 14,217 |
| Repeated lambda-argument fresh-copy regression | 1 |
| Hidden unused-assumption regression | 1 |
| Unfilled-context alpha transport | 1 |

The binding source enumeration has node sizes one through four, result type `Bool` or `Bool -> Bool`, the finite declared variable environment in the code, and the explicitly restricted application-domain types in `enumerate_typed`. Each generated source receives 36 complete argument tables. It is a finite implementation check, not enumeration of arbitrary type annotations or of all contexts. The arbitrary-size result follows from the proofs in Sections 2, 4, and 10.

No claim that finite testing proves the unbounded theorem is needed. The mathematical proof establishes that theorem; the independent computations check that the delivered implementation realizes its stated operations and examples.

## 17. Relationship to the supplied project references

The following documents were read at the commit named by the request. They motivate the distinctions being resolved here; the present proofs do not assume unproved conclusions from them.

| Reference | Relevant distinction |
|---|---|
| [Q06: fixed-boundary normalization and declaration routing](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1de9bbe/archive/docs/research/addressed/Q06.md) | Its term constructions preserve declaration references and fixed boundaries. Here the source scope rules also determine which declarations an open substitution must expose, and which are rigid versus explicitly instantiable. |
| [Q127: typed composition of path proofs](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1de9bbe/archive/docs/research/addressed/Q127.md) | It explicitly supplies a proof-equivalence policy for its path source. Here resource equality and alpha-sensitive term readback are stated separately, so a legality summary is not mistaken for a complete proof invariant. |
| [Q123: a matrix calculus with supplied ports](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1de9bbe/archive/docs/research/addressed/Q123.md) | Its matrix task already supplies ordered port boundaries. Here declaration terminals and dependence summaries are extracted from native lookups, budget rules, and binding rules. |
| [Q138: replacements in a supplied calculation](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1de9bbe/archive/docs/research/addressed/Q138.md) | It develops replacement summaries for a supplied finite calculation. Here closure under native constructors proves sufficiency for arbitrarily many subsequently chosen finite contexts. |

No novelty claim is made for truth tables, declaration pointers, capture-avoiding substitution, relation projection, or the substitution lemma. The result required here is their explicit derivation and combination into a boundary construction with stated scope, exact licensing, readback, separating contexts, and an attainable response to the hiding obstruction.

## 18. Disposition of the request

| Requirement | Resolution |
|---|---|
| Precisely specified native starting material | Sections 3 and 9 define the two sources, their substitutions, and preserved judgments |
| Separate supplied design policy from discovered interface | Section 1; the counter alphabet is solved in Section 3.2 and declaration requirements extracted in Section 9.3 |
| Prepare before seeing the exterior | Sections 3.3, 6, and 12; preparation has no context enumeration input |
| Reader licenses and performs insertion from exposed data | Sections 4 and 10; hole external environments are exposed as well as currently used assumptions |
| Native explanation of refusal | Sections 5, 6, and 11; executable output records concrete runs or failed typing/scope premises |
| Further substitution and soundness/completeness | Exact-boundary theorem, resource composition theorem, and binding composition theorem |
| Equivalent orders of assembly | Sections 2.3, 4, and 10.3, with the normalized native substitution law |
| Shared versus independent Boolean source | Section 5, including the conflicting valuation \((1,0)\) |
| Free variable versus offered bound parameter | Section 11, including alpha-invariant declaration routes |
| A coarser interface that fails | Sections 5 and 11, with explicit native separating contexts |
| Same inference applied to different causes | Section 15 identifies the common boundary condition and the separate subject-specific proofs |
| Worked figures and unfamiliar native readbacks | Figures 1–3 and Sections 6, 7, and 12 |
| Reproducible construction | The complete source modules, replay command, and verification output in Section 16 |
| A changed premise and a preserved presentation | Sections 8 and 11 |
| Preparation, exposed information, and reopening costs | Section 13 |
| Obstruction and attainable repair | Section 14: unbounded exact tables and declaration routes; retained term data when alpha-sensitive readback requires it |

All requirements are resolved for the explicitly stated growing classes. Their hypotheses are verified by the native rule analyses and induction proofs above. The outside cases listed in Section 14.3 are limits of the theorem, not additional claims left awaiting proof.


