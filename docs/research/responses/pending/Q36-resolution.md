# Q36 — Independent regular labels on compatible pairs

## Result

**The existence predicate in Q36 is recursively enumerable-complete, and therefore undecidable.** There is no sound algorithm that eventually reports failure on every infeasible instance. On feasible instances, enumerating finite automata and Boolean tables remains a complete synthesis procedure.

The lower bound holds under all of these restrictions simultaneously:

- Both word domains are the fixed language \(X=Y=\{0,1\}^{*}\).
- The positive relation is exactly equality: \(P=\{(w,w):w\in\{0,1\}^{*}\}\).
- The negative relation \(N\) is symmetric and irreflexive.
- Every negative pair has equal word lengths.
- A finite automaton accepts the convolutions of \(N\).

The reduction sends a deterministic Turing machine with a fixed input to such an instance, with

\[
M\text{ halts}
\quad\Longleftrightarrow\quad
\text{the constructed instance has finite regular labels.}
\tag{1}
\]

Sections 2–6 give the proof. Section 8 checks the controls in the request. No fixed bound on the number of labels or rectangles is assumed.

**Provenance.** The argument below is a new derivation in this response, not a claim that the cited literature already proves the result. Barceló, Figueira, and Morvan state unrestricted undecidability as Conjecture 7.1 and prove fixed-budget lower bounds [1]. Morvan's final 2025 thesis also leaves the unrestricted problem open; on p. 332 it retracts the 2023 introduction's assertion that general rational-relation separability was already known to be undecidable [2]. The direct halting construction below supplies that intermediate step independently. The October 2026 homomorphism dichotomy concerns a fixed finite target and is not used as an unrestricted lower bound [3].

## 1. Exact output predicate

For a finite alphabet \(A\), let \(A^{*}\) denote all finite words, including the empty word \(\varepsilon\). A local labeling of a regular domain \(X\subseteq A^{*}\) is a function

\[
\alpha:X\longrightarrow I
\]

to a finite set \(I\), with each inverse image \(\alpha^{-1}(i)\) regular. Empty inverse images can be deleted. Equivalently, a deterministic finite automaton reads the word and outputs the label assigned to its final state.

The requested output consists of two such functions \(\alpha:X\to I\), \(\beta:Y\to J\), together with a Boolean table \(T:I\times J\to\{0,1\}\), such that

\[
\begin{aligned}
(x,y)\in P&\Longrightarrow T(\alpha(x),\beta(y))=1,\\
(x,y)\in N&\Longrightarrow T(\alpha(x),\beta(y))=0.
\end{aligned}
\]

Their true pairs form

\[
S=\bigcup_{T(i,j)=1}\alpha^{-1}(i)\times\beta^{-1}(j).
\]

Conversely, if \(S=\bigcup_{i=1}^{k}A_i\times B_i\) separates \(P\) from \(N\), with every \(A_i\) and \(B_i\) regular, label each left word by its membership vector in the \(A_i\), and each right word by its membership vector in the \(B_i\). Set the table true when some index has a true bit on both sides. Boolean operations preserve regular languages, so these labels meet the specification. This proves the separator/output equivalence directly.

### Equality as the positive relation

Let \(E\subseteq A^{*}\times A^{*}\) be irreflexive. A proper finite regular coloring of \(E\) is a finite regular labeling \(c:A^{*}\to K\) satisfying

\[
(u,v)\in E\Longrightarrow c(u)\ne c(v).
\]

Then

\[
(\operatorname{Id}_{A^{*}},E)
\text{ has the requested labels}
\quad\Longleftrightarrow\quad
E\text{ has a proper finite regular coloring}.
\tag{2}
\]

For the forward implication, take the left labeling \(\alpha\). If \((u,v)\in E\) and \(\alpha(u)=\alpha(v)\), the negative pair \((u,v)\) and positive pair \((v,v)\) receive the same table entry, a contradiction. Thus the left labels already give a proper coloring. The right labels also give one, using the positive pair \((u,u)\).

For the reverse implication, use \(c\) on both sides and the equality table \(T(i,j)=[i=j]\). This proves (2) for directed or symmetric \(E\), without requiring the original two labelings to agree.

## 2. A rational relation on lists of configurations

Fix a deterministic Turing machine \(M\) and its input. We use a regular language \(C\) of finite-interval configuration records, an initial record \(c_0\), and an effectively rational partial successor relation \(\to\) on \(C\). Every record has at most one successor, and halting means having no successor.

Section 7 constructs these records and the successor transducer explicitly. It establishes the required properties without assuming a recognizability or separability theorem about rational relations.

Choose a delimiter \(\$\) that is not a configuration letter. Let \(A\) be the union of the configuration alphabet and \(\{\$\}\), and put

\[
B=\{(c\$,d\$):c,d\in C,\ c\to d\}.
\]

For pairs of words, multiplication means coordinatewise concatenation:

\[
(u,v)(u',v')=(uu',vv').
\]

Define

\[
E_M
=\{(\varepsilon,c_0\$)\}\ B^{+}\
\bigl(\{\varepsilon\}\times(C\$)^{*}\bigr).
\tag{3}
\]

Here \(B^{+}\) means one or more concatenated factors from \(B\). More explicitly, \((u,v)\in E_M\) precisely when, for some \(m\ge1\),

\[
\begin{aligned}
u&=u_0\$\cdots u_{m-1}\$,\\
v&=c_0\$d_1\$\cdots d_m\$t,
\end{aligned}
\]

where \(u_i,d_j\in C\), \(u_i\to d_{i+1}\) for \(0\le i<m\), and \(t\in(C\$)^{*}\).

This is an effective finite-transducer construction: read \(c_0\$\) on the second tape; perform one or more copies of the transducer for \(B\); then read any finite list of configuration records on the second tape. Finite automata can concatenate and repeat these finite transition graphs, so (3) is a rational relation.

Every source word in (3) has \(m\) delimiters. Its target has at least \(m+1\). Therefore

\[
E_M\cap\operatorname{Id}_{A^{*}}=\varnothing.
\tag{4}
\]

The construction does not test whether the input histories are genuine computations. Only the paired one-step conditions in (3) are checked.

### 2.1 An infinite run supplies arbitrarily many conflicting histories

If \(M\) does not halt, let its unique run be

\[
c_0\to c_1\to c_2\to\cdots,
\qquad
H_i=c_0\$c_1\$\cdots c_i\$.
\]

For every \(i<j\),

\[
(H_i,H_j)\in E_M.
\tag{5}
\]

Indeed, use the \(i+1\) factors

\[
(c_0\$,c_1\$),\ldots,(c_i\$,c_{i+1}\$)
\]

in \(B^{+}\), followed by \(c_{i+2}\$\cdots c_j\$\) on the second tape. That last word is empty when \(j=i+1\).

The words \(H_i\) are distinct because they have different numbers of delimiters, even if configurations repeat. Equation (5) prevents any finite coloring of \(E_M\).

### 2.2 A halting run supplies a finite regular coloring

Suppose instead that the run halts after \(h\) transitions:

\[
c_0\to\cdots\to c_h,
\qquad c_h\text{ has no successor}.
\]

Here again write \(H_i=c_0\$\cdots c_i\$\), now for \(0\le i\le h\).

For every word \(w\in A^{*}\), define

\[
\kappa(w)=\max\left(
\{0\}\cup
\{\ell\in\{1,\ldots,h+1\}:H_{\ell-1}\text{ is a prefix of }w\}
\right).
\tag{6}
\]

These are \(h+2\) possible labels. Their inverse images are explicitly regular:

\[
\begin{aligned}
K_0&=A^{*}\setminus H_0A^{*},\\
K_\ell&=H_{\ell-1}A^{*}\setminus H_\ell A^{*}
&&\text{for }1\le\ell\le h,\\
K_{h+1}&=H_hA^{*}.
\end{aligned}
\tag{7}
\]

For every edge \((u,v)\in E_M\),

\[
\kappa(u)<\kappa(v).
\tag{8}
\]

There are three cases.

1. If \(\kappa(u)=0\), the target starts with \(c_0\$\) by (3), so \(\kappa(v)\ge1\).
2. If \(1\le\kappa(u)=\ell\le h\), the first \(\ell\) source records are exactly \(c_0,\ldots,c_{\ell-1}\). Determinism and the \(B\)-tests force the corresponding target records to be \(c_1,\ldots,c_\ell\). Together with the initial \(c_0\$\), this makes \(H_\ell\) a prefix of \(v\), so \(\kappa(v)\ge\ell+1\).
3. A source with \(\kappa(u)=h+1\) would have \(c_h\) among its records. Every source record in (3) must have a successor. This is impossible for \(c_h\), so this case gives no edge.

The argument includes \(h=0\): the only possible edge sources then have label zero. We have proved

\[
M\text{ halts}
\quad\Longleftrightarrow\quad
E_M\text{ has a proper finite regular coloring}.
\tag{9}
\]

The relation \(E_M\) is rational, not necessarily synchronous. The next lemma transfers exactly the property needed in (9).

## 3. Converting rational edges into automatic edges

### Lemma: synchronized waiting preserves finite regular colorability

From any rational relation \(E\subseteq A^{*}\times A^{*}\), one can effectively construct a length-preserving automatic relation

\[
F\subseteq\Gamma^{*}\times\Gamma^{*},
\qquad \Gamma=A\cup\{z\},
\]

such that:

1. Erasing every \(z\) from an \(F\)-edge gives an \(E\)-edge.
2. \(F\) has a proper finite regular coloring if and only if \(E\) does.
3. Both coloring transfers use the same set of labels.

The fresh letter \(z\) is an **ordinary input letter**. It is distinct from the right-padding symbol used to define canonical convolutions.

### 3.1 Effective construction

Normalize a transducer for \(E\) so each transition reads exactly one letter on exactly one tape. A transition reading two finite words can be replaced by finitely many one-letter moves through fresh states. Remove transitions reading nothing on either tape by epsilon closure. Thus all remaining moves have the form

\[
(a,\varepsilon)\quad\text{or}\quad(\varepsilon,a),\qquad a\in A.
\]

Replace them respectively by

\[
(a,z)\quad\text{or}\quad(z,a),
\]

and add a \((z,z)\)-loop at every state. Preserve the initial and accepting states. This is a finite automaton over \(\Gamma\times\Gamma\), so its accepted relation \(F\) is automatic and every accepted pair has equal lengths.

Let \(e:\Gamma^{*}\to A^{*}\) erase \(z\) and preserve every letter in \(A\). Deleting the joint-wait loops from an accepting run yields an original transducer run; consequently

\[
(u,v)\in F\Longrightarrow(e(u),e(v))\in E.
\tag{10}
\]

In particular, if \(E\) is irreflexive, so is \(F\).

### 3.2 Lifting a coloring by erasure

If \(c:A^{*}\to K\) properly colors \(E\), define \(\widehat c(w)=c(e(w))\). Equation (10) makes it proper for \(F\). If \(c\) has regular inverse images, so does \(\widehat c\): a finite-output automaton for \(c\) becomes one for \(\widehat c\) by giving the new letter \(z\) the identity transition at each state.

### 3.3 Pulling a regular coloring back through a uniform spacing

Let a complete deterministic finite-output automaton \(D\), with \(n\ge1\) states, compute a proper coloring

\[
\widehat c:\Gamma^{*}\to K
\]

of \(F\). A finite family of regular color classes always admits such a \(D\), by taking the product of their complete DFAs.

Let \(\tau\) be the state transformation induced by reading \(z\). Set

\[
L=(n+1)!.
\]

Every orbit of a transformation on \(n\) states enters a cycle after at most \(n-1\) steps, and its cycle has length at most \(n\). Every such cycle length divides \(L\), and \(L-1\ge n-1\). Hence, as transformations on all states, for every \(k\ge1\),

\[
\tau^{kL-1}=\tau^{L-1},
\qquad
\tau^{kL}=\tau^{L}.
\tag{11}
\]

For a word \(a_1\cdots a_s\in A^{*}\), define

\[
f_L(a_1\cdots a_s)
=(z^{L-1}a_1)\cdots(z^{L-1}a_s)z^L.
\tag{12}
\]

In particular, \(f_L(\varepsilon)=z^L\). Define the pulled-back coloring

\[
c(w)=\widehat c(f_L(w)).
\tag{13}
\]

This coloring is regular and uses the same output set \(K\). To construct its finite-output automaton explicitly, replace the transition on each \(a\in A\) by the transition of \(D\) on \(z^{L-1}a\). At each state, use the output that \(D\) gives after reading an additional \(z^L\) from that state.

It remains to prove that (13) properly colors \(E\).

Fix \((u,v)\in E\) and one accepting normalized transducer run with \(r\) one-letter moves. In the automaton for \(F\), perform the \(j\)-th real move at position \(jL\), for \(1\le j\le r\). Use \((z,z)\)-loops at all other positions, and end at position \((r+1)L\). This is an accepting run; call its two read words \(U,V\).

Consider one tape. Suppose its real letters are \(a_1,\ldots,a_s\), emitted at real-move indices \(j_1<\cdots<j_s\). Its scheduled word is

\[
z^{j_1L-1}a_1\,
z^{(j_2-j_1)L-1}a_2\cdots
z^{(j_s-j_{s-1})L-1}a_s\,
z^{(r+1-j_s)L}.
\tag{14}
\]

Every run of \(z\)'s before a real letter has length \(kL-1\) for some \(k\ge1\); the final run has length \(kL\) for some \(k\ge1\). By (11), replacing these runs respectively by \(z^{L-1}\) and \(z^L\) leaves the final state of \(D\) unchanged. A tape with no real letters reads \(z^{(r+1)L}\), which likewise has the same state transformation as \(z^L\).

Therefore

\[
\widehat c(U)=\widehat c(f_L(u))=c(u),
\qquad
\widehat c(V)=\widehat c(f_L(v))=c(v).
\tag{15}
\]

Since \((U,V)\in F\) and \(\widehat c\) is proper, (15) gives \(c(u)\ne c(v)\). This proves the lemma.

The pair \((f_L(u),f_L(v))\) need not have equal lengths and need not be an \(F\)-edge. The proof uses the actual edge \((U,V)\), whose two words have equal lengths and whose colors agree with the two canonical colors in (15). Also, \(L\) is chosen only in the proof from a hypothetical coloring; constructing \(F\) does not require choosing or knowing \(L\).

## 4. The promised automatic instance

Apply the lemma to \(E_M\), obtaining \(F_M\). Define

\[
X=Y=\Gamma^{*},\qquad
P_M=\operatorname{Id}_{\Gamma^{*}},\qquad
N_M=F_M\cup F_M^{-1}.
\tag{16}
\]

These data are computable from the machine and its input alone.

Equality has a synchronous finite automaton. The inverse relation \(F_M^{-1}\) is obtained by interchanging the two letters on each transition, and a finite automaton can take the union. Thus \(N_M\) is automatic, symmetric, and length-preserving. It is irreflexive by (4) and (10), so \(P_M\cap N_M=\varnothing\) for every input machine, whether it halts or not.

Symmetrization does not change proper colorings. Combining (2), (9), and the lemma gives

\[
\begin{aligned}
M\text{ halts}
&\Longleftrightarrow E_M\text{ has a finite regular coloring}\\
&\Longleftrightarrow F_M\text{ has a finite regular coloring}\\
&\Longleftrightarrow N_M\text{ has a finite regular coloring}\\
&\Longleftrightarrow(P_M,N_M)\text{ has the requested labels}.
\end{aligned}
\tag{17}
\]

When the run halts, one concrete witness uses the regular languages \(e^{-1}(K_\ell)\), with the \(K_\ell\) from (7), on both sides and the equality table. When the run is infinite, an assumed finite regular labeling would pull back to a finite coloring of the histories in (5), contradicting the pigeonhole principle.

This establishes the undecidability lower bound from the halting problem [4]. The construction's effectiveness does not depend on finding the halting run; that run is used only to prove existence of a witness in the halting case.

## 5. A fixed binary alphabet suffices

Choose \(d\ge1\) and an injective map \(\rho:\Gamma\to\{0,1\}^{d}\), and extend \(\rho\) to words by concatenation. Put

\[
P^{(2)}=\operatorname{Id}_{\{0,1\}^{*}},
\qquad
N^{(2)}=\{(\rho(u),\rho(v)):(u,v)\in N_M\}.
\tag{18}
\]

Replace each letter-pair transition of the automaton for \(N_M\) by a path of length \(d\) reading the two binary codewords synchronously. Thus \(N^{(2)}\) is automatic, symmetric, irreflexive, and length-preserving.

A regular coloring of \(N^{(2)}\) pulls back through \(\rho\) to one of \(N_M\). Conversely, a regular coloring of \(N_M\) gives regular color classes on \(\rho(\Gamma^{*})\) by replacing each symbol with its codeword. The language \(\rho(\Gamma^{*})\) is regular, as is its complement. Assign one additional color to all words outside it; those words have no incident negative edges. This extends the coloring to all of \(\{0,1\}^{*}\).

Therefore (17) holds for (18). Both domains can be fixed in advance, and no extra geometric, syntactic, or alphabet restriction is being hidden in the input.

## 6. Exact computability consequences

### 6.1 Recursive enumerability and witness production

Given any input \((X,Y,P,N)\) from Q36, enumerate two complete deterministic automata, one for each input alphabet, and all Boolean tables indexed by their states. Use a reached state as a local label, restricting each state inverse image to \(X\) or \(Y\). Delete empty inverse images if nonempty partition parts are required.

For each candidate, its table defines an automatic relation \(S\). On a padded convolution, simulate the two local automata; after a coordinate ends, keep that coordinate's state fixed while the other coordinate finishes. Accept according to the Boolean table. Reject malformed convolutions and restrict all complements to \(X\times Y\).

Compute automata for

\[
P\cap((X\times Y)\setminus S),
\qquad
N\cap S.
\tag{19}
\]

Each emptiness test terminates by finite graph reachability. Return the first candidate for which both languages are empty.

Every finite regular partition is refined by the reached-state partition of the product of its class DFAs. Hence every valid solution appears in this enumeration, possibly with additional labels. The procedure terminates on every feasible input and returns the required automata and table.

Together with (17), this proves recursive-enumerable completeness under computable many-one reductions. Equivalently, the yes-instances are \(\Sigma^0_1\)-complete.

### 6.2 A complete failure detector cannot exist

Suppose a sound algorithm halted and reported failure on every infeasible promised input. Dovetail it with the positive synthesis search above. Exactly one would eventually return, yielding a total decision procedure for the promised inputs. Applying it to (18) would decide whether \(M\) halts, contradicting (17).

Thus the infeasible instances are not recursively enumerable on the disjointness promise. They are \(\Pi^0_1\)-complete. The promise itself is decidable by synchronous intersection emptiness, so the same classification applies to the set of valid infeasible input descriptions. This excludes a single sound and complete failure-detection procedure; it does not prevent proofs of failure for particular inputs.

### 6.3 No computable general bound on label counts

The reduction also shows why an unspecified budget cannot be replaced by a computable universal budget.

If the machine halts after \(h\) transitions, the \(h+1\) histories \(H_0,\ldots,H_h\) are pairwise adjacent in the symmetrization of \(E_M\): the same verification as (5) applies to every \(i<j\le h\). Consequently, any regular coloring of \(N_M\) needs at least \(h+1\) colors, because Section 3 pulls it back without adding colors. The same lower bound holds after binary coding. By the proof of (2), either local labeling of a separator is itself a proper coloring.

If a computable function of the input description length bounded the necessary number of labels on either specified side for every feasible input, construct (18), compute that bound \(b\), and simulate \(M\) for \(b\) transitions. Every halting machine would have to halt within that time, since \(h+1\le b\). This would decide halting. Therefore no such bound exists.

A computable bound on rectangle count is also impossible: \(k\) rectangles induce at most \(2^k\) distinct left membership vectors, giving the same contradiction with bound \(2^k\). A computable bound on total automaton-and-table description length is impossible as well.

These conclusions concern unbounded synthesis. The known fixed-budget lower bounds are not premises of the proof.

## 7. Explicit machine records and successor transducer

This section supplies the effective machine construction used in Section 2.

Take a deterministic machine with a two-way infinite tape. Let \(T\) be its finite tape alphabet, containing a blank symbol \(\square\), and let \(Q\) be its finite state alphabet, disjoint from \(T\). A finite-interval configuration record is a word

\[
u q a v,
\qquad u,v\in T^{*},\ q\in Q,\ a\in T.
\]

It stores the tape interval \(uav\), with the head scanning \(a\) in state \(q\). All cells outside the stored interval are blank. The interval grows by one cell when a move crosses its boundary, and is never trimmed. The set of records is the regular language

\[
C=T^{*}QT^{+}.
\]

Because \(T\) and \(Q\) are disjoint, each record has a unique parse \(uqav\). For a fixed input \(w\), the initial record is \(q_0w\) if \(w\ne\varepsilon\), and \(q_0\square\) otherwise.

Let a defined transition on \((q,a)\) write \(b\), change to state \(r\), and move right, left, or stay. Its record transitions are:

| Move and boundary condition | Source | Target |
|---|---|---|
| Right, another stored cell exists | \(u q a c v\) | \(u b r c v\) |
| Right, at the right boundary | \(u q a\) | \(u b r\square\) |
| Left, another stored cell exists | \(u c q a v\) | \(u r c b v\) |
| Left, at the left boundary | \(q a v\) | \(r\square b v\) |
| Stay | \(u q a v\) | \(u r b v\) |

Here \(c\in T\) and \(u,v\in T^{*}\). A state-symbol pair with no defined transition has no successor. For a record with a defined transition, the machine transition and the empty/nonempty status of the appropriate tape segment select exactly one applicable rule.

Each rule is rational. Write

\[
D_T=\{(t,t):t\in T\}^{*}
\]

for synchronous copying of any tape word. For example, an interior left move contributes the finite union

\[
\bigcup_{c\in T}
D_T\,\{(cqa,rcb)\}\,D_T,
\]

and its left-boundary rule contributes

\[
\{(qa,r\square b)\}\,D_T.
\]

The right and stay cases use the corresponding fixed replacement strings and copying on their permitted sides. Finite union over the transition table yields a finite transducer for \(\to\). Appending \((\$,\$)\) gives the transducer for \(B\).

Induction on the number of machine moves verifies that these records track the tape, head, and state of the original machine. Boundary growth adds a blank cell exactly where the original infinite tape is blank. Therefore the record run halts exactly when the original machine halts. Multiple records can describe the same physical tape after adding blank margins; this causes no problem, because each stored record has at most one successor and the reduction follows the run from the chosen \(c_0\).

## 8. Controls from the request

### Parity on the diagonal

On \(X=Y=A^{*}\), let

\[
P=\{(w,w):|w|\text{ is even}\},
\qquad
N=\{(w,w):|w|\text{ is odd}\}.
\]

Use the two left labels \(|w|\bmod2\), one constant right label, and output true on the even label. This satisfies every specified pair.

Requiring every other pair to be false changes the task to exact recognition of the even-length diagonal. Over a nonempty alphabet it has infinitely many distinct nonempty rows: for distinct even-length words \(u,v\), the column \(u\) distinguishes their rows. Hence it has no finite exact labeling. The unconstrained entries in Q36 are essential.

### Every pair specified

When \(N=(X\times Y)\setminus P\), the table must recognize \(P\) exactly. Equality of rows is then an automatic equivalence relation:

\[
x\equiv_X x'
\quad\Longleftrightarrow\quad
\forall y\in Y\;[P(x,y)\leftrightarrow P(x',y)].
\]

Compute it by a three-track comparison, existential projection of a distinguishing \(y\), and complement within \(X\times X\). Normalize projected words by deleting trailing all-padding columns. Shortlex order is automatic and has a least member in every nonempty subset of finite words. The least words of the equivalence classes form the regular language

\[
R_X=\{x\in X:\neg\exists x'\in X\;(x'<_{\mathrm{shortlex}}x\land x'\equiv_X x)\}.
\]

Its finiteness is decidable by testing a DFA for \(R_X\) for a reachable cycle that can reach an accepting state. Apply the same construction to columns. If either representative language is infinite, finite exact labels are impossible. Otherwise enumerate both finite sets; each equivalence class is regular by fixing the corresponding representative, and the values of \(P\) on representative pairs give the table. Distinct rows or columns cannot be merged, which also gives the separate minimum label counts. This is the full-product construction referenced in the request [5]. Empty domains are immediate vacuous cases.

With unspecified entries, mere absence of a conflicting partner is generally not transitive. For example, at one column, a row prescribed true is compatible with an unspecified row, which is compatible with a row prescribed false; the first and third rows conflict. The exact-row quotient therefore does not extend to the partial specification by the same construction. The halting reduction proves that no total general replacement exists.

### Equality versus graph edges

The equivalence in (2) proves the graph control exactly. For an infinite complete graph, the equality-positive instance cannot have finite left labels: two different vertices with the same left label would make the corresponding negative pair and a diagonal positive pair indistinguishable. This is a direct pigeonhole proof for that particular infeasible input.

## 9. Verification and scope

The decisive universal obligations are proved explicitly: the history relation is rational; a halting run gives a finite regular coloring; a nonhalting run gives all edges (5); the ordinary-wait lift is automatic; (11)–(15) preserve regular coloring in the reverse direction; and the constructed positive and negative relations are disjoint for every input machine.

As an additional finite check, [Q36-verification.py](Q36-verification.py) exhaustively checked all 3,413 transformations on sets of sizes 1 through 5, with 47,130 checks of the two wait-power equalities. It also checked 600 scheduled runs, including empty tapes, with 3,600 endpoint-state comparisons, and all 75 deterministic partial transition systems on sets of sizes 1 through 3. The latter supplied 7,130 halting-case history edges with strict rank increase and 1,980 nonhalting-case history-prefix edges. All checks passed. These finite checks are supporting arithmetic and construction checks; they are not a formal verification of the unbounded theorem. Run the complete checker with `python3 Q36-verification.py`.

The original decision endpoint is settled by (17) and the recursively enumerable upper bound. The returned result is the permitted undecidability proof, with the stronger conclusion that no sound complete failure detector exists.

## References

1. Pablo Barceló, Diego Figueira, and Rémi Morvan. **Separating Automatic Relations.** MFCS 2023; full version arXiv:2305.08727v2. Theorem 3.1 gives the regular-colorability connection; Theorem 5.6 concerns a fixed rectangle bound; Conjecture 7.1 states the unrestricted undecidability conjecture. [Full paper](https://arxiv.org/pdf/2305.08727); [published article](https://doi.org/10.4230/LIPIcs.MFCS.2023.17).
2. Rémi Morvan. **Homomorphism Problems in Graph Databases and Automatic Structures.** Final thesis, October 8, 2025. Chapter X.1, p. 332, including Open Problem X.1.1 and the correction to the 2023 rational-separability assertion. [Final manuscript, p. 332](https://www.morvan.xyz/thesis/thesis-morvan-2025-10-08.pdf#page=332); [author's thesis page](https://www.morvan.xyz/phd/); [arXiv record](https://arxiv.org/abs/2510.07422).
3. Antoine Cuvelier and Rémi Morvan. **A Dichotomy Theorem for Homomorphism Problems on Automatic Structures.** arXiv:2602.18238v2, revised October 17, 2026. The target structure is fixed and finite. [Full paper](https://arxiv.org/html/2602.18238v2).
4. A. M. Turing. **On Computable Numbers, with an Application to the Entscheidungsproblem.** Proceedings of the London Mathematical Society, series 2, volume 42 (1936–1937), pp. 230–265, with the subsequent correction. The halting problem used here is the standard machine-termination formulation of undecidable computation. [Original paper scan](https://theory.stanford.edu/~trevisan/cs172-07/turing36.pdf).
5. Anthony Hart. **Reading a relationship from finite labels on two independent views.** The repository document cited in the request, at commit 2750850. [Source](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/2750850/docs/research/addressed/independent-word-labels.md).

Prepared November 28, 2026.
