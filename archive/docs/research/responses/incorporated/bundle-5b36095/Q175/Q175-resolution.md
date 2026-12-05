# Q175 resolution — Deriving dependencies before choosing procedures

## Result and scope

There is a positive answer for independently specified procedures whose native meanings admit effective, constructive elimination. The calculation has two distinct outputs:

1. a condition on actual returned evidence under which a native answer can be constructed, together with that construction;
2. a policy choosing procedures and their permitted parameters so that every permitted outcome satisfies the condition or reaches another guaranteed continuation.

The condition must include the whole native request. Equality of a convenient intermediate label need not suffice. An existence answer, a quotient label, a complete set of certified alternatives, and an actual selected witness grant different capabilities.

This report supplies:

- an exact criterion and optimizer for direct or two-call protocols;
- a uniform arithmetic application deriving a gcd interface, its refinement under a native bound, and a native witness decoder;
- a second uniform application deriving linear measurement requirements and decoders, with an all-length optimal call-cost theorem;
- explicit information and control obstructions, and realizable repairs;
- executable finite instances, complete outcome traces, independent native checks, and cost ledgers.

The arithmetic application does not receive a common key, a prescribed order, an adapter, or a native decoder. The linear application does not receive a sufficient set of measurements or decoding coefficients. Both derive those from their native equations and the independently grounded procedure contracts.

The general control algorithms used after these derivations are established methods. No new universal synthesis paradigm, unrestricted optimum, or empirical speed advantage is claimed. In particular, semantic query planning can already derive access plans from source constraints and proofs [R1, R2]. The additional work required by this request is made explicit and checked here.

## 1. What the inputs must mean

### 1.1 Native evidence and identity

A brief specifies a subject instance \(s\), admissible native evidence \(w\), and the judgment \(G(s,w)\) that the reader must establish. It also specifies whether the request is existential or concerns an actual earlier selection.

For example, these are different requests:

\[
\exists z\; A(z\bmod m)\land B(z\bmod n),
\qquad
\text{recover the actual selected vector }x_\tau.
\]

In the first, a protocol may choose any valid \(z\), but any required proofs of \(A\) and \(B\) must be obtained lawfully. In the second, a vector satisfying the source laws is insufficient: the output must equal \(x_\tau\).

Every returned proof or path has a stable record identity. Copying a reference preserves its denotation. Rereading another nondeterministic result does not identify it with the earlier result. An equality of numerical summaries does not identify the records that produced them. Source versions and selection tokens are retained when their identity is part of the task.

### 1.2 Independently stated contracts

Each procedure specifies:

- lawful inputs, including available source tokens and the exact selector language;
- a nonempty relation of permitted outcomes for every lawful call;
- the native meaning of every returned field or proof token;
- permitted observations, retention, copying and rereading;
- any state change or consistency requirement between calls;
- costs, and whether refusal is a permitted outcome.

A refusal is an outcome. A contract with no outcome is not a successful procedure. A totality guarantee must be present when termination is required.

Independent grounding in the native subject is indispensable. A type such as “integer plus certificate” does not state whether an integer denotes a residue, a station name or a measurement. The procedure author supplies that procedure's meaning; the designer does not receive a cross-procedure identification.

The two constructive families below are read-only and stateless. Except where explicitly changed, their outcome choices can be repeated adversarially. No fairness assumption is made.

### 1.3 Correctness quantifier

A policy may branch only on permitted observations and retained information. It is successful when it terminates with valid native evidence on **every** permitted outcome history.

At an information state \(B\), the stopping condition is

\[
\exists\text{ one executable output term }d\quad
\forall h\in B,\ G(s_h,d(h)).
\tag{1}
\]

Here the same term may refer to retained records; those references denote their actual earlier values. Equation (1) is not the weaker condition \(\forall h\exists w\,G(s_h,w)\). Nor is positive probability of success sufficient. This universal treatment of nondeterminism is the total-correctness interpretation used in weakest-precondition reasoning [R3].

## 2. Derive the compatibility condition and decoder

Suppose candidate procedures return records \(l\) and \(r\). Substitute their separately stated native meanings into the native evidence judgment. Eliminate variables that the final evidence need not retain. The desired result is:

\[
J(l,r)
\quad\text{and a partial executable term}\quad
D(l,r),
\tag{2}
\]

with

\[
J(l,r)\iff
\exists w\text{ in the admitted native completion class}:
G(s,w)\text{ using the actual records }l,r.
\tag{3}
\]

Whenever \(J(l,r)\) holds, \(D(l,r)\) must construct such a \(w\), and it must be undefined otherwise. Both directions of (3) matter. A sufficient condition can construct a sound protocol but cannot justify completeness or a negative result. A Boolean decision without a witness construction cannot satisfy an evidence-producing task. Completeness is relative to the admitted native completion class unless (3) has been proved for every native completion.

“Eliminate” is a structural hypothesis, not an oracle hidden in the theorem. Sections 4.2 and 7.2 actually perform this calculation: extended Euclid eliminates simultaneous congruences, and Gaussian elimination establishes whether measurements determine the required linear quantity. Their derivations are uniform in new inputs. They do not enumerate complete native solutions before selecting procedures.

### 2.1 Residuals identify distinctions relevant to future uses

For a specified class \(R\) of lawful continuations, define

\[
\rho(l)=\{r\in R:J(l,r)\}.
\tag{4}
\]

Two records can be substituted for each other in every compatibility test exactly when their residuals agree:

\[
l\equiv_J l'\iff \rho(l)=\rho(l').
\tag{5}
\]

**Proof.** Equal residuals give the same answer for each \(r\). If the residuals differ, choose \(r\) in their symmetric difference. That continuation distinguishes the records. Therefore every descriptor from which all such compatibility answers can be computed must distinguish records with different residuals. Conversely, the residual itself determines every answer. \(\square\)

This is a minimum requirement for preserving **all those compatibility tests**, not a minimum observation needed by every successful policy. One common safe continuation can make finer distinctions unnecessary.

It is also not a minimum sufficient storage format for native output. In the arithmetic example, several record pairs have the same gcd label and produce different integers. The full residues and actual proof references must still be available to the decoder.

### 2.2 Exact one-handoff theorem

Assume that the derived decoder in (2) is executable from the allowed observations and retained references. For a first result \(l\), define

\[
\operatorname{Safe}(l)=
\{q:
q\text{ is lawful at }l,\ 
\operatorname{Out}(l,q)\ne\varnothing,\ 
\forall r\in\operatorname{Out}(l,q)\ J(l,r)\}.
\tag{6}
\]

Let \(o(l)\) be the first-stage observation. A sure two-stage protocol using the first procedure exists exactly when

\[
\forall C\in \operatorname{im}(o^{-1}),\qquad
\bigcap_{l\in C}\operatorname{Safe}(l)\ne\varnothing.
\tag{7}
\]

Only reachable observation classes are quantified.

**Proof.** On one observation class, the policy must issue the same query. It must therefore belong to every set in the intersection. Conversely, select one query from each nonempty intersection. Every permitted second result satisfies \(J\), so executing \(D\) returns native evidence. \(\square\)

If the decoder itself requires a choice dependent on hidden data, replace (7) by the full uniform condition

\[
\forall z\text{ reachable}\ \exists q:
\quad
\left(\forall l\in C_z,\ \operatorname{Lawful}(l,q)\right)
\ \land\
\left(
\forall z'\text{ reachable after }C_z,q\
\exists d\
\forall(l,r)\in F_{z,q,z'},\ G(s,d(l,r))
\right).
\tag{8}
\]

Here \(C_z\) is the first observation class, and \(F_{z,q,z'}\) is the set of actual record pairs with those observations and a contract-permitted second result. Legality is required for every first history, including one on which an illegal query would have no second result. Lawful calls have nonempty outcome sets by hypothesis. The term \(d\) must be observation-executable. Thus (7) is not used to smuggle in a different invisible decoder for each hidden history.

For independent stateless calls, \(\operatorname{Out}(l,q)\) does not depend on \(l\). If contracts impose correlation, use their joint relation in (6), not the product of marginal outcome sets.

Pairwise intersections do not replace (7). The three sets
\(\{a,b\},\{b,c\},\{a,c\}\) intersect pairwise and have empty total intersection.

### 2.3 Choosing the procedures

For explicit finite menus, perform (6)–(8) for every possible first procedure, every lawful parameter and every candidate second procedure. Also check stopping after one call and every offered direct procedure. Choose the least-cost successful policy according to the declared objective.

For fully observed outcomes and additive call tariffs \(c\), the two-call value is

\[
\min_i\left[
c(i)+
\max_{l\in\operatorname{Out}(i)}
\min\left(
\{0:\operatorname{Finish}(l)\}
\cup
\{c(q):q\in\operatorname{Safe}(l)\}
\right)\right],
\tag{9}
\]

with the minimum of an empty set equal to \(+\infty\). Direct outputs are candidates for \(\operatorname{Finish}\).

The same calculation can include outcome-dependent encoding, retention and decoding costs, provided they are explicitly part of the cost of the transition or stopping action. It cannot infer exchange rates between different resource units.

This is complete for the stated class of at most two calls and admitted native constructors. A rejection is not automatically a rejection of three calls, stateful protocols, other native constructions or unavailable source access.

The number of explicit tests is polynomial in the displayed first outcomes, second queries, second outcomes and decoder checks. It is not a search through an arbitrary program syntax. The semantic cost of obtaining those tables must still be charged.

## 3. The route control, including original histories

Let \(p=(s=v_0,\ldots,v_k)\) be an actual returned prefix and \(q=(w_0,\ldots,w_j=t)\) an actual returned suffix. In a directed-walk task their concatenation is permitted exactly when:

\[
v_k=w_0,\qquad
\text{every edge of }p\text{ and }q\text{ is lawful in the same source version}.
\tag{10}
\]

The native output is the actual sequence
\((v_0,\ldots,v_k,w_1,\ldots,w_j)\).
If the task requires a simple path, additionally require

\[
\{v_0,\ldots,v_k\}\cap\{w_0,\ldots,w_j\}=\{v_k\}
\]

and simplicity of both sequences. A length budget adds
\(\operatorname{length}(p)+\operatorname{length}(q)\le B\).
Time compatibility, edge permissions and resource exclusions must likewise be tested when the native request includes them.

For the supplied control, assume directed walks and no additional restriction. The prefix procedure can reach \(x\) or \(y\) and accepts a named destination. A suffix always starting at \(y\) permits: call suffix, retain its actual history, request a prefix ending at its observed start, concatenate. Equation (10) proves every branch.

When the suffix may instead start at \(z\), its \(z\) result is not in the continuation residual of any available prefix. The same two existence answers and the same witnessed route through \(y\) do not change this fact.

Endpoint mismatch by itself refutes only this concatenation protocol. A returned suffix might visit \(y\) later, or other permitted source operations might recover a route.

For an actual access impossibility, impose the following explicit witness-access model. The source has edges \(s\to x,s\to y,y\to t,z\to t\). Prefix calls return the first or second edge with its native edge certificate; suffix calls may return only \(z\to t\) with its certificate. A native route must be justified by actual retrieved edge certificates. The reader may copy, slice and concatenate returned histories but has no additional source read or certificate constructor. The adversary can always withhold the certificate for \(y\to t\), so no collection of returned histories yields an \(s\)-to-\(t\) route. This proves all-length access impossibility in that model. The witnessed route through \(y\) exists in the source; if its complete certified history has already been supplied to the reader, the task is already solved.

Repairs require actual capability: a guaranteed suffix query restricted to \(y\), a returned complete family of suffix histories that includes a compatible history, or source access sufficient to construct one. Keeping prefixes to both \(x\) and \(y\) does not repair a suffix contract that can return only \(z\) forever. Retaining labels without the corresponding histories does not produce a route.

In the substantive examples below, the counterpart of (10) and the selector parameter are calculated from native equations.

## 4. Arithmetic application: separately certified periodic constraints

### 4.1 Independent input contracts

Let \(m,n>0\). A native source has attested records with residue values modulo \(m\); a second source has attested records with residue values modulo \(n\). Write \(A(a)\) and \(B(b)\) for their native witness types at the specified residues. Their procedures return records

\[
(a,\alpha),\quad \alpha:A(a),
\qquad
(b,\beta),\quad \beta:B(b).
\]

The native task is to return

\[
(z,\alpha,\beta):
\quad 0\le z<B_0,\quad
\alpha:A(z\bmod m),\quad
\beta:B(z\bmod n).
\tag{11}
\]

Here \(B_0\) is a bound, not the source predicate \(B\).

The finite support metadata gives the image of each source's residue projection: it describes which residues a returned native record may certify. It does not provide the actual attested records or their proof payloads. A caller may retain or copy a returned proof reference but cannot invent one from the support metadata. This is an evidence-access model; if plain numerical membership in the displayed support were itself the entire native evidence, direct arithmetic would already suffice. Direct access to the actual source records, when offered, is charged separately.

A permitted congruence query to a procedure has a declared divisor \(d\) of that procedure's modulus and a parameter \(c\). It returns any supported residue satisfying \(a\bmod d=c\). Calls with no supported residue are unlawful. Unless a refusal variant is explicitly specified, a lawful query is guaranteed to return one such certified record.

The inputs provide each procedure's modulus, support, selector language and tariffs. They provide no gcd, no cross-procedure key, no order and no decoder.

### 4.2 The derived dependency and native construction

Write

\[
g=\gcd(m,n),\qquad m=gm',\qquad n=gn',\qquad L=mn/g.
\]

Substituting the procedure results into (11) gives

\[
z=a+mk=b+n\ell.
\]

Therefore \(g\mid b-a\) is necessary. Conversely, choose \(u\) from extended Euclid such that \(um'\equiv1\pmod{n'}\). If \(n'=1\), the residue modulo \(n'\) below is simply zero. Define

\[
k_0=\left[u\frac{b-a}{g}\right]_{n'},
\qquad
z_0=a+mk_0.
\tag{12}
\]

For canonical \(0\le a<m\), this gives \(0\le z_0<L\), and direct substitution proves both congruences. All their solutions are \(z_0+tL\), \(t\in\mathbb Z\). Hence for \(0<B_0\le L\),

\[
J_{B_0}(a,b)
\iff
g\mid b-a\ \land\ z_0<B_0.
\tag{13}
\]

For any other finite interval \([\ell,u)\), choose
\(t=\lceil(\ell-z_0)/L\rceil\) and check \(z_0+tL<u\).
No search through the interval is needed.

The derived decoder returns \((z_0,\alpha,\beta)\), or the interval-adjusted integer with the same proof references. The native predicate memberships follow from the checked residue equalities. It does not replace the proof references by gcd labels.

When \(B_0=L\) and continuations range over **all** canonical residues modulo \(n\), the residual depends exactly on \(a\bmod g\): two residues have identical compatible \(b\)'s iff their gcd residues agree. Distinct gcd residues have a distinguishing \(b\) in one class. This proves the gcd quotient is the coarsest descriptor for those universal compatibility tests. Restricting the continuation support can merge residuals; for example, two different classes may both have no supported continuation.

When \(B_0<L\), the additional bound can split one gcd class. Recomputing only the old shared key is then insufficient.

### 4.3 Concrete input and all compatible native witnesses

Use

\[
m=12,\quad n=18,\quad
\operatorname{supp}A=\{1,5,7\},\quad
\operatorname{supp}B=\{7,13\}.
\]

These are specified source supports, not proposed pairings.
Elimination derives \(g=6,L=36,u=2\), and therefore

\[
z_0=a+12\left[2\frac{b-a}{6}\right]_3.
\tag{14}
\]

| Actual \(a\) | Actual \(b=7\) | Actual \(b=13\) |
|---:|---:|---:|
| 1 | \(z=25\) | \(z=13\) |
| 5 | incompatible | incompatible |
| 7 | \(z=7\) | \(z=31\) |

With \(B_0=36\), calling \(A\) and \(B\) independently can return \(a=5,b=7\). Both certificates are individually correct; no native witness can use that pair.

The solver derives a safe protocol: call \(B\); retain \((b,\beta)\); compute \(b\bmod6\); call \(A\) with divisor \(6\) and that residue; retain the actual \((a,\alpha)\); apply (14). In this fixture the computed residue is always \(1\), but its meaning came from elimination, not from equating raw output labels.

Every allowed result of that \(A\) query is \(1\) or \(7\), and all four branches in the table are valid.

## 5. Changes that defeat and repair the arithmetic composition

### 5.1 A native bound changes the connecting obligation

Change only the native requirement to \(z<20\). Individual procedure contracts remain correct. The formerly sufficient divisor-\(6\) filter now permits invalid branches \(25\) and \(31\).

The derived residual table becomes:

| First result | Certified \(A\) records that permit a native answer | Derived callable selector |
|---|---|---|
| \(b=7\) | \(a=7\) only | \(a\bmod12=7\) |
| \(b=13\) | \(a=1\) only | \(a\bmod12=1\) |

The repaired trace is:

~~~mermaid
flowchart TD
  B["Call B and retain its proof"]
  B -->|b = 7| A7["Ask A for residue 7 modulo 12"]
  B -->|b = 13| A1["Ask A for residue 1 modulo 12"]
  A7 --> Z7["Return z = 7 with both actual proofs"]
  A1 --> Z13["Return z = 13 with both actual proofs"]
~~~

The decoder still follows (12). The selector has changed because the native residual changed. A join planner given only the old gcd key would accept two forbidden branches.

If the exact selector is unavailable, this protocol is rejected. That fact alone does not prove all access insufficient: a procedure returning every certified \(A\) alternative can permit the decoder to select \(a=7\) or \(a=1\) after observing \(b\).

### 5.2 A new lawful output destroys control

Restore \(z<36\) and expand \(\operatorname{supp}B\) to \(\{2,7,13\}\). There are still valid native witnesses, including \(z=7\). Nevertheless, the old first call may return \(b=2\). No supported \(A\) residue has gcd class \(2\).

Without a \(B\) filter, complete \(B\) enumeration or direct source access, the following adversarial invariant proves impossibility for **all** permitted retry protocols:

\[
\text{every retrieved \(B\)-proof certifies residue }2.
\tag{15}
\]

Every \(B\) call can preserve (15); \(A\) calls do not change it; no native output can use these records. Observing \(b=2\) more precisely cannot fix the missing control.

Two concrete repairs are available when their contracts are added:

- Permit \(B\)'s divisor-\(6\) selector. The supports induce class sets \(\{1,5\}\) and \(\{1,2\}\); their intersection is \(\{1\}\). Thus the solver can request \(b\bmod6=1\), then issue the safe \(A\) query.
- Return a complete certified \(B\) family. It must actually provide a record for \(7\) or \(13\); merely reporting that such a record exists is insufficient.

A source operation that constructs a native witness directly is another candidate, with its own tariff.

### 5.3 Refusal and retention

If a selected query may refuse even on a nonempty restriction, refusal is included in its outcomes. Without an available continuation it is unsafe. A direct fallback can restore success in a larger call budget, but all its branches and extra cost must be checked.

“Retain all alternatives” means receiving and preserving a complete set of certified records. Repeating a one-result procedure does not implement that contract. Nor can independently retained marginal labels replace their certified pairings.

The implementation includes a complete-\(A\) variant under \(z<20\). It receives proofs for residues \(1,5,7\), calls \(B\), and then chooses the actual compatible proof by the derived bounded residual. Peak retention and serialization are charged for the whole returned family.

### 5.4 Losing the residues loses the decoder

All four compatible pairs in the first table have gcd label \(1\), but require outputs \(25,7,13,31\). If only those labels remain and the original residues and proofs cannot be reread or returned by reference, no single native output works for all four histories.

The gcd label is enough to choose the unbounded filter. It is not enough to return the native integer or its actual proofs. Restoring the complete retained records repairs this information defect.

### 5.5 Harmless re-description

Let \(A\) publish \(u=[5a+1]_{12}\), with its own stated meaning
\(a=[5(u-1)]_{12}\). Let \(B\) publish \(v=[5b+4]_{18}\), with its own stated meaning \(b=[11(v-4)]_{18}\).

The raw supports are now \(A:\{6,2,0\}\), \(B:\{3,15\}\).
Substituting the two contracts derives

\[
[5(u-1)]_6=[11(v-4)]_6.
\]

No raw names are equated. Under \(z<20\), the branches are
\(v=3\mapsto u=0\mapsto z=7\) and
\(v=15\mapsto u=6\mapsto z=13\).

When selectors and costs transport through these bijections, feasible protocols and call tariffs correspond in both directions. Encoding or decoding the new labels is still work and is recorded separately.

### 5.6 Independently specified moduli and selector granularity

An additional input supplies \(m=10,n=15,B_0=20\), with \(A\)-support \(\{1,4,6\}\), \(B\)-support \(\{1,11\}\), and source-local selector divisors \(1,5,10\) for \(A\). It supplies no expected gcd, shared key, selected query or decoder.

The same calculation derives \(g=5\). After \(b=1\), the divisor-\(5\) query with residue \(1\) safely returns either \(a=1\) or \(a=6\), producing \(z=1\) or \(z=16\). After \(b=11\), that coarse query is unsafe because \(a=6\) would produce \(z=26\). The safe exact query returns \(a=1\), producing \(z=11\).

The resulting policy uses different selector granularities on its two branches. A separate coprime input with \(m=15,n=28,B_0=420\) derives common modulus \(1\), so both unfiltered calls suffice. These inputs exercise the same elimination and universal safe-query calculation with new moduli and supports.

## 6. Cost decisions in the arithmetic family

These are declared service tariffs, not measured CPU times:

| Lawful service call | Tariff |
|---|---:|
| Unfiltered \(A\) | 2 |
| \(A\), divisor \(6\) selector | 3 |
| \(A\), exact residue modulo \(12\) | 5 |
| Unfiltered \(B\) | 2 |
| \(B\), divisor \(6\) selector, when offered | 4 |
| Complete certified \(A\) family, when offered | 4 |
| Direct native witness, when offered | 10 |

All exact selectors must be supported by a nonempty contracted set. The solver derives which of the offered parameters to use. An arbitrary subset restriction is not silently added to the API.

The optimizer compares first calls, second calls, their outcome branches and direct solution:

| Brief | Least worst-case call tariff, in the two-call class | Result |
|---|---:|---|
| Original supports, \(z<36\) | 5 | Unfiltered \(B\), then divisor-\(6\) query to \(A\) |
| Same supports, \(z<20\) | 7 | Unfiltered \(B\), then the derived exact \(A\) query |
| \(z<20\), complete-\(A\) access added | 6 | Retain the complete \(A\) family and obtain \(B\); select the valid pair |
| \(B\) expanded by residue \(2\), safe \(B\) filter added | 7 | Restrict \(B\) to the derived class, then obtain compatible \(A\) |
| Expanded \(B\), no filter/enumeration/direct access | \(+\infty\) | No two-call policy; invariant (15) proves the stronger all-length impossibility |
| Expanded \(B\), only direct access repairs it | 10 | Direct solution |
| Original brief, direct tariff lowered to 2 | 2 | Direct solution |

This table does not assign zero real cost to discovery or proof handling. It reports one coordinate of the resource ledger. In particular, the tariff-\(6\) complete-family policy retains more records than the tariff-\(7\) exact-query policy. A sufficiently high retention price reverses their total-cost ordering.

For an execution branch \(\gamma\), use the ledger

\[
\mathcal C(\gamma)=
\bigl(
D_{\rm discover},
C_{\rm calls}(\gamma),
E_{\rm encode}(\gamma),
R_{\rm cumulative}(\gamma),
R_{\rm peak}(\gamma),
K_{\rm decode}(\gamma)
\bigr).
\tag{16}
\]

Every rerun is another call and another returned-record event. Complete-set returns are charged for every returned record. Selector parameters must be encoded. Peak retention counts simultaneously retained records or field words; cumulative retention counts the declared storage-time tariff when one is supplied. Decoding includes reconstructing the native integer and verifying its congruences and bound.

The linear program reports concrete counters and the tariff coordinate; it does not choose exchange rates for the other resources. The CRT program additionally declares a scalar accounting schedule: one source tariff unit costs \(1000\) units, and each of its listed scalar encoding, retention-write, native test and arithmetic instructions costs one unit. It minimizes that runtime total over policies using its fixed constructor, retained-record indexing and validation implementation. Discovery is counted separately and added to one-use totals. Physical bytes and peak live storage are reported separately from this scalar price schedule.

For the original CRT input, the generated runtime costs \(5039\) units and discovery costs \(357\), for a one-use total of \(5396\). A direct protocol with its method already chosen costs \(10027\) under the same checking/encoding conventions, with no discovery fee added. For the bounded complete-\(A\) variant the corresponding figures are \(6055+377=6432\); the exact-selector variant costs \(7039+338=7377\). These are exact comparisons in the declared abstract accounting, not processor timings or optimality over arbitrary native programs. They do not establish optimality under other storage prices, other decoder implementations or different discovery algorithms.

For \(N\) repeated executions with reusable discovery,

\[
\text{total}=
D_{\rm discover}+
\sum_{j=1}^{N}
(C_{\rm calls}+E_{\rm encode}+R+K_{\rm decode})_j.
\tag{17}
\]

If a composition has per-execution cost \(e_C\), direct solution has \(e_D\), and their discovery costs are \(D_C,D_D\), the composition is cheaper exactly when
\(D_C-D_D<N(e_D-e_C)\).
If \(e_D\le e_C\) and \(D_D\le D_C\), it never wins this comparison. The same preprocessing allowance must be available to the direct baseline.

## 7. A stronger uniform class: exact linear native evidence

The arithmetic example constructs a new existential witness from two obtained proofs. The next class concerns an actual earlier selection and allows any number of adaptive calls.

### 7.1 Native task and independent services

Let \(F\) be an effective field, and let an actual selected vector \(x_\tau\in F^d\) satisfy a public, consistent affine law

\[
Hx_\tau=h.
\]

The admissible source set is exactly this nonempty affine solution set. Retention permits keeping the independent measured equations and their values.

The native request is the exact value \(Tx_\tau\), in the original coordinate order. A call selects a lawful procedure/parameter \(a\). Its contract permits any matrix in a nonempty finite set \(\mathcal M_a\) and returns

\[
(M,y,\tau),\qquad M\in\mathcal M_a,\quad y=Mx_\tau.
\tag{18}
\]

The matrix label and values are observable and retainable. Each stated matrix is permitted for every feasible \(x_\tau\); the matrix choice itself conveys no additional hidden predicate. Legal menus and strictly positive call tariffs depend neither on unknown values nor on previous calls. Each call is read-only and stateless.

The source token argument is independently meaningful in each service contract. Applying a service to another selection \(\tau'\) gives equations about \(x_{\tau'}\), not \(x_\tau\). To satisfy the native request, the designer must bind the calls to \(\tau\), or prove some stated source relation that licenses a substitute. Equal output types do not establish this identity. For finitely many possible selections, concatenate their coordinate vectors and place each service's rows in its own declared coordinate block. The same kernel test then rejects measurements about an unrelated selection or derives what linking source law would be needed.

There are finitely many actions and finitely many possible matrices, but \(F\) and the possible measurement values need not be finite.

### 7.2 Derive exactly what measurements must establish

Suppose retained calls give \(Ax_\tau=b\). All source vectors still consistent with the record satisfy

\[
Kx=k,\qquad
K=\begin{bmatrix}H\\A\end{bmatrix},\quad
k=\begin{bmatrix}h\\b\end{bmatrix}.
\tag{19}
\]

The native target is determined by this evidence exactly when

\[
\ker K\subseteq\ker T
\iff
\operatorname{row}(T)\subseteq\operatorname{row}(K).
\tag{20}
\]

**Proof.** If two feasible vectors differ by \(v\), then \(Kv=0\). They have equal targets exactly when \(Tv=0\). Thus the first condition is necessary and sufficient. Row reduction gives the equivalent row-space condition and, when it holds, a matrix \(D\) with \(T=DK\). Then

\[
Tx_\tau=Dk.
\tag{21}
\]

If (20) fails, row reduction yields \(v\) such that \(Kv=0\) and \(Tv\ne0\). Any feasible \(x\) and \(x+v\) give identical retained measurements and different required targets. No nonlinear processing of those same observations can distinguish them. \(\square\)

Equations (20) and (21) derive both the missing information and the native decoder. The input has no list of compatible procedures and no proposed coefficient matrix \(D\).

This is the same decision step as before: substitute each procedure's meaning into the native request, compute its residual obligation, and require that every contractual next outcome permit a guaranteed continuation. Gaussian elimination replaces congruence elimination.

### 7.3 Derive the procedure policy

Let
\[
U=\operatorname{row}(H,A).
\]

A returned matrix changes it to
\[
U'=U+\operatorname{row}(M).
\]

Let \(L\) be the number of distinct matrix row spaces in all contracts. Every reachable \(U\) is the sum of \(\operatorname{row}(H)\) and a subset of those \(L\) spaces. There are at most \(2^L\) such states, even over an infinite field.

Set \(V(U)=0\) when \(\operatorname{row}(T)\subseteq U\). Otherwise,

\[
V(U)=
\min_{\substack{a\\
\dim(U+\operatorname{row}M)>\dim U\ \forall M\in\mathcal M_a}}
\left[
c(a)+\max_{M\in\mathcal M_a}
V(U+\operatorname{row}M)
\right].
\tag{22}
\]

An empty minimum is \(+\infty\). Evaluate (22) from larger ranks to smaller ranks. Record the chosen action and every successor. Stop by calculating (21) from the actual retained values.

### 7.4 Completeness and call-cost optimality

**Theorem.** Under the contracts in §7.1, (22) is the exact minimum worst-case sum of call tariffs among all observation-based, surely terminating protocols, including arbitrary computations and value-dependent choices between calls. It either produces a protocol with at most \(d-\operatorname{rank}H\) calls per execution or certifies that none exists.

**Proof.**

First, every policy constructed by (22) strictly increases rank after every call. It therefore terminates within the stated bound. All outcome branches satisfy the recurrence. At each leaf, (20) gives the executable native decoder (21). This proves soundness and its tariff bound.

For necessity, take any surely correct protocol and fix one feasible \(x_0\). Permit every matrix choice from each contract, answering with \((M,Mx_0)\). This produces a tree branching only on finitely many matrix labels.

Every terminal transcript must satisfy (20). Otherwise \(x_0+v\), for a kernel counterexample \(v\), gives the identical transcript and a different required native answer. The protocol would be incorrect on one of these actual selections. Freeze the action choices obtained with \(x_0\) as a tree over matrix labels. Every branch remains lawful for every feasible source, and its terminal row-space condition is source-independent. Replace each terminal computation by the newly derived decoder (21). This gives a valid matrix-label policy for every source, even if the original policy branched on numerical values.

Every branch of the fixed-\(x_0\) tree terminates. A finitely branching tree with unbounded depth has an infinite branch: repeatedly choose a child with descendants at unbounded depth. Hence the tree has finite depth.

If a node chooses a call with a permitted matrix whose row space is already included in \(U\), that outcome adds no information. Its returned values can be calculated from (19). Follow that particular child's continuation without paying for the call; the original service has no state effect, and the same subsequent queries remain lawful. This transformation cannot increase worst-case call cost. Repeating it removes every call with a permitted no-progress outcome.

The remaining tree strictly increases rank on every edge. It is among the choices considered by (22), so its cost is at least \(V(\operatorname{row}H)\). The original protocol's worst-case cost is no smaller. Values, nonlinear local calculations and unbounded retries therefore cannot improve the optimum. \(\square\)

The theorem optimizes **call tariffs**. Eliminating a redundant call can require local arithmetic to reproduce its result. If arithmetic costs, cached expressions, opaque certificates, state changes or value-dependent query availability matter, enrich the state or use the general finite model in §10. Row space alone is not claimed to preserve those costs.

## 8. A substantive linear decision and its failures

### 8.1 Reconstruct a selected conserved triple

Work over \(F_5\). The actual triple is \(x=(a,b,c)\); initially its native law is

\[
c=a+b.
\tag{23}
\]

The task is to recover the whole triple. The independent services are:

| Service | Native result | Call tariff |
|---|---|---:|
| C | \(c\) | 1 |
| SUM | \(a+b\) | 2 |
| BRANCH | Either \(a\) or \(b\), with the chosen coordinate identified | 3 |
| Named BRANCH query | A requested coordinate, if offered | 4 |
| DIRECT | The actual triple | 12 |

Initially BRANCH offers \(a,b\). All scalar procedures have the same broad input/output type; their distinct native meanings matter.

Row reduction detects that C and SUM are redundant under (23). It chooses C and BRANCH at worst-case tariff \(4\). If BRANCH returns \(a\), derive \(b=c-a\); if it returns \(b\), derive \(a=c-b\). The coefficients and both branches follow from (20).

For the actual source \(x=(2,4,1)\), a trace is

\[
\text{C returns }1;\quad
\text{BRANCH returns coordinate }b\text{ with value }4;\quad
a=1-4=2\pmod5.
\]

The native output is \((2,4,1)\).

### 8.2 Change the source law, keeping all services correct

Replace (23) by
\[
c=a.
\tag{24}
\]

C plus BRANCH is no longer a guaranteed reconstruction: a lawful BRANCH answer about \(a\) merely repeats C. The source law, not an inaccurate meter, caused the failure.

The same solver now selects C and SUM at tariff \(3\). It derives
\[
a=c,\qquad b=\operatorname{SUM}-c.
\]

For the actual triple \((2,4,2)\), C returns \(2\), SUM returns \(1\), and the derived output is \((2,4,2)\).

Thus the method choice changes without changing broad types or tariffs.

### 8.3 Change the allowed output set

Restore (23) but permit BRANCH to return \(c\) as well. C plus unfiltered BRANCH now has a no-progress branch.

With the named query available, the solver obtains C and a named \(a\) or \(b\) measurement, at tariff \(5\). If named access is absent but DIRECT remains available, the optimum is DIRECT at \(12\).

If neither is available, every C or SUM reading is determined by \(c\), and the adversary can choose \(c\) on every BRANCH call. The knowledge invariant is \(\operatorname{row}(H,e_c)\); it does not determine \(a,b\). This is an all-length impossibility certificate. Merely retaining repeated copies of these readings cannot increase the rank.

The union of all advertised possible measurement rows still spans the required space. That existential coverage does not supply a strategy that forces the needed rows.

Changing the native question to recover only \(c\) makes C alone sufficient. Lowering DIRECT's tariff to \(2\) makes it preferable to the original two-meter policy. These decisions are computed from the same native criterion and cost objective.

### 8.4 Change permitted observation

If BRANCH returns only a value and hides whether it measured \(a\) or \(b\), the original two-call reconstruction is invalid. Under (23), the source triples
\[
(2,4,1),\qquad(4,2,1)
\]
have identical C and SUM readings. The adversary can return value \(2\) on every unlabelled BRANCH call in both cases, by choosing different legal coordinates.

With only these calls, no sure protocol can recover the ordered triple. A retained coordinate label distinguishes the two interpretations; a supported named-coordinate query also repairs the defect. This obstruction concerns information, whereas §8.3 concerns control over which equation is obtained.

### 8.5 Coordinate re-description

Let \(w=Px\) for any invertible matrix \(P\). Transform each native statement:

\[
H'=HP^{-1},\quad T'=TP^{-1},\quad M'=MP^{-1}.
\]

Then \(M'w=Mx\), and inclusion (20) is equivalent in both descriptions because right multiplication by \(P^{-1}\) is a vector-space isomorphism. Every action/outcome policy transports in both directions with the same call tariff. The decoder recovers the same native target, not an accidentally reordered vector.

The executable uses
\[
P=
\begin{pmatrix}
1&1&0\\0&1&0\\0&0&1
\end{pmatrix}
\]
as a concrete control. It independently compiles the transformed contracts.

## 9. Fresh application: polynomial coefficients from restricted measurements

Consider an actual selected polynomial
\[
p(t)=u+vt+wt^2
\]
over \(F_7\). The native task is its ordered coefficient triple \((u,v,w)\). Independently specified services offer:

- VALUE0: return \(p(0)\), tariff \(1\);
- DERIV0: return \(p'(0)\), tariff \(1\);
- SAMPLE: return either \((1,p(1))\) or \((2,p(2))\), tariff \(1\);
- DIRECT: return the actual coefficient triple, tariff \(8\).

The input does not propose an interpolation formula, selected combination or handoff coordinate. The polynomial frontend receives the degree, field and independent service descriptions as evaluation or formal differentiation at specified points; its native inputs supply no matrices. Substituting the native polynomial law derives the rows
\((1,0,0)\), \((0,1,0)\) and \((1,t,t^2)\).

For arbitrary declared degree \(d\), its general rule for the \(j\)-th coefficient of the \(k\)-th derivative evaluation at \(t\) is zero when \(j<k\), and
\[
j(j-1)\cdots(j-k+1)t^{j-k}
\]
otherwise. Induction on \(k\) proves this rule, including reduction in the field's characteristic. It involves no unknown polynomial coefficients and no selected service combination. The native identity is equality of formal coefficient tuples, not equality of polynomial functions on a finite field; those notions can differ when the degree is large.

The same inclusion test (20) shows that every SAMPLE outcome completes the first two readings, since \(t^2\ne0\) for \(t=1,2\). The derived decoder is

\[
u=p(0),\qquad v=p'(0),\qquad
w=\frac{p(t)-u-tv}{t^2}.
\tag{25}
\]

The solver chooses the three tariff-\(1\) services at worst-case call tariff \(3\). For \((u,v,w)=(3,2,5)\), the outcome \(t=2,p(2)=6\) gives
\[
w=(6-3-2\cdot2)/4=5\pmod7.
\]

If SAMPLE may also select \(t=0\), its new output is individually correct but does not complete the evidence. A supported named sample at \(t=1\), tariff \(2\), repairs the protocol at total tariff \(4\).

This is a new native subject, not a renaming of the route or residue table. The procedure combination, the nonzero-point obligation and the coefficient decoder are all derived by the same measurement entailment calculation.

The necessity of carrying the selected evaluation coordinate is also concrete. If SAMPLE hides \(t\), the actual polynomials with coefficient triples \((3,2,5)\) and \((3,2,6)\) have the same VALUE0 and DERIV0 readings. The first can return \(p(1)=3\) forever; the second can return \(p(2)=3\) forever. Without DIRECT or named access, every visible transcript can be identical while the required final coefficient differs. Returning the bit distinguishing \(t=1\) from \(t=2\), or offering a total named query at \(t=1\), repairs this defect. Equation (25) explains why that coordinate is required.

## 10. General finite extension and precise negative conclusions

### 10.1 Compile a finite model only when its semantics are justified

For broader finite tasks, one can construct an exact finite operational model from:

- a finite set of source possibilities;
- finite lawful call and observation alphabets;
- explicit finite retained-record states, including all relevant identities;
- exact contract transitions, costs and refusal outcomes;
- a finite admitted native constructor language with a complete stopping test such as (1).

It is not enough to assert a memory bound if stored values or identities still range over an unbounded set. Nor may the compiler merge states solely because their current answers agree: future call legality, observations, identity, costs and witness extraction must also be preserved.

For a knowledge state \(B\), a lawful action \(a\), and an observation \(o\), let
\(\operatorname{Succ}(B,a,o)\) be the nonempty set of concrete successors consistent with the contracts and observation. Derive it from the grounded contracts rather than supplying a guessed planning transition.

Initialize \(W_0\) with the states satisfying (1). Define

\[
W_{k+1}=W_k\cup
\left\{B:
\exists a\text{ lawful at every history in }B\
\forall o\text{ possible},\
\operatorname{Succ}(B,a,o)\in W_k
\right\}.
\tag{26}
\]

Finite stabilization gives the sure-winning region. A selected action always decreases the iteration rank. Native stopping terms provide the decoder; the action choices provide the protocol.

**Completeness.** Unfold any surely terminating policy into its finitely branching observation tree. If it had arbitrarily large finite depth, choosing a child with unbounded remaining depth at every step would produce an infinite branch. Therefore it has finite depth. Backward induction places its initial knowledge state in some \(W_k\). Conversely, iteration ranks construct a terminating policy. This proves exactness for the specified finite operational model.

Outside the fixed point, each lawful action admits some successor outside it. Giving one such successor per action, together with failure of the uniform stopping test, is a finite adversarial certificate. It is stronger than exhibiting one bad call order.

This is standard sure-reachability planning once the model has been compiled. Observation-based game algorithms are established [R4]. This report's constructive arithmetic and linear derivations explain where the task-specific states, required distinctions and native outputs come from; equation (26) alone does not discover them.

### 10.2 What failures mean

| Certificate | What it establishes | What can restore success |
|---|---|---|
| One incompatible returned pair | That pair or that protocol fails | Another order, selector, retained alternative or native construction |
| No winning two-call policy | No policy in the stated two-call class | More calls, new lawful inputs, different native constructors, or another direct operation |
| Closed losing region for the exact finite model | No sure policy for the permitted model, regardless of retries | An action that exits the region on every permitted outcome, or enough observation to change the knowledge-state obstruction |
| Two source histories with incompatible required outputs whose indistinguishability an adversary can preserve under every permitted future query | No sure policy can solve both with the existing observations | A realizable separating observation, retained information or a target change |
| Linear kernel counterexample | These measurements cannot determine the native target, even by nonlinear decoding | A measurement that eliminates the counterexample direction, followed by the derived decoder |
| CRT invariant (15) | Existing access never supplies usable native \(B\)-evidence | A guaranteed compatible filter, complete certified alternatives or direct source access |

The last four conclusions require their stated access assumptions. Source code, raw source tables or additional inspection rights are capabilities, not free consequences of knowing a procedure's type.

### 10.3 Independent selections cannot be identified by type

Suppose two contracts establish only
\[
\exists x_1\;P(x_1)\land y_1=f(x_1),
\qquad
\exists x_2\;P(x_2)\land y_2=g(x_2).
\]

They do not establish a common \(x\). For \(P=\{0,1\}\), \(f=g=\operatorname{id}\), and outputs \(0,1\), each contract is satisfied and no common source value exists.

A native request about one actual selection therefore induces an additional obligation: bind both calls to that selection or supply a verified relation permitting the substitution. In contrast, the CRT task permits a new \(z\), so elimination derives when independently obtained evidence can be the two projections of one valid \(z\). These are different native uses; neither is inferred from superficially matching labels.

### 10.4 Why no unrestricted completeness claim is possible

Without an effective structural restriction, even existence of a native witness is undecidable. Given a program \(M\) and input \(s\), let a proposed witness be a natural number \(n\), accepted when simulating \(M(s)\) for \(n\) steps shows termination. This is a decidable native validation relation. Permit a total procedure that returns any requested numeral \(n\).

A successful finite native protocol exists exactly when \(M(s)\) halts. A general algorithm deciding existence for all such briefs would decide halting. To see the contradiction directly, use that purported decision to define a program that, on its own code, loops exactly when the decision says it halts, and halts otherwise.

This does not prevent a positive answer for the classes proved above. It prevents treating arbitrary native validation code as if it automatically supplied terminating constructive elimination.

## 11. Baselines on the same briefs

### Direct native solution

In the CRT task, direct access must return the native integer **and** both actual source proofs. Solving the two congruences from support metadata alone does not satisfy the evidence requirement. If those proofs are already provided in the native input, the direct arithmetic method can be preferable and the access obstruction disappears.

In the linear task, direct access returns the actual selected target. In the fixture where DIRECT costs \(2\), the solver chooses it. A direct implementation may stream an already complete record without the compiler's particular retention or decoder scheme. It receives that advantage in any total-cost comparison.

The native arithmetic and Gaussian elimination routines are also available to direct competitors. There is no claim that merely phrasing a task as composition makes its mathematics faster.

### Invoke every method in parallel

On the original CRT brief, the unfiltered \(A,B\) calls have total tariff \(4\) but may return \(a=5\), so they do not meet the universal success quantifier. Invoking their defaults and DIRECT pays tariff \(14\) and succeeds because DIRECT succeeds. Invoking all lawful selector instances as well pays still more.

On the original linear brief, invoking C, SUM, BRANCH and DIRECT pays \(1+2+3+12=18\), while the synthesized policy pays \(4\). Invoking just C, SUM and BRANCH pays \(6\) and succeeds under (23); after BRANCH is expanded to include \(c\), those same calls no longer guarantee the triple.

All calls are charged on invocation, including unused results. These are work/fee comparisons. No latency claim follows because the briefs do not assign duration distributions or a parallel execution model.

### Choose by type or cost signature

C and SUM both return field elements but are equivalent under (23) and independent under (24). The signatures and tariffs did not change; the correct composition did. A type/cost rule that does not inspect the native laws cannot distinguish these briefs.

Refinement types that express the full equations can encode the same semantic reasoning. They are an implementation technique for the result, not a defeated baseline.

### Bounded program or adapter search

A complete bounded synthesis procedure can find these policies when its instruction language permits the necessary arithmetic, queries, retention and native constructors. It must cover all outcome branches and charge its own discovery. Such completeness was already part of Q119's declared bounded scope [P2].

Here, no search over candidate CRT formulas is necessary: elimination gives (12). No search over linear adapter programs is necessary to establish information sufficiency: (20) gives the test and (21) gives coefficients. The action solver searches semantic states or finite queries rather than arbitrary program syntax.

This is not a universal speed separation from symbolic program synthesis. A program synthesizer with the same arithmetic reasoning can implement the same construction.

### Join planning with a supplied key

A supplied gcd key handles the unbounded CRT compatibility test, but not the changed bound. The native law derives both the key and its limitation. A supplied equality key is also insufficient for the linear examples: reconstruction uses equations and coefficients.

However, query planning is broader than choosing join order after keys are supplied. Proof-driven planning derives access plans from integrity constraints, access restrictions and costs; answerability under bounded-result interfaces also has a substantial formal theory [R1, R2]. Those are relevant positive baselines. If given this report's native evidence semantics and access rules, they can express parts of the same task.

### Contingent planning with a supplied state/action model

Once a correct finite state/action model and executable native stopping actions are supplied, standard planning can choose the same actions. The Roman model explicitly starts with service and target transition systems [R5].

The work that would otherwise be hidden is the compilation from the native request: the modulus \(g\), the bound-sensitive residual, the actual record identity, the row-space stopping condition, and the native decoder. If another system supplies these correctly, it has already performed that part of the design work.

## 12. How this answers the linked project context

Q112 supplies preservation laws and a finite catalogue optimizer, but leaves new translations to be established [P1]. Q119 supplies bounded interpretation/program search and specialized structural constructions [P2]. Q141 derives requirements after native relations and selection identities have been specified [P3]. The library guide explicitly asks the caller to compare native meanings and provide the actual conversion [P4].

The present construction removes those choices from the inputs in two declared native classes:

| Previously supplied choice | Derived here |
|---|---|
| Which procedures to use | Safe-query or row-space minimax optimization |
| Which outcomes can support one native answer | Exact congruence residual (13), or kernel condition (20) |
| What selection correspondence is justified | A common reconstructed integer satisfying both native projections, or equations about the same requested source token |
| What must pass between stages | The required selector class or exact bound-sensitive residue; retained proof references; labelled linear equations and their values |
| How to return native evidence | Extended-Euclid constructor (12) or coefficient identity (21) |
| Whether a changed law invalidates the design | Recompute the native residual or kernel condition |
| What a negative result excludes | Explicit call-class rejection, indistinguishability pair or closed adversarial invariant |

No general inference of a library's intended semantics from ungrounded code, prose names or broad types is claimed.

## 13. Reproduction, independent checks and acceptance coverage

The companion bundle is complete Python code using only the standard library. Run:

~~~bash
python3 Q175/run_all.py
~~~

Public contract inputs are separate from backend example vectors. Native polynomial inputs specify evaluation and differentiation services without matrix rows. Policy synthesis precedes the exhaustive native checks. No expected winning policy, decoder or optimum is supplied to the synthesizers.

The generated JSON files provide:

- the derived compatibility relation or measurement-state graph;
- every action and adversarial outcome of each chosen protocol;
- explicit CRT witnesses or linear decoder coefficients;
- immutable record references and source-selection identities;
- discovery, encoding, retention, call and decoding counters;
- closed losing regions or traps where an all-length obstruction is established.

The independent checker imports none of the producers. For CRT it enumerates the native integers rather than using the CRT formula. For linear contracts it enumerates native vectors and optimizes over their information sets, without Gaussian elimination, rank calculations or row-space dynamic programming. It separately checks concrete displayed traces and their record references.

### 13.1 Recorded verification

| Check | Result |
|---|---:|
| Modular contract cases | 13 |
| Independently checked modular relation entries | 85 |
| Complete modular policy outcome traces | 37 |
| All-length modular adversarial traps checked against every legal query | 2 |
| Linear contract cases | 12 |
| Feasible native vectors across those cases | 1,254 |
| Complete linear policy executions checked | 1,622 |
| Abstract-state values compared with independent native-world optimization | 81 |
| Native polynomial briefs checked, including the separate holdout | 3 |
| Independent native polynomial operation comparisons | 9,177 |
| Native polynomial policy runs checked | 2,279 |
| Deliberately corrupted certificates rejected | 5 |

The polynomial counts recheck the two polynomial examples already present in the linear suite; they are not additional disjoint runs. These finite checks validate the implementation. The uniform claims depend on the proofs above.

The five rejected corruptions are an unissued CRT proof reference, an omitted CRT outcome branch, a wrong native integer, a wrong linear decoder and an omitted measurement outcome. The checker also verifies the hidden-evaluation-coordinate obstruction and all four one-bit repair traces.

### 13.2 A separately authored polynomial brief

After the native frontend was frozen, the independent reviewer supplied a cubic over \(F_5\), with native target \(p(3)\), rather than all coefficients. The available tariff-\(1\) services were evaluation at \(0\), second derivative at \(0\), third derivative at \(0\), and a sample at either \(1\) or \(2\). A coefficient-returning direct procedure had tariff \(9\).

The compiler derived \(27\) measurement states and worst-case call tariff \(4\). For backend coefficients \((3,1,4,2)\), both generated branches returned the native value \(p(3)=1\). The independent checker verified all \(625\) coefficient vectors and \(1250\) complete policy runs and obtained the same optimum.

The chosen tie-breaking rule uses all four calls on both displayed branches. Another policy with the same worst-case tariff can omit one call on a particular branch; no expected-cost or shortest-every-branch claim is made.

### 13.3 Concrete accounting examples

For the original CRT protocol:

\[
5039
=1000\cdot5
+6\text{ query fields}
+10\text{ returned fields}
+2\text{ retention writes}
+6\text{ source decode operations}
+1\text{ native pair test}
+6\text{ CRT operations}
+5\text{ native checks}
+3\text{ witness fields}.
\]

Discovery contributes another \(357\), giving \(5396\) for one use. The direct baseline costs \(10027\) and is assigned zero discovery work in the comparison. Launching default \(A,B,\mathrm{DIRECT}\) pays \(14000\) before overhead; launching every lawful query variant pays \(35000\) before overhead. The unfiltered \(A,B\)-only baseline is cheaper but is not surely correct.

For the original linear protocol, discovery constructs \(5\) row-space states and \(35\) outcome transitions using \(41\) row reductions, plus two source-law validation reductions. Plan construction uses three further retention checks and six coefficient systems. Each displayed execution returns and retains two field values and performs two decoder field operations. Under the declared compact-JSON convention, it sends \(171\) request bytes and receives \(167\) response bytes, then emits a seven-byte native vector.

Those linear resource counts are not collapsed into a total-time claim. For \(N\) reachable states, \(E=\sum_a|\mathcal M_a|\), and maximum output height \(r\), the straightforward discovery uses \(NE\) transition reductions and \(N\) target checks, each bounded by \(O((d+r)d^2)\) field operations, plus \(O(NE)\) minimax work and the explicitly constructed decoder systems. Bit arithmetic and serialization are additional priced resources when the field encoding requires them.

### 13.4 Scope of completeness

| Result | Admissible choices covered |
|---|---|
| Exact safe-query theorem | Every offered first method, every lawful second query, all permitted outcomes and uniform executable native decoders in the stated completion class |
| CRT implementation | Every policy within the supplied call bound over the declared finite selector/complete-return/direct menus, using its fixed native constructor and evidence-handling implementation |
| Linear theorem | Every surely terminating adaptive protocol over the finite, stateless, labelled, value-independent measurement menus, with arbitrary local computation; exact worst-case call tariffs |
| General finite fixed point | Every observation-based protocol in the exact finite operational model and its admitted native output language |
| Unbounded negative controls | All call histories under each explicitly stated adversarial access invariant |

Every requirement of the request has a concrete disposition: native evidence and identity in §§1, 4 and 7; the route control in §3; derived connecting obligations and decoders in §§4 and 7; method choice and costs in §§6 and 8; changes of law, output and observation in §§5 and 8; independent inputs and re-descriptions in §§5.5–5.6, 8.5 and 13.2; the fresh native application in §9; precise failure and restoration conditions in §10; and the requested baselines in §11.

## References

### Project context, read at the supplied commit

- **[P1]** [Q112: Cross-stage composition of carrier, proof and repair](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1595e0a/archive/docs/research/addressed/Q112.md).
- **[P2]** [Q119: Discovering task displays across presentations](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1595e0a/archive/docs/research/addressed/Q119.md).
- **[P3]** [Q141: Deriving gaps in the readings of a diagram family](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1595e0a/archive/docs/research/addressed/Q141.md).
- **[P4]** [Use the toolkit as a diagram-design library](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/1595e0a/tools/library.md).

### Primary literature

- **[R1]** Michael Benedikt, Balder ten Cate and Efthymia Tsamoura, *Generating Plans from Proofs*. [Author-hosted paper](https://www.cs.ox.ac.uk/projects/pdq/share/tods.pdf). Native/source constraints, access restrictions, plan existence and constructive extraction.
- **[R2]** Antoine Amarilli and Michael Benedikt, *When Can We Answer Queries Using Result-Bounded Data Interfaces?*, Logical Methods in Computer Science 18(2:14), 2022. [Publisher](https://lmcs.episciences.org/9643), [DOI](https://doi.org/10.46298/lmcs-18(2:14)2022).
- **[R3]** Edsger W. Dijkstra, *Guarded Commands, Nondeterminacy and Formal Derivation of Programs*, 1975. [EWD472](https://www.cs.utexas.edu/~EWD/transcriptions/EWD04xx/EWD472.html).
- **[R4]** Krishnendu Chatterjee, Laurent Doyen, Thomas A. Henzinger and Jean-François Raskin, *Algorithms for Omega-Regular Games with Imperfect Information*, 2007. [Paper](https://arxiv.org/abs/0706.2619).
- **[R5]** Diego Calvanese, Giuseppe De Giacomo, Maurizio Lenzerini, Massimo Mecella and Fabio Patrizi, *Automatic Service Composition and Synthesis: the Roman Model*, 2008. [Paper](https://www.diag.uniroma1.it/~patrizi/docs/papers/IEEEdata-bullettin08.pdf).


