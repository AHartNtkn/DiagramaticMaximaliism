# Complete bounded discovery of polynomial observables

`feature_closure.py` implements a terminating decision procedure for one
explicit bridge class. It also supplies checked finite-horizon models when
that class exceeds a chosen dimension budget. It does not claim that every
compact native law admits a finite model in this class.

## Native input and exact scope

The native domain is all of $\mathbb Z^d$. Each command is an explicitly
given map with integer-polynomial coordinates. A JSON source lists
`state_variables` (or `variables`), `commands`, and optional `inverse_pairs`.
A polynomial is a list of `[coefficient, [exponents...]]` pairs. The parser
does not evaluate source text. An internal Python constructor also accepts
already formed SymPy expressions. Every supplied inverse pair is checked in
both orders by simultaneous substitution and polynomial normalization.

A bridge with budget $R$ must use at most $R$ polynomial features over
$\mathbb Q$, linear command updates, and linear readback of each original
native coordinate and the constant $1$. The constant counts toward $R$.
The semantic adapter from another native description to these polynomial
maps remains a separate proof obligation.

This contract excludes neither nonlinear geometric updates nor nonlinear
decoding in general. It only defines the precise class decided here. For a
restricted native domain, polynomial independence may differ from function
independence; the implementation does not apply the lower-bound conclusion
to such a restriction.

## Algorithm and completeness proof

Set

$$
W_0=\operatorname{span}_{\mathbb Q}\{1,x_1,\ldots,x_d\},\qquad
W_{k+1}=W_k+\sum_a g_a^*W_k,\quad g_a^*p=p\circ g_a.
$$

Compute each pullback of a current basis polynomial. Add it only if exact
coefficient elimination proves it independent of the features already
stored. Keep the **whole** pullback; do not independently add its monomials.
Each stored feature records its native coordinate seed and native word.
Words use execution order: `[a,b]` means apply $a$, then $b$. Pulling back
a feature with derivation word $w$ by command $a$ gives derivation `[a]+w`.

If the span stabilizes, return its exact action matrices and native
coordinate decoder. If the rank exceeds $R$, return $R+1$ independent
generated features and a nonzero coefficient minor. For $R\ge d+1$, at
most $R-d$ closure rounds are needed, counting the final stable or
overflowing round. If $R<d+1$, the initial features already exceed the
budget. Each nonstable round strictly increases dimension, which proves
termination for every fixed budget. There is no computation-time cutoff
in this implementation.

Any polynomial feature space satisfying the contract includes $W_0$ and
is closed under every $g_a^*$. Inductively it therefore includes every
$W_k$. A stable $W_k$ is the least such space. An independent list of
$R+1$ generated polynomials rules out every dimension-$R$ bridge in the
declared class. Polynomial independence is also independence as functions
on all integer tuples: a nonzero univariate polynomial has only finitely
many roots, and induction on the number of variables extends this fact
to the full integer lattice.

The positive certificate stores polynomials $p_i$, matrices $A_a$, and a
decoder $D$ satisfying coefficientwise identities

$$
\Phi(g_a(x))=A_a\Phi(x),\qquad D\Phi(x)=x,
\quad \Phi(x)=(p_1(x),\ldots,p_r(x))^\mathsf T.
$$

The decoder proves that $\Phi$ is injective. Induction proves exact
execution of every supplied word. Legitimate feature vectors are exactly
$\Phi(\mathbb Z^d)$; the implementation does not equate that image with
all of $\mathbb Q^r$ or $\mathbb Z^r$.

The checker reconstructs each feature from its seed and word, checks the
nonzero rank minor, checks every decoder and command identity, and
rechecks supplied inverse identities. It does not trust the discovery
algorithm's claim that its span stabilized. Metrics and elapsed time are
recorded measurements, separate from this mathematical certificate.

An exact lift supports supplied-word execution and transformation
comparison by **full matrix equality**, despite the fact that the native
image need not equal the entire feature space. To justify this, the
vectors $\Phi(x)$ for $x\in\mathbb Z^d$ span $\mathbb Q^r$. Otherwise a
nonzero rational linear functional would vanish on every $\Phi(x)$, so
a nonzero linear combination of the independent basis polynomials would
vanish on all integer tuples, which the polynomial identity argument
above excludes. Consequently, if two generated native transformations
agree, the difference of their action matrices annihilates a spanning
set and is zero. Conversely, equal matrices give equal feature values,
and the native decoder then gives equal native transformations. This
argument uses polynomial independence on the full integer lattice; it
does not assume that every feature tuple is attainable.

The lift does not supply a general orbit-membership or factorization
algorithm. Those query families require additional proofs and protocols.

## Positive diagnostic: preserve whole polynomials

The audit constructs $q=(2u-v)^2$ and the exact inverse command pairs

$$
A(u,v)=(u,v-1),\qquad a(u,v)=(u,v+1),
$$

$$
B(u,v)=(u+q,v+2q),\qquad b(u,v)=(u-q,v-2q).
$$

The least invariant feature span is
$\operatorname{span}\{1,u,v,q\}$, of dimension four. The actual stored
fourth feature is a whole coordinate pullback, so it can be $u+q$ rather
than $q$. Its span is the same. Splitting $q$ into $u^2,uv,v^2$ would
introduce unnecessary independent features.

The reproducible audit checks the universal identities and independently
replays all 85 words of length at most three over four commands on nine
native arguments, giving 765 exact native replays. These finite replays
supplement the polynomial proofs.

## Negative diagnostic and attainable horizon alternative

Use

$$
H(x,y)=(y,y^2-x),\qquad h(x,y)=(x^2-y,x).
$$

The checker verifies that $H$ and $h$ are mutual inverses. With budget
$R=4$, closure returns five independent pullbacks and a rank minor with
determinant $-1$. This is an explicit obstruction in the stated class.

There is no finite-dimensional invariant polynomial feature space
containing $x,y$: put $q_n=y\circ H^n$. Then $q_0=y$, $q_1=y^2-x$,
and $q_{n+1}=q_n^2-q_{n-1}$ for $n\ge1$. Induction gives
$\deg q_n=2^n$, since the squared leading term cannot cancel against the
strictly lower-degree subtraction. Distinct degrees imply linear
independence. The code additionally computes degrees through $n=5$.

For a finite horizon $L$, use the feature spaces $W_0,\ldots,W_L$ without
requiring stabilization. If $t$ commands remain, store $W_t$ feature
values. Every command uses a rectangular matrix

$$
C_{t,a}\Phi_t(x)=\Phi_{t-1}(g_a(x)),
$$

and decreases the remaining horizon to $t-1$. Every layer has native
coordinate readback. For $L=3$, the computed dimensions are $3,5,7,9$.
The checker proves every transition and decoder identity for all native
states and checks the inclusion of each preceding feature space. Thus
every word of length at most three is supported, including all future
native states reached during such a word. A fourth command is rejected
as outside the frozen horizon.

The source-free reader receives only the compiled model, native argument,
and command word. It evaluates the disclosed injection polynomials and
performs the supplied matrix-vector operations. It records the exact
feature vector and decoded output at every step. It has no native source
argument, native-command evaluator, or symbolic-substitution call.

This horizon injection **computes future observables at the native query
argument before the subsequent commands are read**. That work is not a
free encoding step. The trace separately reports injection, action-update,
and native-readback scalar arithmetic. If the maximum native polynomial
degree is $\delta\ge1$, every stored horizon-$L$ feature has degree at
most $\delta^L$. Before linear dependencies are removed, the constant and
coordinate pullbacks have at most
$1+d\sum_{k=0}^L s^k$ entries for $s$ native commands. Each degree-$D$
polynomial in $d$ variables has at most $\binom{d+D}{d}$ monomials, so
even finite-horizon injection and compilation can expand substantially.
Coefficient bit costs are additional. In this example the top layer has
nine polynomial features of maximum degree eight. This construction
proves an attainable result after changing the horizon/resource contract;
it does not show a compact-discovery advantage or avoid computing future
native observables during injection.

The audit checks all 15 words of length at most three over $H,h$ on 25
native arguments: 375 exact native replays. It also checks six deliberately
invalid cases: a false update coefficient, false rank determinant, false
horizon transition, false feature derivation, overlong word, and false
native inverse.

## Reproduction and costs

From the directory containing this note:

```sh
python feature_closure.py audit --output-dir evidence
python feature_closure.py check evidence/closure-henon-source.json evidence/closure-henon-R4.json
python feature_closure.py check evidence/closure-henon-source.json evidence/closure-henon-horizon3.json
python feature_closure.py read evidence/closure-henon-horizon3.json --point '[1,2]' --word '["H","H","H"]'
```

The first command writes `evidence/closure-audit.json`, both native fixture
descriptions, and their complete certificates. The recorded environment
uses SymPy 1.14.0 and Python exact integers/rationals.

The audit records pullbacks, span tests, rank calculations, inverse
identities, rounds, maximum monomial count, maximum degree, coefficient
bit lengths, and elapsed time. Reader traces count scalar additions and
multiplications. These counts are not bit-complexity bounds: exact
arithmetic operands may grow, polynomial substitution may expand, and
elimination may be expensive. No polynomial-time claim in the compact
source length is made. This is a complete bounded-dimension bridge test,
not a claim that structural discovery across the original remit is
uniformly feasible.
