# Q128-05 — Native separators, derived witnesses, and joint coverage

This document supplies the correctness arguments for the designer procedure
frozen in `METHOD-FREEZE.md`, SHA-256
`3c9976617be8b722529e8957296d0d8b678d57ddd75ca69e577c3e2e89f16482`.
The arguments do not assume an editable calculation, a distinguished output,
a history, a supplied question library, or a fixed inventory of view types.
They do not infer an unstated human purpose. Semantic proposals, native
definitions, proofs, and the choice of an admissible later-question class are
recorded mathematical design work.

The generic theorems below are not a claim of new mathematics. Their role is
to make the proposed family's obligations exact, expose false transfers, and
separate a justified stopping claim from an unexamined choice of task.

## 1. Two kinds of alternatives must remain distinct

Let `N` be an explicitly stated class of complete native situations. A member
can be a fixed mathematical structure, a structure with recorded observations,
or a structure with a designated performed event. Which of these is native is
established by the source, not by the drawing procedure.

Let `e` be the supplied evidence. Define

\[
 E_e=\{n\in N:n\text{ satisfies every supplied evidence assertion}\}.
 \tag{1}
\]

`E_e` records uncertainty about which native situation holds. If an exact
fixed structure is supplied, `E_e` can be a singleton. It is not then necessary
to manufacture additional native worlds to justify making a useful picture.

A known native situation can separately define many admissible mathematical
witnesses. After the designer has justified a construction in native terms,
write its validity relation as

\[
 W\subseteq\{(n,w):n\in N,\ w\in\Omega_n\},\qquad
 W_n=\{w:(n,w)\in W\}.
 \tag{2}
\]

Here `Omega_n` and the predicate defining `W_n` are outputs of native
mathematical reasoning, not a required source vocabulary. A witness might be
a solution, an isomorphism, a decomposition, a certificate, or another
explicitly defined structure. These examples do not select its type for a
fresh subject. The definition must state its parameters, validity condition,
and the relations connecting it to the supplied native entities.

Several witnesses in `W_n` do not mean the native situation `n` is unknown.
Selecting one admissible witness does not show that it was previously used or
performed. A recorded actual witness, when the source provides one, is an
additional designated native fact. An arbitrary member of `W_n` cannot
replace that designation.

There are also two different empty cases:

- `E_e` empty means the supplied evidence is inconsistent with the declared
  native laws.
- `E_e` nonempty with a requested witness fiber empty means the requested
  construction has no admissible witness. The known source can remain
  perfectly consistent.

The procedure's word *inconsistent* refers to the first case, or to an
explicitly asserted joint claim whose own native validity relation is empty.
It must not be applied to the source merely because an optional construction
is impossible.

## 2. What evidence permits an actual answer

Suppose a native factual question has a well-defined answer
`q:N→A`. Its admissibility includes the existence and designation of its
subject. A question about a performed event cannot acquire that subject by
silently selecting a possible event. If the source does not establish that
such an event exists, this is a missing premise, not merely an unknown answer.

For consistent evidence, define the exact answer alternatives

\[
 Q(e)=\{q(n):n\in E_e\}.
 \tag{3}
\]

**Theorem 1 — actual-answer descent.** A definite actual answer follows from
`e` exactly when `Q(e)` is a singleton. Across a uniform class of native
situations, if evidence is a function `epsilon:N→D`, a decoder
`d:D→A` satisfying `q=d∘epsilon` exists exactly when

\[
 \epsilon(n)=\epsilon(n')\ \Longrightarrow\ q(n)=q(n').
 \tag{4}
\]

**Proof.** If the answer is determined, every native situation compatible with
the same evidence must give it. Conversely, if every such situation gives one
answer, define the decoder on that evidence value to be that answer. Equation
(4) makes this definition independent of the chosen native situation. A pair
with equal evidence and different answers rules out a decoder because it
would receive one input and require two outputs. Empty evidence fibers do not
authorize an actual answer; they fall under inconsistency instead. ∎

A separating pair is constructive: display its two native possibilities and
the answer discrepancy. This explains precisely which actual question cannot
be recovered. It does not establish that a particular drawing, or an entire
history, is the uniquely necessary repair.

### The smallest required discriminator need not be the full origin

An additional native record `g:N→B` makes `q` recoverable when

\[
 \ker(\epsilon,g)\subseteq\ker q.
 \tag{5}
\]

For each evidence fiber, the partition by `q` is the coarsest partition that
can determine this one answer. Any successful discriminator must separate
the native situations having different `q` values in that fiber. Taking
`g=q` proves a mathematical information bound, but it does **not** prove that
the answer itself can be measured or that a missing record is obtainable.

An attainable clarification therefore needs one of two concrete grounds:

1. A specified accessible native record or observation whose relation to
   `q` is proved and which satisfies (5).
2. A purpose clarification that explicitly changes the promised question,
   for example from recovering an actual event to exhibiting an admissible
   event.

If neither factual evidence nor a changed purpose is available, (3), its
native witnesses, and the demonstrated obstruction are the exact achievable
answer. Choosing a representative is not recovery of missing information.

## 3. An exactly known source can still need a derived depiction

If `E_e={n}`, every well-defined factual question about `n` is determined.
Theorem 1 then supplies no nontrivial lower bound on the effort required to
answer it. The source may still define a large `W_n`, a difficult search, or
relations that its ordinary drawing does not make directly readable.

For this case a sufficient depiction needs an explicit reader, not a claim
that the source is informationally deficient. After purpose analysis, let
`P_n` be the justified class of later selections and questions, and let

\[
 A_n(p)\subseteq B_{n,p}\qquad(p\in P_n)
 \tag{6}
\]

be their native answer relations. A public geometric encoding `M(n)` and a
reader `R` must satisfy

\[
 R(M(n),p)=A_n(p)
 \tag{7}
\]

for every promised later `p`, with all returned native witnesses decoded and
checked. The reader's parameters and rules must be stated; an unreported
source-specific answer oracle does not establish (7) as a usable handoff.

If the claim is uniform over a source class, that class must also be named.
If it concerns only one fixed source, the later-question range and reader
procedure must be explicit. A table of all answers can satisfy (7), but its
construction, storage, labels, and decoding are then part of the design. It
does not by itself explain how the designer selected the useful questions.

An unrestricted reader of the complete native source can compute every
consequence that the designed family computes. A derived object can provide
a useful intermediate result or a cheaper access path; it cannot add a new
native fact. The corresponding computational or physical claim needs its
own executed protocol or declared price comparison.

## 4. How a native question tests competing organizations

Before choosing a layout, the designer proposes organizations with explicit
semantic summaries `o_1:N→Y_1` and `o_2:N→Y_2`, or explicit reader procedures
for one known source. The source need not have supplied these summaries.
They are mathematical proposals whose relation to the broad purpose must be
recorded before the separating calculation is executed.

For a uniform source class and a justified finite question class `P`, write
`A_p(n)` for the exact answer relation, including invalid-question status
where necessary. Define the purpose equivalence

\[
 n\equiv_P n'\quad\Longleftrightarrow\quad
       \forall p\in P\; A_p(n)=A_p(n').
 \tag{8}
\]

**Theorem 2 — task-relative sufficient summary.** A summary `o` supports all
questions in `P` through a decoder receiving only `o(n)` and `p` exactly when

\[
 \ker o\subseteq\equiv_P.
 \tag{9}
\]

**Proof.** Equal summaries must lead the decoder to equal answers for every
equal question. Conversely, if (9) holds, define the decoded answer on each
summary class using any native member; all members give the same relation.
For finite data this decoder is constructible by enumeration. ∎

A failure supplies a native question and two native situations that the
proposed organization identifies incorrectly. On one exactly known source,
an alternative test can exhibit a promised later query that the proposed
reader cannot answer within its stated operations or budget, while a native
calculation supplies the answer. This is a procedural counterexample; it
must not be described as irrecoverable information loss.

The quotient `N/equiv_P` has the fewest distinguishable semantic summary
states for this task-relative answer behavior. It is not a unique mathematical
ontology, a smallest drawing, or a fastest reader. Nor is it automatically
sufficient for returning the particular native witness that produced an
answer. If exact witness identity is promised, that identity must be part of
the answer relation in (8).

This theorem does not choose `P`. Its purpose is to test a native interpretation
after the designer has justified that interpretation from the broad brief.
Using a supplied inventory that already names all decisive questions and
objects would settle a later optimization problem instead.

## 5. Derived definitions and identity obligations

For every newly introduced mathematical description, the design record must
identify:

- Its exact type and membership or validity predicate in native terms.
- Its source parameters and the evidence or proved laws used to define it.
- The native question or construction that made it relevant.
- The interpretation maps or relations to the supplied native entities.
- Whether an element is supplied, derived, selected as an example, assumed
  conditionally, or designated by an actual native record.

These distinctions are mathematical, not stylistic annotations. A generated
valid witness and an observed actual witness may have equal values while
supporting different claims about provenance.

A depiction key can name a native entity, an element of a derived set, or an
equivalence class. These are different types. A key naming an equivalence
class does not name one of its representatives unless an additional choice
is explicitly retained. Two printed copies of a native key refer to the same
entity. A matching value or color does not establish equality of entity IDs.

When several native witnesses give the same depicted result, the interpretation
is a relation with a fiber of witnesses. The reader may display that fiber,
select a permitted member, or prove that a requested property is constant on
it. None of these operations licenses replacing an actual designated witness
by an arbitrary member of the fiber.

## 6. Joint transfer requires one compatible witness

Fix a native situation and a justified joint task. Let `W` be its finite
relation of complete compatible witnesses for that task. Treat a member
`w∈W` as a complete typed assignment to the variables whose compatibility
the task asserts. Let

\[
 p_i:W\to V_i
 \tag{10}
\]

be the depicted entities or facts. If an interpretation has several choices
for one witness, add those choice variables to the witness relation before
using single-valued maps (10).

A finding `B_i⊆V_i` in one view restricts the common relation to

\[
 W' = \{w\in W:p_i(w)\in B_i\}.
 \tag{11}
\]

Its exact consequences in another view are `p_j[W']`. Several findings use
the intersection of all their inverse images in the **same** `W`. Empty
intersection means the findings have no jointly compatible witness. It does
not mean that each finding was separately impossible.

**Theorem 3 — exact witnessed transfer.** Formula (11) followed by projection
returns exactly the native possibilities compatible with the retained
finding. Repeated restrictions and projections remain exact provided that
the common witness relation, or information sufficient to reconstruct it,
is retained.

**Proof.** A returned value is the image of an actual `w` satisfying every
retained predicate, so it is sound. Every such native witness passes the
same predicates and contributes its image, so the result is complete.
Intersection of inverse images gives the same test for any finite collection
of findings. ∎

The retained native source ID alone can be too weak. For a known source with
joint witness relation `{(0,0),(1,1)}`, both coordinate projections are
`{0,1}`. Linking those projections only by the one source ID admits `(0,1)`,
although no complete witness realizes it. This is a joint ghost.

Linking by an injective complete-witness ID is sufficient. Define

\[
 L_i=\{(\operatorname{id}(w),p_i(w)):w\in W\}.
 \tag{12}
\]

The natural join of all `L_i` on the witness ID is exactly
`{(id(w),p_1(w),…,p_k(w)):w∈W}`. For any joined ID there is one native
witness, and every joined value is its corresponding projection. The converse
inclusion is immediate. If a baseline already has these native IDs and links,
it is sufficient and must receive that credit.

Without complete-witness IDs, an independently accurate collection of views
is jointly sufficient only if its join is proved exact, or if candidates are
validated against the retained native relation. A ghost supplies a concrete
reason to add a discriminator, a relation, or native validation. It does not
prove that a new permanent panel is needed.

### Individual answer sets can conceal different joint mathematics

The relations `{(0,0),(1,1)}` and `{(0,1),(1,0)}` have the same individual
coordinate projections. They disagree on whether equal coordinates are
jointly possible. Thus verifying every coordinate view separately cannot
prove coverage for the combined question. The task contract must include
its promised combinations when applying Theorem 2.

## 7. Evidence, choices, and quantifiers during interaction

A reader state must preserve the type of each commitment. In particular:

- New observed native evidence can refine `E_e`.
- A hypothetical condition restricts the candidate witness relation and
  remains labelled conditional.
- Selecting an admissible example chooses a witness; it does not retrospectively
  make that witness an observed or performed event.
- A possible answer exhibits a valid witness.
- A necessary statement is checked over the whole stated remaining witness
  relation. If that relation is empty, report emptiness explicitly rather
  than presenting a vacuous universal statement as an exhibited solution.
- An actual answer uses Theorem 1 on the relevant evidence and designated
  native subject. Filtering candidates by preference is not new evidence.

For example, if evidence allows two situations with factual answers `0` and
`1`, choosing the first situation as an illustrative possibility does not make
the actual answer `0`. The evidence-compatible alternatives remain two until
new evidence or a changed question justifies a different commitment.

A validated native construction can create a new entity from a chosen witness.
The resulting provenance is “constructed by this operation.” It must not be
reported as recovering an earlier unrecorded construction. No edit operation
is required for a static inspection task.

## 8. Finite compositional coverage and a stopping certificate

After the native purpose analysis, state the actual task contract: admissible
later selections, question parameters, witness choices, view transfers,
evidence updates, and any native constructions. This is a result of design,
with its reason from the broad purpose preserved.

Let `S` be the set of native interaction states for that contract. A state
can retain an evidence subset, candidate witness subsets, selected
native IDs, purpose/quantifier tags, and explicit choices. Let an allowed
primitive reader action `a` have native semantics

\[
 T_a:S\longrightarrow\mathcal P(S\times A_a).
 \tag{13}
\]

The relation permits unresolved alternatives and explicit choices; it need
not select one answer automatically. Let displayed states form `S_hat`, let
`d:S_hat→S` be their stated decoder, and let `T_hat_a` be the implemented
relation of displayed transitions, including answer decoding.

**Theorem 4 — every finite promised interaction.** Suppose the initial
display decodes to the initial native state, and for every reachable displayed
state `z` and permitted action `a`,

\[
 \{(d(z'),b):(z',b)\in\widehat T_a(z)\}=T_a(d(z)).
 \tag{14}
\]

Then every finite sequence of permitted actions yields exactly the same
native state and answer possibilities as the native task semantics.

**Proof.** The empty sequence is the initial-decoding premise. Suppose the
claim holds after a sequence. Each next displayed branch decodes, by (14),
to a valid native next branch, and every native next branch is represented.
Taking the union over the exactly corresponding current branches proves the
claim for the extended sequence. Induction proves the assertion for all
finite sequence lengths. ∎

This is equality, not merely forward soundness. A displayed reader that
returns only one of several permitted native witnesses fails completeness
unless the user explicitly selected that witness. A reader that joins
separately possible facts without common evidence fails soundness.

The induction itself does not require a finite `S`. Finiteness matters for an
exhaustive mechanical stopping check, rather than for this compositional
proof. A contract with unbounded syntax or variable names needs a uniform
proof of its decoder rules; a finite list of interaction tests cannot exhaust
that syntax.

For a fixed finite witness relation of size `m`, every retained candidate
set is one of at most `2^m` subsets. Finite selection parameters and purpose
tags give a finite product of such state sets. Exhaustive comparison of all
reachable primitive transitions therefore terminates. Alternatively,
Theorem 3 and the native proofs for each primitive action establish (14)
compositionally, without enumerating every subset.

If a contract permits unbounded constructions or new entities, this finite
bound does not apply automatically. A finite reduction must preserve the
promised answers and transitions, or a separate proof is required. The
procedure must not silently impose a bound that changes the promised native
question.

### What the stopping certificate must establish

A family is sufficient for the stated contract when it has:

1. Justified native question meanings and exact answer/witness relations.
2. Decodable depicted relations and labels, with explicit native interpretations.
3. The discriminators needed for promised actual facts, or exact qualified
   alternatives when the evidence does not determine them.
4. Exact common-witness transport for every permitted combination.
5. Equation (14), or an exhaustive equivalent, for all promised primitive
   operations and later parameters.

These conditions supply a reason to stop for that contract. They do not prove
that the contract captures every future interest a person might have. A new
purpose supplies a new native question and reopens the obligation.

A view can be omitted when the remaining depictions and allowed reader
operations still satisfy these conditions. The proof can use another view,
an exact native link, or charged native computation. It must not quietly add
an unreported answer oracle. Among sufficient arrangements, the stated
costs and physical constraints can favor one rich drawing. Panel count is
not an adequacy criterion.

## 9. Why the mathematics alone cannot choose every purpose

Consider the native class of ordered Boolean pairs. One prospective purpose
asks for the first coordinate; another asks for the second. The projections
are sufficient for their respective purposes, and each erases the answer
required by the other. A broad instruction such as “understand this pair”
does not identify which question is intended.

Under a tariff charging one binary mark per retained coordinate, the two
purposes admit different one-mark sufficient summaries. Keeping both marks
covers both purposes. The native pair by itself does not decide whether the
second mark is required for the intended work.

This is not an impossibility of producing any sufficient encoding: the full
native record is always a valid finite completeness baseline. It is an
impossibility of inferring a unique, purpose-specific minimal organization
from evidence that leaves the purposes indistinguishable. A designer must
either preserve the live purpose branches or obtain a discriminator, such as
the person's choice between the two concrete native questions.

The frozen procedure is consequently a constructive reasoning protocol for
a mathematically capable designer. It generates and tests interpretations
from native evidence, records the supplied reasoning, and certifies their
joint operational adequacy. It is not a mechanical semantic-invention theorem.

## 10. Supplied permutation control

Starting at `123`, let `L` swap the first two positions and `R` swap the last
two. The native calculations are

\[
 123\xrightarrow{L}213\xrightarrow{R}231\xrightarrow{L}321,
 \qquad
 123\xrightarrow{R}132\xrightarrow{L}312\xrightarrow{R}321.
 \tag{15}
\]

The first crossing partner of token `2` is `1` in the first history and `3`
in the second. The endpoint alone identifies these histories and therefore
fails Theorem 1 for the actual-first-crossing question. A generated history
certifies a possible crossing; it is not evidence that the generated history
was performed.

By contrast, the final position of token `2` is the middle position in either
history. That endpoint question descends without a history depiction. If an
actual history is recorded, its crossing answer is recovered by reading that
record. For the particular first-crossing question, a trustworthy record of
the first adjacent swap already suffices; an entire history is unnecessary.

No shortest-history premise may be used to replace an unknown actual history.
For this first-crossing question, an unbounded history class also has a finite
answer reduction: both possible initial swaps touch token `2`, so its first
partner must be `1` or `3`; the two histories in (15) witness both values
while reaching the required endpoint. This proves the two-answer possibility
set without assuming that the performed history was shortest.

This control is supplied by the request. It tests the distinction between
endpoint facts, exhibited witnesses, and actual recorded evidence. It is not
the independent discovery trial.

## 11. Specialization after the fresh designer's native test

The remaining proofs use the independently selected source
`R=M_2(F_2)` and the second designer's sealed proposal. They do not form part
of the source-independent procedure freeze. The native source supplies
four-entry matrix records, scalar arithmetic, matrix arithmetic, and broad
authored purposes. The designer introduces scalar descriptors, the scalar-pair
set `V=F_2×F_2`, matrix actions on it, and the image/kernel organization. These
are explicit mathematical contributions justified and tested in
`design/PROPOSAL.md` and its native test record.

### A scalar classification is not an arithmetic substitution rule

The proposed descriptor is

\[
 q(A)=(A=0,\operatorname{tr}A,\det A).
\]

It correctly classifies those three properties. To use descriptor equality
as equality of interchangeable operands would require compatibility with
the intended arithmetic contexts. The designer's native separating triple is

\[
 A=\begin{pmatrix}0&0\\0&1\end{pmatrix},\quad
 A'=\begin{pmatrix}0&0\\1&1\end{pmatrix},\quad
 B=\begin{pmatrix}0&1\\0&0\end{pmatrix}.
 \tag{16}
\]

Their source IDs are `m01`, `m03`, and `m04`. Both left factors are nonzero,
have trace one, and have determinant zero. Native multiplication gives
`AB=0` and `A'B=A`. Thus equality of `q` does not preserve even the zero-product
question with the same fixed right argument. Theorem 2 rules out the proposed
descriptor-only arithmetic inference.

This does not refute an overview that retains the exact matrix IDs and native
coordinates. It also does not refute the descriptor's correct property-reading
purpose. The missing distinction concerns the proposed use of its quotient.

### The derived scalar-pair action is faithful

For `A=(a,b,c,d)`, define

\[
 \alpha_A(x,y)=(ax+by,cx+dy),\qquad (x,y)\in V,
 \tag{17}
\]

using the native scalar operations. Let `e_1=(1,0)` and `e_2=(0,1)`.
Then

\[
 \alpha_A(e_1)=(a,c),\qquad \alpha_A(e_2)=(b,d).
 \tag{18}
\]

**Theorem 5 — exact arithmetic through derived actions.** The map
`A↦alpha_A` is injective. It preserves zero, identity, addition as pointwise
vector addition, and multiplication as ordered composition:

\[
 \alpha_{A+B}(v)=\alpha_A(v)+\alpha_B(v),\qquad
 \alpha_{AB}(v)=\alpha_A(\alpha_B(v)).
 \tag{19}
\]

**Proof.** Equation (18) recovers all four native matrix entries, so equality
of the two basis outputs implies equality of native matrices. Expanding each
coordinate of the first equation in (19) gives the same four scalar products
and sums on both sides, using scalar distributivity and commutativity. For
the second, substituting `(ex+fy,gx+hy)` into (17) produces
`((ae+bg)x+(af+bh)y,(ce+dg)x+(cf+dh)y)`, exactly the native product formula
acting on `(x,y)`. The zero and identity formulas follow by substitution. ∎

For `AB`, a reader follows `B` first and then `A`. For `A+B`, both actions
receive the same vector before their outputs are added. Replacing either
shared argument by an independently selected vector would compute another
operation. The source's ordered multiplication and the displayed arrow
directions therefore need explicit decoding conventions.

Every linear map `V→V` is determined by its two basis values. Conversely any
two vectors define one linear map and one native matrix by (18). There are
`4^2=16` such maps, exactly the sixteen native matrix records. A complete
four-point arrow drawing exposes their behavior, while the two basis outputs
already suffice for native reconstruction. Neither representation identifies
different native matrices.

### The image/kernel relation explains the product test

Define

\[
 \operatorname{im}B=\{\alpha_B(v):v\in V\},\qquad
 \ker A=\{v\in V:\alpha_A(v)=0_V\}.
 \tag{20}
\]

These are derived subsets of the new scalar-pair set. They are not additional
native matrix inputs, and they are not histories of multiplication.

**Theorem 6 — exact zero-product explanation.**

\[
 AB=0_R\quad\Longleftrightarrow\quad
       \operatorname{im}B\subseteq\ker A.
 \tag{21}
\]

**Proof.** By Theorem 5, `AB=0_R` is equivalent to
`alpha_A(alpha_B(v))=0_V` for every `v∈V`. This says exactly that every value
in the image of `B` belongs to the kernel of `A`. ∎

Equation (21) supplies a native warrant for moving between the arithmetic
question and the subset relation. It yields more than two independently
accurate subset drawings: the right factor's image and the left factor's
kernel must retain their exact matrix bindings. A native product table or a
full action drawing can also decide this fact. The theorem does not require
an additional panel or establish a unique best layout.

### Why the three-by-three rank-one organization is exact

There are three one-dimensional subspaces of `V`, each consisting of zero and
one nonzero vector. A nonzero singular linear map has a one-dimensional image
and a one-dimensional kernel. For each chosen kernel line `K`, there is exactly
one nonzero linear functional `ell:V→F_2` with kernel `K`: it is zero on `K`
and one on its other coset. For each chosen nonzero image vector `i`, the map
`v↦ell(v)i` is consequently the unique rank-one map with that kernel and image.
There are therefore `3×3=9` rank-one matrices.

An invertible map sends the ordered basis to two distinct nonzero vectors.
There are three choices for the first and two for the second, giving six
invertible matrices. Their action permutes the three nonzero vectors. Together
with the zero map, these account for all `9+6+1=16` native matrices.

For two nonzero factors, a zero product requires both to have rank one; an
invertible factor would force the other factor to be zero. In the rank-one
case, (21) reduces to equality of the right factor's image line and the left
factor's kernel line. For each of three common lines there are three choices
of the left image and three choices of the right kernel, giving 27 ordered
nonzero zero-product pairs. The pairs with at least one zero factor number
`16+16-1=31`. Thus there are 58 ordered zero-product pairs in total.

The grid is a derived organization of the nine exact native IDs. Its row and
column coordinates denote different mathematical subsets; equality of a grid
coordinate is not equality of matrices. The two coordinates jointly determine
a rank-one matrix in this particular field because the nonzero scalar has
only one value. That uniqueness must not be extrapolated to a larger field
without accounting for nonzero scalar multiples.

### The separate scalar-comparison branch

The map `j:F_2→R`, `j(lambda)=lambda I`, preserves both operations and both
identities, by the native coordinate formulas, and is injective. Every such
matrix commutes with every matrix.

Conversely, let `A=(a,b,c,d)` commute with every matrix. Commuting with
`E_11=(1,0,0,0)` forces `b=c=0`: the products are respectively
`(a,0,c,0)` and `(a,b,0,0)`. Commuting with `E_12=(0,1,0,0)` then forces
`a=d`. Hence `A=lambda I`. The center is exactly the two source records
`m00` and `m09`.

This proves the scalar branch's interpretation. It does not select that
authored purpose as the person's primary intention. An arithmetic action
drawing and the scalar comparison can both be justified while serving
different native questions.

## 12. Uniform stopping for finite ring terms and formulas

The following use contract is justified after the fresh designer's analysis.
It is not an input grammar imposed on the original source author. Its semantic
coverage must be matched by the delivered reader; any syntax or operation
not implemented must be excluded from the implementation claim.

Consider finite ring terms built from native matrix constants, variables,
addition, and ordered multiplication. Let `rho` assign one native matrix to
each free variable ID. Repeated uses of one variable refer to that same
assignment; they are not independent existential choices. Interpret a term
in actions by replacing its constants and variable values with their maps,
addition with pointwise vector addition, and multiplication with composition.

**Theorem 7 — all finite terms.** For every such term `t`,

\[
 \widehat{\operatorname{eval}}(t,\alpha\rho)
       =\alpha_{\operatorname{eval}_R(t,\rho)}.
 \tag{22}
\]

**Proof.** A variable or native constant has the assigned map by definition.
For a sum, apply the inductive hypotheses to its two operands and then the
first equation of (19). For a product, apply the inductive hypotheses and the
second equation of (19), in its stated order. Structural induction covers
every finite term. Equation (18) reconstructs its exact native result. ∎

Now form finite first-order formulas from term equality, Boolean connectives,
and quantifiers over the sixteen native matrices. Derived predicates such as
zero product may be used as abbreviations only after their native equivalence
has been proved, as in (21).

**Theorem 8 — all finite formulas and joint witness assignments.** Evaluation
through the derived actions agrees with native matrix evaluation for every
finite formula and every free-variable assignment. Enumerating complete
assignments satisfying a formula gives exactly its native witness relation.

**Proof.** For an atomic equality, Theorem 7 gives the two term maps, and
faithfulness makes map equality equivalent to native matrix equality. In
particular, comparison on the two basis inputs suffices. Boolean connectives
preserve equal truth values. An existential quantifier ranges over precisely
the sixteen faithful actions, in bijection with the native matrices; its
disjunction therefore agrees with native existential truth. The universal
case is the corresponding conjunction. Structural induction proves the
claim. For a formula with free variable IDs, retain the same complete
assignment throughout all subformulas. The satisfying assignments are then
exactly the native relation specified by the formula. ∎

This supplies coverage beyond a finite list of favorable query examples.
It does not require precomputing one answer picture per formula. A reader can
evaluate a newly supplied finite syntax tree from the fixed action marks and
vector-addition marks, keeping the native variable assignment. The proof
covers arbitrary finite formula sizes; execution cost can grow with the
number of quantified variables and formula operations. No uniform small
time or space bound is asserted.

If findings from separate views constrain different subformulas, their
combination must use one complete assignment. Taking independent satisfying
assignments for the separate subformulas and matching only their visible
outputs can manufacture a solution to their conjunction. Theorem 3 supplies
the required common-witness transport; Theorem 8 supplies its native validity.

For the completely known ring, multiple satisfying assignments are admissible
mathematical witnesses. They are not uncertainty about the operation table,
and selecting one does not make it a previously performed computation.
If a changed information condition hides which native element has been
designated, Theorem 1 applies to that new designation-evidence fiber. The
derived action may supply a smaller separating observation than recovering
an entire native record, but the observation's availability must be stated.

The resulting stopping claim is exact for the justified ring-term/formula
contract and the proved explanatory predicates. It does not exhaust every
possible purpose for studying matrix rings. The rich native operation tables
also satisfy this contract through ordinary evaluation. Consequently the
derived family's explanatory or access benefits require a separate honest
comparison, and it remains legitimate for one sufficient overview to win.
